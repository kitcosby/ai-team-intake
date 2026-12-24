#!/usr/bin/env python3
# james_phase0_inventory.py
#
# Phase 0 read-only inventory for one Apache James 3.x install (Derby-backed
# mail store). It records where this install actually keeps the pieces a
# restorable backup must cover: the Derby database directory, a separate Derby
# log device if one is configured, the ActiveMQ store, the BlobStore, and the
# James conf directory.
#
# READ-ONLY. This process only stats, lists, and reads small config text
# (properties and XML). It does not create, modify, or delete files, does not
# start or stop services, and does not make network calls.
#
# Exit 0 when a James home was determined, even if some components are missing.
# Exit 1 when no James home can be determined, or the home argument is unusable.
# Exit 2 when more than one home matches and none was disambiguated.

import argparse
import heapq
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True

MAX_CONFIG_BYTES = 1024 * 1024
BAR = "=" * 78
SENSITIVE_KEY = re.compile(
    r"(password|passwd|secret|credential|accesskey|secretkey|token)", re.I
)
ENV_REF = re.compile(r"\$\{env:([A-Za-z_][A-Za-z0-9_]*)(?::-([^}]*))?\}")
JDBC_DERBY = re.compile(r"jdbc:derby:[^\s\"'<>]+", re.I)
FILE_URL = re.compile(r"file://[^\s\"'<>]+")
CONFIG_EXT = {".properties", ".xml", ".conf", ".cfg", ".ini"}
SKIP_CONFIG_NAMES = {
    "jmxremote.password",
    "jmx.password",
    "jmxremote.access",
    "keystore",
}
BROAD_PATHS = {
    "/",
    "/usr",
    "/var",
    "/home",
    "/opt",
    "/mnt",
    "/proc",
    "/sys",
    "/tmp",
    "/root",
    "/srv",
    "/etc",
}
STRONG_MARKERS = (
    "bin/james",
    "bin/james.bat",
    "conf/james-database.properties",
    "conf/database.properties",
    "conf/wrapper.conf",
    "conf/mailetcontainer.xml",
    "conf/domainlist.xml",
    "conf/smtpserver.xml",
    "conf/imapserver.xml",
    "conf/pop3server.xml",
    "conf/lmtpserver.xml",
    "conf/usersrepository.xml",
    "conf/mailrepositorystore.xml",
    "conf/blob.properties",
    "conf/jvm.properties",
    "conf/logback.xml",
    "conf/log4j.properties",
)
BLOB_PATH_KEYS = (
    "file.blobstore.base.dir",
    "blobstore.file.path",
    "fileblobstore.path",
    "blobstore.file.base.dir",
    "file.blobstore.path",
)
# Hardcoded in org.apache.james.blob.file.FileBlobStoreDAO (Guice file BlobStore).
FILE_BLOBSTORE_DEFAULT = "file://var/blob"
# Hardcoded in org.apache.james.queue.activemq.EmbeddedActiveMQ (James 3.7/3.8).
ACTIVEMQ_DEFAULTS = (
    "file://var/store/activemq/brokers/KahaDB",
    "file://var/store/activemq/blob-transfer",
    "file://var/store/activemq/brokers",
)


def emit_section(title):
    print()
    print(BAR)
    print(title)
    print(BAR)


def kv(key, value):
    print(f"{key}: {value}")


def redact_value(key, value):
    if SENSITIVE_KEY.search(key or ""):
        return "***REDACTED***"
    return value


def redact_text(text):
    text = re.sub(
        r"(?i)((?:password|passwd|secret|secretkey|accesskey|token)\s*[=:]\s*)(\S+)",
        r"\1***REDACTED***",
        text,
    )
    return text


def substitute_env(value):
    unresolved = []

    def repl(match):
        name, default = match.group(1), match.group(2)
        if name in os.environ:
            return os.environ[name]
        if default is not None:
            return default
        unresolved.append(name)
        return match.group(0)

    return ENV_REF.sub(repl, value), unresolved


def _odd_trailing_backslash(text):
    count = 0
    index = len(text) - 1
    while index >= 0 and text[index] == "\\":
        count += 1
        index -= 1
    return count % 2 == 1


def decode_java_escapes(text):
    out = []
    i = 0
    while i < len(text):
        if text[i] != "\\" or i + 1 >= len(text):
            out.append(text[i])
            i += 1
            continue
        nxt = text[i + 1]
        mapping = {"t": "\t", "n": "\n", "r": "\r", "f": "\f", "\\": "\\"}
        if nxt in mapping:
            out.append(mapping[nxt])
            i += 2
        elif nxt == "u" and i + 5 < len(text):
            hexpart = text[i + 2 : i + 6]
            try:
                out.append(chr(int(hexpart, 16)))
                i += 6
            except ValueError:
                out.append(text[i])
                i += 1
        else:
            out.append(nxt)
            i += 2
    return "".join(out)


def parse_properties_text(text):
    """Parse a Java-style properties document. Returns (settings, comments)."""
    physical = text.splitlines()
    logical = []
    buf = ""
    for line in physical:
        if buf:
            buf += line
        else:
            buf = line
        stripped_end = buf.rstrip("\r")
        if _odd_trailing_backslash(stripped_end):
            buf = stripped_end[:-1]
            continue
        logical.append(buf)
        buf = ""
    if buf:
        logical.append(buf)

    settings = []
    comments = []
    for line in logical:
        if not line.strip():
            continue
        idx = 0
        while idx < len(line) and line[idx] in " \t\f":
            idx += 1
        body = line[idx:]
        if not body or body[0] in "#!":
            comments.append(body[1:].strip() if body else "")
            continue
        # Split on the first unescaped separator (=, :, or whitespace).
        chars = []
        escaped = False
        split_at = None
        sep_len = 0
        for pos, ch in enumerate(body):
            if escaped:
                chars.append("\\")
                chars.append(ch)
                escaped = False
                continue
            if ch == "\\":
                escaped = True
                continue
            if ch in "=:":
                split_at = pos
                sep_len = 1
                break
            if ch in " \t\f":
                split_at = pos
                sep_len = 1
                rest = body[pos + 1 :]
                j = 0
                while j < len(rest) and rest[j] in " \t\f":
                    j += 1
                if j < len(rest) and rest[j] in "=:":
                    sep_len = 1 + j + 1
                break
            chars.append(ch)
        if escaped:
            chars.append("\\")
        key = decode_java_escapes("".join(chars).strip())
        if split_at is None:
            val = ""
        else:
            # Java properties skip whitespace after the separator, not inside the value.
            val = decode_java_escapes(body[split_at + sep_len :].lstrip(" \t\f"))
        if key:
            settings.append((key, val))
    return settings, comments


def read_capped(path):
    """Read up to MAX_CONFIG_BYTES. Returns (data, note) or raises OSError."""
    with open(path, "rb") as handle:
        data = handle.read(MAX_CONFIG_BYTES + 1)
    if len(data) > MAX_CONFIG_BYTES:
        return None, "TOO_LARGE"
    if b"\x00" in data[:8192]:
        return None, "BINARY"
    return data, None


def read_properties(path):
    try:
        data, note = read_capped(path)
    except OSError as exc:
        return None, None, f"UNREADABLE ({exc.strerror or exc})"
    if note:
        return None, None, note
    text = data.decode("latin-1")
    settings, comments = parse_properties_text(text)
    return settings, comments, None


def local_name(tag):
    if not isinstance(tag, str):
        return ""
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def xml_pairs(path):
    try:
        data, note = read_capped(path)
    except OSError as exc:
        return [], f"UNREADABLE ({exc.strerror or exc})"
    if note:
        return [], note
    try:
        root = ET.fromstring(data)
    except ET.ParseError as exc:
        return [], f"XML_PARSE_ERROR ({exc})"
    pairs = []
    for el in root.iter():
        name = local_name(el.tag)
        attrs = {local_name(k): (v if isinstance(v, str) else "") for k, v in el.attrib.items()}
        lname = name.lower()
        if "value" in attrs and ("name" in attrs or "key" in attrs):
            key = attrs.get("name") or attrs.get("key")
            pairs.append((key, attrs["value"]))
        if el.text and el.text.strip():
            pairs.append((lname, el.text.strip()))
        for key, val in attrs.items():
            low = val.lower()
            if (
                "jdbc:" in low
                or "file://" in low
                or "logdevice" in key.lower()
                or "directory" in key.lower()
                or "path" in key.lower()
            ):
                pairs.append((key, val))
    return pairs, None


class ConfigScan(object):
    def __init__(self):
        self.files = []
        self.notes = []
        self.pairs = []  # (key, value, source)

    def add_pair(self, key, value, source):
        self.pairs.append((str(key), str(value), source))


def scan_conf(conf_dir):
    found = ConfigScan()
    if not conf_dir or not os.path.isdir(conf_dir):
        found.notes.append("conf directory absent")
        return found
    seen = 0
    for dirpath, dirnames, filenames in os.walk(conf_dir, followlinks=False):
        dirnames[:] = [d for d in dirnames if not os.path.islink(os.path.join(dirpath, d))]
        for name in filenames:
            if seen >= 500:
                found.notes.append("config scan stopped at 500 files")
                return found
            if name in SKIP_CONFIG_NAMES:
                found.notes.append(f"skipped secret-like file name: {name}")
                continue
            ext = os.path.splitext(name)[1].lower()
            if ext not in CONFIG_EXT:
                continue
            path = os.path.join(dirpath, name)
            if os.path.islink(path):
                found.notes.append(f"skipped symlink config: {path}")
                continue
            seen += 1
            found.files.append(path)
            if ext == ".xml":
                pairs, note = xml_pairs(path)
                if note:
                    found.notes.append(f"{path}: {note}")
                for key, val in pairs:
                    found.add_pair(key, val, path)
            else:
                settings, _comments, note = read_properties(path)
                if note:
                    found.notes.append(f"{path}: {note}")
                    continue
                for key, val in settings:
                    found.add_pair(key, val, path)
    return found


def looks_like_home(path):
    return score_home(path) >= 7


def score_home(path):
    if not path or not os.path.isdir(path):
        return 0
    if not os.path.isdir(os.path.join(path, "conf")):
        return 0
    score = 5
    for rel in STRONG_MARKERS:
        if os.path.isfile(os.path.join(path, rel)):
            score += 2
    if os.path.isdir(os.path.join(path, "var")):
        score += 1
    if os.path.isdir(os.path.join(path, "var", "store")):
        score += 2
    for folder in ("", "lib"):
        directory = os.path.join(path, folder) if folder else path
        try:
            names = os.listdir(directory)
        except OSError:
            continue
        for name in names:
            lower = name.lower()
            if lower.startswith("james-server") and lower.endswith(".jar"):
                score += 3
                break
            if lower.startswith("james-server-jpa") or lower.startswith("james-server-spring"):
                score += 3
                break
    return score


def normalize_home(path):
    """Return (home, note). If path is the bin/ directory, use its parent."""
    path = os.path.abspath(path)
    if not os.path.isdir(path):
        return path, None
    base = os.path.basename(path.rstrip(os.sep))
    parent = os.path.abspath(os.path.join(path, ".."))
    if base == "bin" and os.path.isdir(os.path.join(parent, "conf")):
        return parent, "path pointed at bin/; James home taken as its parent"
    return path, None


def _cmdline(pid):
    path = os.path.join("/proc", str(pid), "cmdline")
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return []
    return [tok.decode("utf-8", "replace") for tok in raw.split(b"\x00") if tok]


def _cwd(pid):
    path = os.path.join("/proc", str(pid), "cwd")
    try:
        return os.path.abspath(os.readlink(path))
    except OSError:
        return None


def _prop_from_tokens(tokens, name):
    prefix = "-D" + name + "="
    for tok in tokens:
        if tok.startswith(prefix):
            return tok[len(prefix) :]
    return None


def _is_james_process(tokens, pid):
    if pid == os.getpid():
        return False
    if not tokens:
        return False
    text = " ".join(tokens).lower()
    if "james_phase0_inventory" in text:
        return False
    if "james" not in text:
        return False
    if "java" in text or "org.apache.james" in text or "/bin/james" in text:
        return True
    base = os.path.basename(tokens[0]).lower()
    return base == "james" or base.startswith("james-server")


def scan_processes():
    """Read /proc for James JVMs. Never prints the raw environment."""
    found = []
    try:
        names = os.listdir("/proc")
    except OSError:
        return found
    for name in names:
        if not name.isdigit():
            continue
        pid = int(name)
        tokens = _cmdline(pid)
        if not _is_james_process(tokens, pid):
            continue
        cwd = _cwd(pid)
        info = {
            "pid": pid,
            "cwd": cwd,
            "tokens": tokens,
            "working_directory": _prop_from_tokens(tokens, "working.directory"),
            "user_dir": _prop_from_tokens(tokens, "user.dir"),
            "derby_system_home": _prop_from_tokens(tokens, "derby.system.home"),
            "derby_log_device": _prop_from_tokens(tokens, "derby.storage.logDevice"),
        }
        # Selected environment keys only. Do not record the rest.
        env_path = os.path.join("/proc", name, "environ")
        try:
            with open(env_path, "rb") as handle:
                env_raw = handle.read()
            for item in env_raw.split(b"\x00"):
                if b"=" not in item:
                    continue
                key, val = item.split(b"=", 1)
                key = key.decode("utf-8", "replace")
                if key in ("JAMES_HOME", "JAMES_ROOT"):
                    info[key] = val.decode("utf-8", "replace")
        except OSError:
            pass
        found.append(info)
    return found


def _resolve_proc_path(value, info):
    """Absolute path, or a path relative to that process's cwd. Never our cwd."""
    if not value:
        return None
    if os.path.isabs(value):
        return os.path.abspath(value)
    cwd = (info or {}).get("cwd")
    if not cwd:
        return None
    return os.path.abspath(os.path.join(cwd, value))


def home_from_process(info):
    wd = _resolve_proc_path(info.get("working_directory"), info)
    if wd and os.path.isdir(wd):
        wd, _note = normalize_home(wd)
        if os.path.isdir(wd):
            return os.path.abspath(wd), "process -Dworking.directory"
    for env_key in ("JAMES_HOME", "JAMES_ROOT"):
        val = info.get(env_key)
        if val and os.path.isdir(val):
            home, _note = normalize_home(val)
            return home, "process environment " + env_key
    cwd = info.get("cwd")
    if cwd and os.path.isdir(cwd):
        home, note = normalize_home(cwd)
        if looks_like_home(home) or os.path.isdir(os.path.join(home, "conf")):
            return home, "process cwd" + (f" ({note})" if note else "")
    return None, None


def scan_candidates():
    name_re = re.compile(r"james", re.I)
    found = []
    fixed = (
        "/opt/james",
        "/opt/apache-james",
        "/usr/local/james",
        "/usr/local/apache-james",
        "/usr/local/james-server",
        "/var/james",
        "/srv/james",
        "/root",
    )
    for path in fixed:
        if looks_like_home(path):
            found.append(os.path.abspath(path))
    parents = ("/opt", "/usr/local", "/usr/share", "/srv", "/var")
    for parent in parents:
        try:
            names = os.listdir(parent)
        except OSError:
            continue
        for name in names:
            if not name_re.search(name):
                continue
            path = os.path.join(parent, name)
            if os.path.isdir(path) and not os.path.islink(path) and looks_like_home(path):
                found.append(os.path.abspath(path))
    try:
        users = os.listdir("/home")
    except OSError:
        users = []
    for user in users:
        user_home = os.path.join("/home", user)
        if not os.path.isdir(user_home) or os.path.islink(user_home):
            continue
        try:
            names = os.listdir(user_home)
        except OSError:
            continue
        for name in names:
            if not name_re.search(name):
                continue
            path = os.path.join(user_home, name)
            if os.path.isdir(path) and not os.path.islink(path) and looks_like_home(path):
                found.append(os.path.abspath(path))
    # De-duplicate, preserve order.
    uniq = []
    seen = set()
    for path in found:
        if path not in seen:
            seen.add(path)
            uniq.append(path)
    return uniq


def choose_home(argument):
    """Return (home, source, detail, processes, extras, error).

    error is (message, code) or None.
    """
    processes = scan_processes()
    proc_homes = []
    for info in processes:
        home, how = home_from_process(info)
        if home:
            proc_homes.append((home, how, info))

    if argument:
        if not os.path.isdir(argument):
            return None, None, None, processes, [], (
                f"James home argument is not a directory: {argument}",
                1,
            )
        home, note = normalize_home(argument)
        if not os.path.isdir(home):
            return None, None, None, processes, [], (
                f"James home argument is not a directory: {argument}",
                1,
            )
        return home, "argument", note, processes, [], None

    distinct = []
    for home, how, info in proc_homes:
        if home not in [item[0] for item in distinct]:
            distinct.append((home, how, info))
    if len(distinct) == 1:
        home, how, _info = distinct[0]
        return home, "process", how, processes, [], None
    if len(distinct) > 1:
        lines = [
            "more than one running James process maps to a different home; "
            "pass the home explicitly"
        ]
        for home, how, info in distinct:
            lines.append(f"  pid {info['pid']}: {home} ({how})")
        return None, None, None, processes, [], ("\n".join(lines), 2)

    env_vals = []
    for key in ("JAMES_HOME", "JAMES_ROOT"):
        val = os.environ.get(key)
        if val:
            env_vals.append((key, val))
    usable_env = []
    for key, val in env_vals:
        if os.path.isdir(val):
            home, _note = normalize_home(val)
            usable_env.append((key, home))
    if len({item[1] for item in usable_env}) == 1:
        key, home = usable_env[0]
        return home, "environment", key, processes, [], None
    if len({item[1] for item in usable_env}) > 1:
        lines = ["JAMES_HOME and JAMES_ROOT point at different directories"]
        for key, home in usable_env:
            lines.append(f"  {key}={home}")
        return None, None, None, processes, [], ("\n".join(lines), 2)

    candidates = scan_candidates()
    if not candidates:
        bits = ["no James home could be determined"]
        if env_vals:
            bits.append("environment set but not a directory: " + ", ".join(
                f"{k}={v}" for k, v in env_vals
            ))
        if processes:
            bits.append(
                "a james-like process was seen but its cwd/working.directory "
                "is not a James home"
            )
            for info in processes:
                bits.append(f"  pid {info['pid']} cwd={info.get('cwd')}")
        else:
            bits.append("no running james process under /proc, and no standard install path matched")
        return None, None, None, processes, [], ("\n".join(bits), 1)

    ranked = sorted(candidates, key=lambda p: (-score_home(p), len(p), p))
    best = score_home(ranked[0])
    tied = [p for p in ranked if score_home(p) == best]
    if len(tied) > 1:
        lines = [
            "several James homes match equally; pass the home explicitly",
        ]
        for path in tied:
            lines.append(f"  score {score_home(path)}: {path}")
        return None, None, None, processes, ranked, ("\n".join(lines), 2)
    extras = [p for p in ranked if p != ranked[0]]
    return ranked[0], "scan", f"score {best}", processes, extras, None


def parse_derby_url(url):
    raw = url.strip().strip("\"'")
    low = raw.lower()
    if not low.startswith("jdbc:derby:"):
        return None
    rest = raw[len("jdbc:derby:") :]
    if low.startswith("jdbc:derby:memory:"):
        name, _sep, attrs = rest[len("memory:") :].partition(";")
        return {"kind": "memory", "name": name, "attrs": parse_jdbc_attrs(attrs), "raw": raw}
    if low.startswith("jdbc:derby://"):
        return {"kind": "network", "raw": raw, "attrs": {}}
    if rest.lower().startswith("directory:"):
        rest = rest[len("directory:") :]
    path, _sep, attrs = rest.partition(";")
    return {
        "kind": "embedded",
        "path": path,
        "attrs": parse_jdbc_attrs(attrs),
        "raw": raw,
    }


def parse_jdbc_attrs(attrs):
    found = {}
    if not attrs:
        return found
    for part in attrs.split(";"):
        if not part or "=" not in part:
            continue
        key, val = part.split("=", 1)
        found[key.strip()] = val.strip()
    return found


def is_broad(path):
    try:
        real = os.path.realpath(path)
    except OSError:
        real = os.path.abspath(path)
    return real in BROAD_PATHS


def has_service_properties(path):
    return os.path.isfile(os.path.join(path, "service.properties"))


def measure(root):
    """Stat a tree without following symlinks. Returns a dict."""
    total = 0
    count = 0
    dir_count = 0
    symlinks = 0
    errors = 0
    largest = []
    if is_broad(root):
        return {
            "refused": True,
            "size_bytes": None,
            "file_count": None,
            "dir_count": None,
            "symlink_count": 0,
            "unreadable": 0,
            "largest": [],
        }
    seen = set()
    stack = [root]
    while stack:
        current = stack.pop()
        try:
            real = os.path.realpath(current)
        except OSError:
            errors += 1
            continue
        if real in seen:
            continue
        seen.add(real)
        try:
            iterator = os.scandir(current)
        except OSError:
            errors += 1
            continue
        with iterator:
            for entry in iterator:
                try:
                    if entry.is_symlink():
                        symlinks += 1
                        continue
                    if entry.is_dir(follow_symlinks=False):
                        dir_count += 1
                        stack.append(entry.path)
                        continue
                    if not entry.is_file(follow_symlinks=False):
                        continue
                    st = entry.stat(follow_symlinks=False)
                except OSError:
                    errors += 1
                    continue
                count += 1
                total += st.st_size
                if len(largest) < 5:
                    heapq.heappush(largest, (st.st_size, entry.path))
                elif st.st_size > largest[0][0]:
                    heapq.heapreplace(largest, (st.st_size, entry.path))
    largest.sort(key=lambda item: (-item[0], item[1]))
    return {
        "refused": False,
        "size_bytes": total,
        "file_count": count,
        "dir_count": dir_count,
        "symlink_count": symlinks,
        "unreadable": errors,
        "largest": largest,
    }


def immediate_children(path, limit=40):
    try:
        names = sorted(os.listdir(path))
    except OSError as exc:
        return [], f"UNREADABLE ({exc.strerror or exc})"
    extra = 0
    if len(names) > limit:
        extra = len(names) - limit
        names = names[:limit]
    return names, extra


def print_measure(measured):
    if measured.get("refused"):
        kv("size_bytes", "REFUSED")
        kv("file_count", "REFUSED")
        kv("note", "path is a filesystem root or other top-level directory; not walked")
        return
    kv("size_bytes", measured["size_bytes"])
    kv("file_count", measured["file_count"])
    if measured["symlink_count"]:
        kv("symlink_count_not_followed", measured["symlink_count"])
    if measured["unreadable"]:
        kv("unreadable_entries", measured["unreadable"])
    print("largest_files:")
    if not measured["largest"]:
        print("  (none)")
        return
    for size, path in measured["largest"]:
        print(f"  {size} {path}")


def print_children(path):
    names, extra = immediate_children(path)
    if isinstance(extra, str):
        kv("immediate_children", extra)
        return
    print("immediate_children:")
    if not names:
        print("  (none)")
        return
    for name in names:
        print(f"  {name}")
    if extra:
        print(f"  ... and {extra} more")


def mount_for(path):
    try:
        real = os.path.realpath(path)
    except OSError:
        real = os.path.abspath(path)
    best = None
    best_len = -1
    try:
        with open("/proc/mounts", "r", encoding="utf-8", errors="replace") as handle:
            lines = handle.readlines()
    except OSError:
        return None
    for line in lines:
        parts = line.split()
        if len(parts) < 2:
            continue
        device = _unescape_mount(parts[0])
        mount = _unescape_mount(parts[1])
        fstype = parts[2] if len(parts) > 2 else ""
        if real == mount or real.startswith(mount.rstrip("/") + "/"):
            if len(mount) > best_len:
                best = (device, mount, fstype)
                best_len = len(mount)
    return best


def _unescape_mount(text):
    def repl(match):
        return chr(int(match.group(1), 8))

    return re.sub(r"\\([0-7]{3})", repl, text)


def filesystem_report(path):
    try:
        st = os.statvfs(path)
    except OSError as exc:
        kv("statvfs", f"UNAVAILABLE ({exc.strerror or exc})")
        return
    frsize = st.f_frsize or st.f_bsize or 0
    kv("statvfs_path", os.path.abspath(path))
    kv("fragment_size", frsize)
    if not frsize:
        kv("total_bytes", "UNAVAILABLE")
        return
    kv("total_bytes", st.f_blocks * frsize)
    kv("free_bytes", st.f_bfree * frsize)
    kv("available_bytes_non_root", st.f_bavail * frsize)
    mounted = mount_for(path)
    if mounted:
        device, mount, fstype = mounted
        kv("mount_device", device)
        kv("mount_point", mount)
        kv("mount_fstype", fstype)
    else:
        kv("mount_point", "UNAVAILABLE")


def wrapper_and_launcher_hints(home):
    """Non-authoritative cwd hints from wrapper.conf and bin/james. Read-only."""
    hints = []
    for rel in ("conf/wrapper.conf", "bin/wrapper.conf", "wrapper.conf"):
        path = os.path.join(home, rel)
        if not os.path.isfile(path):
            continue
        settings, _comments, note = read_properties(path)
        if note or not settings:
            continue
        for key, val in settings:
            if key == "wrapper.working.dir":
                hints.append(("wrapper.working.dir", val, path))
            if "working.directory=" in val:
                hints.append(("wrapper.java.additional", val.split("working.directory=", 1)[1], path))
            if "derby.system.home=" in val:
                hints.append(("wrapper derby.system.home", val.split("derby.system.home=", 1)[1], path))
    script = os.path.join(home, "bin", "james")
    if os.path.isfile(script):
        try:
            with open(script, "r", encoding="utf-8", errors="replace") as handle:
                text = handle.read(65536)
        except OSError:
            text = ""
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.startswith("cd ") and "JAMES_HOME" in stripped:
                hints.append(("bin/james cd", "JAMES_HOME", script))
                break
    return hints


def fs_roots(home, processes):
    roots = []

    def add(label, path):
        if not path:
            return
        path = os.path.abspath(path)
        if not os.path.isdir(path):
            return
        roots.append((label, path))

    for info in processes:
        wd = _resolve_proc_path(info.get("working_directory"), info)
        if wd:
            add("process -Dworking.directory", wd)
        user_dir = _resolve_proc_path(info.get("user_dir"), info)
        if user_dir:
            add("process -Duser.dir", user_dir)
        elif info.get("cwd"):
            add("process cwd", info["cwd"])
    add("james_home", home)
    bindir = os.path.join(home, "bin")
    if os.path.isdir(bindir):
        add("james_home/bin", bindir)
    uniq = []
    seen = set()
    for label, path in roots:
        if path in seen:
            continue
        seen.add(path)
        uniq.append((label, path))
    return uniq


def derby_bases(home, processes, hints):
    bases = []

    def add(label, path):
        if not path:
            return
        if not os.path.isabs(path):
            return
        path = os.path.abspath(path)
        if any(item[1] == path for item in bases):
            return
        bases.append((label, path))

    for info in processes:
        system_home = _resolve_proc_path(info.get("derby_system_home"), info)
        if system_home:
            add("derby.system.home", system_home)
        user_dir = _resolve_proc_path(info.get("user_dir"), info)
        if user_dir:
            add("user.dir", user_dir)
        elif info.get("cwd"):
            add("process cwd", info["cwd"])
    for label, val, source in hints:
        if "derby.system.home" in label and os.path.isabs(val):
            add(label, val)
        if label == "wrapper.working.dir":
            if os.path.isabs(val):
                add("wrapper.working.dir", val)
            else:
                # James invokes the wrapper from bin/. Try that, and the conf dir.
                add("wrapper.working.dir via bin", os.path.abspath(os.path.join(home, "bin", val)))
                add(
                    "wrapper.working.dir via " + os.path.dirname(source),
                    os.path.abspath(os.path.join(os.path.dirname(source), val)),
                )
    add("james_home", home)
    if os.path.isdir(os.path.join(home, "bin")):
        add("james_home/bin", os.path.join(home, "bin"))
    return bases


def resolve_against(base, relative):
    if os.path.isabs(relative):
        return os.path.abspath(relative)
    return os.path.abspath(os.path.join(base, relative))


def james_file_to_path(url, roots):
    """Resolve a James file:// URL against known filesystem roots.

    file:///abs is absolute. file://rel is relative to the James file-system
    root (working.directory, else the JVM user.dir). Returns a list of
    (label, path) candidates. Does not invent a winner.
    """
    if not url.startswith("file://"):
        return []
    rest = url[len("file://") :]
    if rest.startswith("/"):
        return [("absolute", os.path.abspath(rest))]
    found = []
    for label, root in roots:
        found.append((label, os.path.abspath(os.path.join(root, rest))))
    return found


def pick_existing(candidates):
    """candidates: list of (label, path). Prefer those that exist as dirs."""
    existing = [(label, path) for label, path in candidates if os.path.isdir(path)]
    # Unique by path.
    uniq = []
    seen = set()
    for label, path in existing:
        if path in seen:
            continue
        seen.add(path)
        uniq.append((label, path))
    return uniq


def commented_log_device(comments):
    found = []
    for comment in comments:
        body = comment.strip()
        if body.lower().startswith("logdevice"):
            found.append(body)
    return found


def print_settings(settings, comments, note):
    if note:
        kv("read", note)
        return
    kv("setting_count", len(settings))
    kv("comment_line_count", len(comments))
    print("settings:")
    if not settings:
        print("  (none)")
    for key, val in settings:
        shown = redact_value(key, val).replace("\n", "\\n")
        print(f"  {key}={shown}")
    inactive = commented_log_device(comments)
    if inactive:
        print("inactive_commented_logDevice:")
        for item in inactive:
            print(f"  {item}")


def locate_properties_files(homes_and_dirs):
    found = []
    seen = set()
    for path in homes_and_dirs:
        if not path:
            continue
        candidate = path if os.path.basename(path) == "derby.properties" else os.path.join(path, "derby.properties")
        candidate = os.path.abspath(candidate)
        if candidate in seen:
            continue
        seen.add(candidate)
        if os.path.isfile(candidate) and not os.path.islink(candidate):
            found.append(candidate)
    return found


def collect_derby_urls(config):
    urls = []
    seen = set()
    for key, val, source in config.pairs:
        substituted, unresolved = substitute_env(val.strip())
        for match in JDBC_DERBY.findall(substituted):
            if match in seen:
                continue
            seen.add(match)
            urls.append((match, source, unresolved, key))
    return urls


def fallback_derby_dirs(home):
    seeds = [
        os.path.join(home, "var", "store", "derby"),
        os.path.join(home, "var", "store", "derbydb"),
        os.path.join(home, "var", "derby"),
        os.path.join(home, "var", "derbydb"),
    ]
    found = []
    for path in seeds:
        if os.path.isdir(path):
            found.append(path)
    store = os.path.join(home, "var", "store")
    if os.path.isdir(store):
        found.extend(find_service_dirs(store, max_depth=3))
    uniq = []
    seen = set()
    for path in found:
        path = os.path.abspath(path)
        if path not in seen:
            seen.add(path)
            uniq.append(path)
    return uniq


def find_service_dirs(root, max_depth):
    found = []
    stack = [(root, 0)]
    while stack:
        current, depth = stack.pop()
        if has_service_properties(current):
            found.append(current)
            # A database directory can contain seg0 that is not another database.
            # Still look only one more level for sibling databases, not inside seg0.
        try:
            entries = list(os.scandir(current))
        except OSError:
            continue
        if depth >= max_depth:
            continue
        for entry in entries:
            try:
                if entry.is_symlink() or not entry.is_dir(follow_symlinks=False):
                    continue
            except OSError:
                continue
            if entry.name in ("seg0", "log", "tmp"):
                continue
            stack.append((entry.path, depth + 1))
    return found


def classify_embedded(url_path, bases):
    if os.path.isabs(url_path):
        resolved = os.path.abspath(url_path)
        info = {
            "resolved": resolved,
            "basis": "absolute JDBC path",
            "checked": [("absolute", resolved, os.path.isdir(resolved), has_service_properties(resolved))],
        }
        if is_broad(resolved):
            info["status"] = "REFUSED"
        elif has_service_properties(resolved) or os.path.isdir(resolved):
            info["status"] = "FOUND" if os.path.isdir(resolved) else "NOT FOUND"
        else:
            info["status"] = "NOT FOUND"
        return info

    checked = []
    hits = []
    existing = []
    for label, base in bases:
        if not os.path.isdir(base):
            resolved = resolve_against(base, url_path)
            checked.append((label, base, resolved, False, False))
            continue
        resolved = resolve_against(base, url_path)
        is_dir = os.path.isdir(resolved)
        service = has_service_properties(resolved) if is_dir else False
        checked.append((label, base, resolved, is_dir, service))
        if service and not is_broad(resolved):
            hits.append((label, resolved))
        elif is_dir and not is_broad(resolved):
            existing.append((label, resolved))

    def dedupe(items):
        out = []
        seen = set()
        for label, path in items:
            if path in seen:
                continue
            seen.add(path)
            out.append((label, path))
        return out

    hits = dedupe(hits)
    existing = dedupe(existing)
    info = {"checked": checked}
    if len(hits) == 1:
        info["status"] = "FOUND"
        info["resolved"] = hits[0][1]
        info["basis"] = hits[0][0] + " (service.properties present)"
    elif len(hits) > 1:
        info["status"] = "AMBIGUOUS"
        info["candidates"] = hits
        info["basis"] = "several directories contain service.properties; not choosing"
    elif len(existing) == 1:
        info["status"] = "FOUND"
        info["resolved"] = existing[0][1]
        info["basis"] = existing[0][0] + " (directory exists, service.properties absent)"
        info["service_missing"] = True
    elif len(existing) > 1:
        info["status"] = "AMBIGUOUS"
        info["candidates"] = existing
        info["basis"] = "relative JDBC path matches several existing directories and none has service.properties; not choosing"
    else:
        info["status"] = "NOT FOUND"
        info["basis"] = "no candidate directory exists"
    return info


def print_checked(checked):
    print("resolution_candidates:")
    if not checked:
        print("  (none)")
        return
    for item in checked:
        label, base, resolved, is_dir, service = item
        print(
            f"  basis={label} base={base} path={resolved} "
            f"is_dir={str(is_dir).lower()} service.properties={str(service).lower()}"
        )


def report_tree(status, path, basis):
    kv("status", status)
    kv("path", path if path else "NOT FOUND")
    if basis:
        kv("basis", basis)
    if status in ("FOUND", "AMBIGUOUS"):
        return
    kv("size_bytes", "NOT FOUND")
    kv("file_count", "NOT FOUND")
    print("largest_files:")
    print("  (none)")


def inventory_found_dir(path, basis, scope, scope_name):
    kv("status", "FOUND")
    kv("path", path)
    real = os.path.realpath(path)
    if real != os.path.abspath(path):
        kv("realpath", real)
    kv("basis", basis)
    measured = measure(path)
    print_measure(measured)
    if not measured.get("refused"):
        print_children(path)
    scope.append(
        {
            "name": scope_name,
            "status": "FOUND",
            "path": path,
            "size_bytes": measured.get("size_bytes"),
            "file_count": measured.get("file_count"),
        }
    )
    return measured


def same_path(a, b):
    if not a or not b:
        return False
    try:
        return os.path.realpath(a) == os.path.realpath(b)
    except OSError:
        return os.path.abspath(a) == os.path.abspath(b)


def child_of(path, parent):
    if not path or not parent:
        return False
    try:
        path = os.path.realpath(path)
        parent = os.path.realpath(parent)
    except OSError:
        path = os.path.abspath(path)
        parent = os.path.abspath(parent)
    return path == parent or path.startswith(parent.rstrip(os.sep) + os.sep)


def main(argv):
    parser = argparse.ArgumentParser(
        prog="james_phase0_inventory.py",
        description=(
            "Read-only Phase 0 storage inventory for an Apache James 3.x "
            "install. Stats, lists, and reads small config files only."
        ),
    )
    parser.add_argument(
        "james_home",
        nargs="?",
        help="James home directory. If omitted, detect from a running James process, then standard install paths.",
    )
    args = parser.parse_args(argv)

    home, source, detail, processes, extras, error = choose_home(args.james_home)
    if error:
        message, code = error
        emit_section("=== JAMES PHASE 0 INVENTORY ===")
        kv("mode", "READ-ONLY")
        kv("result", "FAILED")
        kv("reason", message)
        print("ERROR: " + message, file=sys.stderr)
        return code

    conf_dir = os.path.join(home, "conf")
    config = scan_conf(conf_dir if os.path.isdir(conf_dir) else None)
    hints = wrapper_and_launcher_hints(home)
    roots = fs_roots(home, processes)
    bases = derby_bases(home, processes, hints)

    emit_section("=== JAMES HOME ===")
    kv("mode", "READ-ONLY")
    kv("james_home", home)
    kv("james_home_source", source)
    if detail:
        kv("james_home_detail", detail)
    kv("james_home_score", score_home(home))
    if score_home(home) < 7:
        kv("warning", "path does not look like a stock James home (score < 7); inventory continues because it was selected explicitly or from process state")
    kv("conf_directory", conf_dir if os.path.isdir(conf_dir) else "NOT FOUND")
    if processes:
        print("james_processes:")
        for info in processes:
            shown = redact_text(" ".join(info["tokens"]))
            if len(shown) > 400:
                shown = shown[:400] + "..."
            print(f"  pid={info['pid']} cwd={info.get('cwd')} cmdline={shown}")
            if info.get("working_directory"):
                print(f"    working.directory={info['working_directory']}")
            if info.get("derby_system_home"):
                print(f"    derby.system.home={info['derby_system_home']}")
    else:
        kv("james_processes", "(none)")
    if extras:
        print("other_candidates_not_used:")
        for path in extras:
            if path != home:
                print(f"  score {score_home(path)}: {path}")
    kv("config_files_read", len(config.files))
    if config.notes:
        print("config_notes:")
        for note in config.notes:
            print(f"  {note}")
    if hints:
        print("launcher_hints:")
        for label, val, source_path in hints:
            print(f"  {label}={val} source={source_path}")

    scope = []
    notes = []

    # ----- Derby -----------------------------------------------------------
    emit_section("=== DERBY DATABASE ===")
    urls = collect_derby_urls(config)
    derby_dirs = []
    if not urls:
        kv("configured_url", "NOT FOUND")
        notes.append("no jdbc:derby URL in conf properties or XML")
        fallbacks = []
        for path in fallback_derby_dirs(home):
            if has_service_properties(path) or os.path.basename(path) in ("derby", "derbydb"):
                fallbacks.append(path)
        # Prefer directories that actually contain service.properties.
        proven = [p for p in fallbacks if has_service_properties(p)]
        chosen = proven or []
        if not chosen:
            kv("status", "NOT FOUND")
            kv("path", "NOT FOUND")
            kv("basis", "no Derby JDBC URL and no database directory with service.properties under var/store")
            kv("size_bytes", "NOT FOUND")
            kv("file_count", "NOT FOUND")
            print("largest_files:")
            print("  (none)")
            if fallbacks:
                print("directories_seen_without_service_properties:")
                for path in fallbacks:
                    print(f"  {path}")
            scope.append(
                {
                    "name": "derby-database",
                    "status": "NOT FOUND",
                    "path": None,
                    "size_bytes": None,
                    "file_count": None,
                }
            )
        else:
            kv("basis", "no JDBC URL; directory contains service.properties")
            for path in chosen:
                print(f"database:")
                inventory_found_dir(path, "service.properties found under James home without a JDBC URL", scope, "derby-database")
                derby_dirs.append({"path": path, "url_attrs": {}, "source": None})
    else:
        for raw, source, unresolved, key in urls:
            print("configured_url:")
            print(f"  key={key}")
            print(f"  source={source}")
            print(f"  url={redact_text(raw)}")
            if unresolved:
                print(f"  unresolved_env={','.join(unresolved)}")
                kv("status", "NOT FOUND")
                kv("path", "NOT FOUND")
                kv("basis", "JDBC URL still contains an unresolved ${env:...} reference; not guessing a path")
                kv("size_bytes", "NOT FOUND")
                kv("file_count", "NOT FOUND")
                print("largest_files:")
                print("  (none)")
                scope.append(
                    {
                        "name": "derby-database",
                        "status": "NOT FOUND",
                        "path": None,
                        "size_bytes": None,
                        "file_count": None,
                    }
                )
                continue
            parsed = parse_derby_url(raw)
            if not parsed:
                continue
            if parsed["kind"] == "memory":
                kv("status", "IN_MEMORY")
                kv("path", "NOT FOUND")
                kv("basis", "jdbc:derby:memory has no filesystem directory")
                kv("size_bytes", "NOT FOUND")
                kv("file_count", "NOT FOUND")
                print("largest_files:")
                print("  (none)")
                scope.append(
                    {
                        "name": "derby-database",
                        "status": "IN_MEMORY",
                        "path": None,
                        "size_bytes": None,
                        "file_count": None,
                    }
                )
                notes.append("Derby URL is in-memory; there is no database directory to back up")
                continue
            if parsed["kind"] == "network":
                kv("status", "EXTERNAL")
                kv("path", "NOT FOUND")
                kv("basis", "jdbc:derby:// is a Derby network client URL; the database files are on the server host, not resolved locally")
                kv("size_bytes", "NOT FOUND")
                kv("file_count", "NOT FOUND")
                print("largest_files:")
                print("  (none)")
                scope.append(
                    {
                        "name": "derby-database",
                        "status": "EXTERNAL",
                        "path": None,
                        "size_bytes": None,
                        "file_count": None,
                    }
                )
                notes.append("Derby network URL was not treated as a local directory")
                continue
            info = classify_embedded(parsed["path"], bases)
            print_checked(info.get("checked") or [])
            if info["status"] == "FOUND":
                inventory_found_dir(info["resolved"], info["basis"], scope, "derby-database")
                derby_dirs.append(
                    {
                        "path": info["resolved"],
                        "url_attrs": parsed.get("attrs") or {},
                        "source": source,
                        "service_missing": info.get("service_missing", False),
                    }
                )
            elif info["status"] == "AMBIGUOUS":
                kv("status", "NOT FOUND")
                kv("path", "NOT FOUND")
                kv("basis", info["basis"])
                print("ambiguous_paths:")
                for label, path in info.get("candidates") or []:
                    print(f"  basis={label} path={path}")
                kv("size_bytes", "NOT FOUND")
                kv("file_count", "NOT FOUND")
                print("largest_files:")
                print("  (none)")
                scope.append(
                    {
                        "name": "derby-database",
                        "status": "NOT FOUND",
                        "path": None,
                        "size_bytes": None,
                        "file_count": None,
                    }
                )
                notes.append("Derby relative path was ambiguous; no directory was selected")
            elif info["status"] == "REFUSED":
                kv("status", "REFUSED")
                kv("path", info.get("resolved"))
                kv("basis", "resolved path is too broad to walk")
                kv("size_bytes", "REFUSED")
                kv("file_count", "REFUSED")
                print("largest_files:")
                print("  (none)")
                scope.append(
                    {
                        "name": "derby-database",
                        "status": "REFUSED",
                        "path": info.get("resolved"),
                        "size_bytes": None,
                        "file_count": None,
                    }
                )
            else:
                kv("status", "NOT FOUND")
                kv("path", "NOT FOUND")
                kv("basis", info.get("basis"))
                kv("size_bytes", "NOT FOUND")
                kv("file_count", "NOT FOUND")
                print("largest_files:")
                print("  (none)")
                scope.append(
                    {
                        "name": "derby-database",
                        "status": "NOT FOUND",
                        "path": None,
                        "size_bytes": None,
                        "file_count": None,
                    }
                )

    # ----- service.properties / derby.properties / log device --------------
    service_records = []
    for db in derby_dirs:
        path = os.path.join(db["path"], "service.properties")
        if os.path.isfile(path):
            settings, comments, note = read_properties(path)
            service_records.append(
                {"path": path, "db": db["path"], "settings": settings or [], "comments": comments or [], "note": note, "url_attrs": db.get("url_attrs") or {}}
            )
        else:
            service_records.append(
                {"path": path, "db": db["path"], "settings": None, "comments": [], "note": "ABSENT", "url_attrs": db.get("url_attrs") or {}}
            )

    derby_prop_dirs = [home, os.path.join(home, "bin"), os.path.join(home, "conf")]
    for info in processes:
        for key in ("derby_system_home", "user_dir", "cwd"):
            resolved = _resolve_proc_path(info.get(key), info) if key != "cwd" else info.get("cwd")
            if resolved:
                derby_prop_dirs.append(resolved)
    for db in derby_dirs:
        derby_prop_dirs.append(db["path"])
        derby_prop_dirs.append(os.path.dirname(db["path"]))
    for label, val, _source in hints:
        if "derby.system.home" in label and os.path.isabs(val):
            derby_prop_dirs.append(val)
    derby_prop_files = locate_properties_files(derby_prop_dirs)

    emit_section("=== DERBY PROPERTIES ===")
    kv("derby.properties", "PRESENT" if derby_prop_files else "ABSENT")
    if not derby_prop_files:
        print("derby.properties_searched:")
        searched = []
        for directory in derby_prop_dirs:
            candidate = os.path.join(os.path.abspath(directory), "derby.properties")
            if candidate not in searched:
                searched.append(candidate)
                print(f"  {candidate}")
    for path in derby_prop_files:
        print(f"file: {path}")
        settings, comments, note = read_properties(path)
        print_settings(settings or [], comments or [], note)

    if not service_records:
        kv("service.properties", "ABSENT")
        kv("service.properties_basis", "no Derby database directory was established, so service.properties was not assumed")
    for rec in service_records:
        print(f"file: {rec['path']}")
        if rec["note"] == "ABSENT" or rec["settings"] is None and rec["note"]:
            kv("service.properties", "ABSENT")
            kv("database_dir", rec["db"])
            if rec["note"] not in ("ABSENT", None):
                kv("read", rec["note"])
        else:
            kv("service.properties", "PRESENT")
            kv("database_dir", rec["db"])
            print_settings(rec["settings"], rec["comments"], rec["note"])

    emit_section("=== DERBY LOG DEVICE ===")
    if not derby_dirs and not service_records:
        kv("status", "NOT FOUND")
        kv("path", "NOT FOUND")
        kv("basis", "no Derby database directory; log device was not inferred")
        kv("size_bytes", "NOT FOUND")
        kv("file_count", "NOT FOUND")
        print("largest_files:")
        print("  (none)")
        scope.append(
            {
                "name": "derby-log-device",
                "status": "NOT FOUND",
                "path": None,
                "size_bytes": None,
                "file_count": None,
            }
        )
    else:
        reported_log = False
        for rec in service_records:
            configured = None
            config_basis = None
            if rec["settings"]:
                for key, val in rec["settings"]:
                    if key == "logDevice" and val:
                        configured = val
                        config_basis = "service.properties logDevice"
            url_attrs = rec.get("url_attrs") or {}
            if not configured:
                for key, val in url_attrs.items():
                    if key.lower() == "logdevice" and val:
                        configured = val
                        config_basis = "JDBC URL logDevice attribute"
            for info in processes:
                if not configured and info.get("derby_log_device"):
                    configured = info["derby_log_device"]
                    config_basis = "process -Dderby.storage.logDevice"
            db_path = rec["db"]
            if not configured:
                kv("status", "INCLUDED_IN_DATABASE")
                kv("path", os.path.join(db_path, "log") if db_path else "NOT FOUND")
                kv("basis", "no active logDevice in service.properties, JDBC URL, or process properties; Derby keeps the transaction log inside the database directory")
                kv("database_dir", db_path)
                default_log = os.path.join(db_path, "log")
                kv("default_log_subdir_present", "yes" if os.path.isdir(default_log) else "no")
                kv("size_bytes", "INCLUDED_IN_DATABASE")
                kv("file_count", "INCLUDED_IN_DATABASE")
                print("largest_files:")
                print("  (included in derby-database measure; not counted again)")
                scope.append(
                    {
                        "name": "derby-log-device",
                        "status": "INCLUDED_IN_DATABASE",
                        "path": db_path,
                        "size_bytes": None,
                        "file_count": None,
                    }
                )
                reported_log = True
                continue
            # Resolve the configured device.
            if os.path.isabs(configured):
                candidates = [("absolute", os.path.abspath(configured))]
            else:
                candidates = [
                    ("relative to database directory", os.path.abspath(os.path.join(db_path, configured))),
                ]
                for info in processes:
                    base = _resolve_proc_path(info.get("derby_system_home"), info) or _resolve_proc_path(
                    info.get("user_dir"), info
                ) or info.get("cwd")
                    if base:
                        candidates.append((f"relative to {base}", os.path.abspath(os.path.join(base, configured))))
            print(f"configured_logDevice: {configured}")
            kv("configured_basis", config_basis)
            print("log_device_candidates:")
            for label, path in candidates:
                print(f"  basis={label} path={path} is_dir={str(os.path.isdir(path)).lower()}")
            existing = pick_existing(candidates)
            if not existing:
                kv("status", "NOT FOUND")
                kv("path", "NOT FOUND")
                kv("basis", "logDevice is configured but no candidate directory exists")
                kv("size_bytes", "NOT FOUND")
                kv("file_count", "NOT FOUND")
                print("largest_files:")
                print("  (none)")
                scope.append(
                    {
                        "name": "derby-log-device",
                        "status": "NOT FOUND",
                        "path": None,
                        "size_bytes": None,
                        "file_count": None,
                    }
                )
            elif len({path for _label, path in existing}) > 1:
                kv("status", "NOT FOUND")
                kv("path", "NOT FOUND")
                kv("basis", "logDevice matches more than one existing directory; not choosing")
                kv("size_bytes", "NOT FOUND")
                kv("file_count", "NOT FOUND")
                print("largest_files:")
                print("  (none)")
                scope.append(
                    {
                        "name": "derby-log-device",
                        "status": "NOT FOUND",
                        "path": None,
                        "size_bytes": None,
                        "file_count": None,
                    }
                )
            else:
                label, path = existing[0]
                if same_path(path, db_path) or child_of(path, db_path):
                    kv("status", "INCLUDED_IN_DATABASE")
                    kv("path", path)
                    kv("basis", config_basis + "; path is inside the database directory and already included in its size")
                    kv("size_bytes", "INCLUDED_IN_DATABASE")
                    kv("file_count", "INCLUDED_IN_DATABASE")
                    print("largest_files:")
                    print("  (included in derby-database measure; not counted again)")
                    scope.append(
                        {
                            "name": "derby-log-device",
                            "status": "INCLUDED_IN_DATABASE",
                            "path": path,
                            "size_bytes": None,
                            "file_count": None,
                        }
                    )
                else:
                    inventory_found_dir(path, config_basis + " via " + label, scope, "derby-log-device")
            reported_log = True
        if not reported_log:
            kv("status", "NOT FOUND")
            kv("path", "NOT FOUND")
            kv("basis", "no Derby database directory")
            scope.append(
                {
                    "name": "derby-log-device",
                    "status": "NOT FOUND",
                    "path": None,
                    "size_bytes": None,
                    "file_count": None,
                }
            )

    # ----- ActiveMQ --------------------------------------------------------
    emit_section("=== ACTIVEMQ STORE ===")
    amq_urls = []
    for key, val, source in config.pairs:
        substituted, unresolved = substitute_env(val)
        for match in FILE_URL.findall(substituted):
            if "activemq" in match.lower() or "kahadb" in match.lower() or "artemis" in match.lower():
                amq_urls.append((match, source, unresolved))
        if "activemq" in key.lower() and ("directory" in key.lower() or "path" in key.lower() or "datadir" in key.lower()):
            amq_urls.append((substituted, source, unresolved))
    # Also raw attribute values already captured.
    print("config_references:")
    if not amq_urls:
        print("  (none)")
    seen_ref = set()
    for match, source, unresolved in amq_urls:
        marker = (match, source)
        if marker in seen_ref:
            continue
        seen_ref.add(marker)
        extra = f" unresolved_env={','.join(unresolved)}" if unresolved else ""
        print(f"  {match} source={source}{extra}")

    amq_candidates = []
    for match, source, unresolved in amq_urls:
        if unresolved or "${" in match:
            notes.append(f"ActiveMQ path not resolved because it still contains a placeholder: {match}")
            continue
        if match.startswith("file://"):
            for label, path in james_file_to_path(match, roots):
                amq_candidates.append((f"config {match} via {label}", path, source))
        elif os.path.isabs(match):
            amq_candidates.append((f"config absolute from {source}", match, source))

    # Hardcoded embedded-broker locations, only accepted when the directory exists.
    for url in ACTIVEMQ_DEFAULTS:
        for label, path in james_file_to_path(url, roots):
            if os.path.isdir(path):
                amq_candidates.append((f"embedded default {url} via {label} (directory exists)", path, "EmbeddedActiveMQ"))

    # Classic documented tree, only if present.
    classic = os.path.join(home, "var", "store", "activemq")
    if os.path.isdir(classic):
        amq_candidates.append(("directory var/store/activemq exists", classic, "layout"))

    existing_amq = []
    seen_paths = set()
    for label, path, source in amq_candidates:
        if not os.path.isdir(path) or is_broad(path):
            continue
        path = os.path.abspath(path)
        if path in seen_paths:
            continue
        seen_paths.add(path)
        existing_amq.append((label, path, source))

    if not existing_amq:
        kv("status", "NOT FOUND")
        kv("path", "NOT FOUND")
        kv("basis", "no ActiveMQ directory exists at a config path or at the embedded broker's file://var/store/activemq locations")
        kv("size_bytes", "NOT FOUND")
        kv("file_count", "NOT FOUND")
        print("largest_files:")
        print("  (none)")
        scope.append(
            {
                "name": "activemq-store",
                "status": "NOT FOUND",
                "path": None,
                "size_bytes": None,
                "file_count": None,
            }
        )
    else:
        # Measure the shortest existing ancestor that is still an activemq directory
        # when children (KahaDB, blob-transfer) were all found under it. If the
        # parent activemq directory itself exists, that is the store root.
        parents = []
        for _label, path, _source in existing_amq:
            current = path
            chosen = path
            while True:
                base = os.path.basename(current.rstrip(os.sep)).lower()
                if base == "activemq" and os.path.isdir(current):
                    chosen = os.path.abspath(current)
                    break
                parent = os.path.dirname(current.rstrip(os.sep))
                if parent == current:
                    break
                current = parent
            parents.append(chosen)
        parent_set = []
        for path in parents:
            if path not in parent_set:
                parent_set.append(path)
        if len(parent_set) == 1:
            basis = "existing ActiveMQ directory"
            # Prefer a label that mentions the parent.
            for label, path, _source in existing_amq:
                if same_path(path, parent_set[0]) or child_of(path, parent_set[0]):
                    basis = label
                    break
            inventory_found_dir(parent_set[0], basis, scope, "activemq-store")
            print("matched_paths:")
            for label, path, _source in existing_amq:
                print(f"  {path} ({label})")
        else:
            kv("status", "NOT FOUND")
            kv("path", "NOT FOUND")
            kv("basis", "more than one ActiveMQ store directory matched; not choosing")
            print("ambiguous_paths:")
            for path in parent_set:
                print(f"  {path}")
            kv("size_bytes", "NOT FOUND")
            kv("file_count", "NOT FOUND")
            print("largest_files:")
            print("  (none)")
            scope.append(
                {
                    "name": "activemq-store",
                    "status": "NOT FOUND",
                    "path": None,
                    "size_bytes": None,
                    "file_count": None,
                }
            )
            notes.append("ActiveMQ location was ambiguous; not guessed")

    # ----- BlobStore -------------------------------------------------------
    emit_section("=== BLOBSTORE ===")
    impl = None
    impl_source = None
    blob_path_props = []
    for key, val, source in config.pairs:
        if os.path.basename(source) not in ("blob.properties", "blobstore.xml", "blobstore.properties"):
            # Still accept an XML element that is exactly the implementation key
            # from those files only. Other files use "implementation" for unrelated things.
            continue
        if key.strip().lower() in ("implementation", "blobstore.implementation"):
            if impl is None:
                impl = val.strip()
                impl_source = source
            elif val.strip().lower() != impl.lower():
                notes.append(
                    f"conflicting blobstore implementation values: {impl} ({impl_source}) vs {val} ({source})"
                )
        if key.strip().lower() in BLOB_PATH_KEYS:
            blob_path_props.append((key, val.strip(), source))
    # Implementation element/text in blobstore XML may have been stored under the element name.
    if impl is None:
        for key, val, source in config.pairs:
            if os.path.basename(source) in ("blob.properties", "blobstore.xml") and key.lower() == "implementation":
                impl = val.strip()
                impl_source = source
                break

    kv("implementation", impl if impl else "NOT CONFIGURED")
    if impl_source:
        kv("implementation_source", impl_source)
    if blob_path_props:
        print("path_properties:")
        for key, val, source in blob_path_props:
            print(f"  {key}={redact_value(key, val)} source={source}")
    else:
        kv("path_properties", "(none)")

    blob_status_set = False
    impl_low = (impl or "").strip().lower()

    def emit_blob_missing(basis):
        kv("status", "NOT FOUND")
        kv("path", "NOT FOUND")
        kv("basis", basis)
        kv("size_bytes", "NOT FOUND")
        kv("file_count", "NOT FOUND")
        print("largest_files:")
        print("  (none)")
        scope.append(
            {
                "name": "blobstore",
                "status": "NOT FOUND",
                "path": None,
                "size_bytes": None,
                "file_count": None,
            }
        )

    if impl_low in ("s3", "objectstorage", "cassandra", "postgres", "postgresql"):
        kv("status", "EXTERNAL")
        kv("path", "NOT FOUND")
        kv("basis", f"blob.properties implementation={impl}; not a local directory")
        kv("size_bytes", "NOT FOUND")
        kv("file_count", "NOT FOUND")
        print("largest_files:")
        print("  (none)")
        scope.append(
            {
                "name": "blobstore",
                "status": "EXTERNAL",
                "path": None,
                "size_bytes": None,
                "file_count": None,
            }
        )
        notes.append(f"BlobStore implementation is {impl}; backup scope is that external system, not a local tree")
        blob_status_set = True
    elif impl_low == "file" or blob_path_props:
        candidates = []
        for key, val, source in blob_path_props:
            substituted, unresolved = substitute_env(val)
            if unresolved or "${" in substituted:
                notes.append(f"blob path {key} left unresolved")
                continue
            if substituted.startswith("file://"):
                for label, path in james_file_to_path(substituted, roots):
                    candidates.append((f"{key} via {label}", path))
            elif os.path.isabs(substituted):
                candidates.append((key, substituted))
            else:
                for label, root in roots:
                    candidates.append((f"{key} relative to {label}", os.path.join(root, substituted)))
        if impl_low == "file" and not blob_path_props:
            # FileBlobStoreDAO hardcodes file://var/blob. That is source, not a guess,
            # but the directory still has to exist.
            for label, path in james_file_to_path(FILE_BLOBSTORE_DEFAULT, roots):
                candidates.append((f"FileBlobStoreDAO default via {label}", path))
        print("blob_path_candidates:")
        if not candidates:
            print("  (none)")
        for label, path in candidates:
            print(f"  basis={label} path={path} is_dir={str(os.path.isdir(path)).lower()}")
        existing = pick_existing(candidates)
        if len(existing) == 1:
            inventory_found_dir(existing[0][1], existing[0][0], scope, "blobstore")
        elif len(existing) > 1:
            kv("status", "NOT FOUND")
            kv("path", "NOT FOUND")
            kv("basis", "more than one blob directory exists for the configured paths; not choosing")
            kv("size_bytes", "NOT FOUND")
            kv("file_count", "NOT FOUND")
            print("largest_files:")
            print("  (none)")
            scope.append(
                {
                    "name": "blobstore",
                    "status": "NOT FOUND",
                    "path": None,
                    "size_bytes": None,
                    "file_count": None,
                }
            )
        else:
            emit_blob_missing(
                "blob store is configured as a file store but the directory does not exist"
            )
        blob_status_set = True
    elif impl_low in ("passthrough",):
        notes.append("blobstore implementation=passthrough does not by itself name a directory")

    if not blob_status_set:
        # No usable file config. A present var/blob is the hardcoded Guice path;
        # report it only because the directory is there.
        present = pick_existing(james_file_to_path(FILE_BLOBSTORE_DEFAULT, roots))
        # De-dupe already done. If several roots each have var/blob, ambiguous.
        if len(present) == 1:
            inventory_found_dir(
                present[0][1],
                "directory exists at FileBlobStoreDAO's hardcoded file://var/blob; no blob.properties implementation was set",
                scope,
                "blobstore",
            )
            notes.append(
                "var/blob was included because it exists on disk at the Guice file BlobStore location, not because a config line named it"
            )
        elif len(present) > 1:
            emit_blob_missing("var/blob exists under more than one filesystem root; not choosing")
        else:
            derby_found = any(item["name"] == "derby-database" and item["status"] == "FOUND" for item in scope)
            if derby_found and impl is None:
                notes.append(
                    "No blob.properties and no var/blob directory. On the Spring James 3 Derby/OpenJPA app, message bodies are BLOBs inside Derby, so a missing BlobStore directory is expected and is not a second copy of mailbox data. That is a layout inference, not a located path; BlobStore stays NOT FOUND."
                )
            emit_blob_missing(
                "no blob configuration and the file://var/blob directory does not exist"
            )

    # Export dir is not the BlobStore, but it is on-disk James data when configured.
    export_dirs = []
    for key, val, source in config.pairs:
        if key.strip() == "blob.export.localFile.directory":
            substituted, unresolved = substitute_env(val.strip())
            if unresolved or "${" in substituted:
                continue
            if substituted.startswith("file://"):
                export_dirs.extend(james_file_to_path(substituted, roots))
            elif os.path.isabs(substituted):
                export_dirs.append(("absolute", substituted))

    # ----- conf ------------------------------------------------------------
    emit_section("=== CONF DIRECTORY ===")
    if os.path.isdir(conf_dir):
        inventory_found_dir(conf_dir, "James home conf/ directory", scope, "conf")
    else:
        kv("status", "NOT FOUND")
        kv("path", "NOT FOUND")
        kv("basis", "no conf directory under the James home")
        kv("size_bytes", "NOT FOUND")
        kv("file_count", "NOT FOUND")
        print("largest_files:")
        print("  (none)")
        scope.append(
            {
                "name": "conf",
                "status": "NOT FOUND",
                "path": None,
                "size_bytes": None,
                "file_count": None,
            }
        )

    # ----- free space ------------------------------------------------------
    emit_section("=== FILESYSTEM FREE SPACE ===")
    kv("subject", "mount holding the James home")
    filesystem_report(home)

    # ----- additional stores that actually exist ---------------------------
    emit_section("=== ADDITIONAL ON-DISK STORAGE ===")
    additional = []

    def consider(name, path, basis):
        if not path or not os.path.isdir(path) or is_broad(path):
            return
        path = os.path.abspath(path)
        if any(same_path(path, item["path"]) or child_of(path, item["path"]) for item in scope if item.get("path")):
            return
        if any(same_path(path, item[1]) for item in additional):
            return
        additional.append((name, path, basis))

    mail_dir = os.path.join(home, "var", "mail")
    consider(
        "mail-repositories",
        mail_dir,
        "var/mail exists (James spool/rejection repositories; official docs say user mailboxes are not here)",
    )
    for label, path in pick_existing(export_dirs):
        consider("blob-export", path, f"blob.export.localFile.directory via {label}")
    artemis = os.path.join(home, "var", "store", "artemis")
    consider("artemis-queue", artemis, "var/store/artemis exists (not ActiveMQ)")
    for name in ("maildir", "jackrabbit", "deleted-messages", "deletedMessages"):
        consider(name, os.path.join(home, "var", "store", name), f"var/store/{name} exists")

    store = os.path.join(home, "var", "store")
    known_store = {
        "derby",
        "derbydb",
        "activemq",
        "artemis",
        "maildir",
        "jackrabbit",
        "deleted-messages",
        "deletedmessages",
        "blob",
    }
    if os.path.isdir(store):
        try:
            for name in sorted(os.listdir(store)):
                path = os.path.join(store, name)
                if not os.path.isdir(path) or os.path.islink(path):
                    continue
                if name.lower() in known_store:
                    continue
                consider(f"unclassified:{name}", path, "unclassified directory under var/store")
        except OSError as exc:
            notes.append(f"could not list var/store: {exc.strerror or exc}")

    # derby.log is diagnostic, not a backup component. Mention path only.
    log_candidates = []
    for info in processes:
        for key in ("derby_system_home", "user_dir", "cwd"):
            resolved = info.get("cwd") if key == "cwd" else _resolve_proc_path(info.get(key), info)
            if resolved:
                log_candidates.append(os.path.join(resolved, "derby.log"))
    log_candidates.append(os.path.join(home, "derby.log"))
    log_candidates.append(os.path.join(home, "bin", "derby.log"))
    for db in derby_dirs:
        log_candidates.append(os.path.join(os.path.dirname(db["path"]), "derby.log"))
    print("derby_text_log_files:")
    any_log = False
    seen_logs = set()
    for path in log_candidates:
        path = os.path.abspath(path)
        if path in seen_logs or not os.path.isfile(path):
            continue
        seen_logs.add(path)
        try:
            size = os.path.getsize(path)
        except OSError:
            size = "UNREADABLE"
        print(f"  {size} {path}")
        any_log = True
    if not any_log:
        print("  (none)")
    notes.append("derby.log is the Derby diagnostic text log, not the transaction log device, and is not a required backup component")

    if not additional:
        kv("status", "(none beyond the components above)")
    for name, path, basis in additional:
        print(f"component: {name}")
        measured = measure(path)
        kv("status", "FOUND")
        kv("path", path)
        kv("basis", basis)
        print_measure(measured)
        scope.append(
            {
                "name": name,
                "status": "FOUND",
                "path": path,
                "size_bytes": measured.get("size_bytes"),
                "file_count": measured.get("file_count"),
                "additional": True,
            }
        )

    # ----- summary ---------------------------------------------------------
    emit_section("=== SCOPE SUMMARY ===")
    print("backup_must_cover:")
    not_found = []
    for item in scope:
        if item.get("additional"):
            continue
        size = item["size_bytes"] if item["size_bytes"] is not None else "-"
        count = item["file_count"] if item["file_count"] is not None else "-"
        path = item["path"] or "-"
        print(f"  - {item['name']}: status={item['status']} path={path} size_bytes={size} file_count={count}")
        if item["status"] == "NOT FOUND":
            not_found.append(item["name"])
    additionals = [item for item in scope if item.get("additional")]
    if additionals:
        print("also_present_on_disk:")
        for item in additionals:
            print(
                f"  - {item['name']}: status={item['status']} path={item['path']} "
                f"size_bytes={item['size_bytes']} file_count={item['file_count']}"
            )
    print("not_found:")
    if not_found:
        for name in not_found:
            print(f"  - {name}")
    else:
        print("  (none)")
    print("notes:")
    if notes:
        for note in notes:
            print(f"  - {note}")
    else:
        print("  (none)")
    kv("result", "OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
