#!/usr/bin/env python3
"""REQ-001 regression battery: completed-but-unredeemed OAuth requests.

Reproduces the REV5NC sequence against oauth_as.py in-process, with all
of the module's store files redirected to a scratch directory (the real
/home/mcpgw/secrets is never touched):

  1  approved request -> complete -> 302 + code, status "issued",
     exactly one live code, code entry carries the req_id
  2  code NOT redeemed; force-expire it (the lost-redirect case)
  3  complete again -> old code invalidated BEFORE a fresh one is
     minted, still exactly one live code, status still "issued",
     fresh 302 with the new code
  4  redeem the NEW code -> refresh token minted, and only NOW does
     the pending record become "completed"
  5  complete a third time -> "Already completed", no mutation
  6  negative: the invalidated old code cannot be redeemed
  7  happy path: a second request completes and redeems in one pass

Prints one line per check and a SUMMARY; exit 1 on any failure.
"""
import asyncio
import base64
import hashlib
import json
import sys
import tempfile
import time
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oauth_as  # noqa: E402
from starlette.requests import Request  # noqa: E402

RESULTS = []


def record(name, ok, detail=""):
    RESULTS.append((name, ok))
    print(("PASS " if ok else "FAIL ") + name +
          (f"  [{detail}]" if detail else ""))


# ------------------------------------------------------------- scratch state
TMP = Path(tempfile.mkdtemp(prefix="req001-test-"))
for attr in ("CLIENTS_FILE", "PENDING_FILE", "CODES_FILE",
             "REFRESH_FILE", "TOKENS_FILE"):
    setattr(oauth_as, attr, TMP / getattr(oauth_as, attr).name)

CLIENT_ID = "mcpgwc_req001test"
CLIENT_SECRET = "test-secret-not-a-real-one"
VERIFIER = "req001-test-verifier-0123456789abcdef"
CHALLENGE = base64.urlsafe_b64encode(
    hashlib.sha256(VERIFIER.encode()).digest()).rstrip(b"=").decode()
REDIRECT = "https://client.example/callback"


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def save(path, key, data):
    path.write_text(json.dumps({key: data}, indent=2))


def load(path, key):
    return json.loads(path.read_text()).get(key, {})


save(oauth_as.CLIENTS_FILE, "clients", {
    CLIENT_ID: {"client_name": "REQ-001 Test Client",
                "secret_sha256": sha(CLIENT_SECRET)},
})


def seed_pending(req_id):
    save(oauth_as.PENDING_FILE, "requests", {
        req_id: {
            "client_id": CLIENT_ID,
            "client_name": "REQ-001 Test Client",
            "redirect_uri": REDIRECT,
            "scope": "read offline_access",
            "state": "xyz",
            "code_challenge": CHALLENGE,
            "resource": "",
            "status": "approved",
            "created": int(time.time()),
        },
    })


def complete(req_id):
    scope = {
        "type": "http", "method": "GET",
        "path": "/oauth/authorize/complete",
        "query_string": f"req={req_id}".encode(),
        "headers": [],
    }
    return asyncio.run(oauth_as.authorize_complete(Request(scope)))


def redeem(code, verifier=VERIFIER):
    form = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": REDIRECT,
        "code_verifier": verifier,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
    }
    body = urllib.parse.urlencode(form).encode()

    async def receive():
        return {"type": "http.request", "body": body, "more_body": False}

    scope = {
        "type": "http", "method": "POST", "path": "/oauth/token",
        "headers": [(b"content-type",
                     b"application/x-www-form-urlencoded")],
    }
    return asyncio.run(oauth_as.token(Request(scope, receive)))


def code_from(resp):
    loc = resp.headers["location"]
    return urllib.parse.parse_qs(
        urllib.parse.urlsplit(loc).query)["code"][0]


def live_codes(req_id):
    return [e for e in load(oauth_as.CODES_FILE, "codes").values()
            if e.get("req_id") == req_id and not e["used"]
            and e["expires"] >= time.time()]


def status(req_id):
    return load(oauth_as.PENDING_FILE, "requests")[req_id]["status"]


# ------------------------------------------------------------- the REV5NC run
REQ = "REQ001A"
seed_pending(REQ)

r1 = complete(REQ)
record("1a complete#1 is 302", r1.status_code == 302,
       f"got {r1.status_code}")
code1 = code_from(r1)
record("1b status is 'issued' after mint", status(REQ) == "issued",
       status(REQ))
entries = [e for e in load(oauth_as.CODES_FILE, "codes").values()
           if e.get("req_id") == REQ]
record("1c exactly one code entry, carrying req_id, unused",
       len(entries) == 1 and not entries[0]["used"]
       and sha(code1) in load(oauth_as.CODES_FILE, "codes"))
record("1d exactly one live code", len(live_codes(REQ)) == 1)

# 2: the redirect is lost; the code expires unredeemed.
codes = load(oauth_as.CODES_FILE, "codes")
codes[sha(code1)]["expires"] = int(time.time()) - 1
save(oauth_as.CODES_FILE, "codes", codes)
record("2 code expired unredeemed; request still 'issued'",
       status(REQ) == "issued" and len(live_codes(REQ)) == 0)

r2 = complete(REQ)
record("3a complete#2 is 302", r2.status_code == 302,
       f"got {r2.status_code}")
code2 = code_from(r2)
codes = load(oauth_as.CODES_FILE, "codes")
record("3b a fresh code was minted", code2 != code1)
record("3c old code invalidated (used=True)", codes[sha(code1)]["used"])
record("3d exactly one live code after re-drive",
       len(live_codes(REQ)) == 1 and sha(code2) in codes)
record("3e status still 'issued'", status(REQ) == "issued",
       status(REQ))

r3 = redeem(code2)
body = json.loads(r3.body) if r3.status_code == 200 else {}
record("4a redemption succeeds", r3.status_code == 200,
       f"got {r3.status_code}")
record("4b refresh token minted", "refresh_token" in body)
record("4c status becomes 'completed' only on redemption",
       status(REQ) == "completed", status(REQ))
refresh = load(oauth_as.REFRESH_FILE, "tokens")
record("4d refresh store holds an entry for the client",
       any(e["client_id"] == CLIENT_ID for e in refresh.values()))
record("4e redeemed code is marked redeemed (not just used)",
       load(oauth_as.CODES_FILE, "codes")[sha(code2)].get("redeemed")
       is True)

n_codes = len(load(oauth_as.CODES_FILE, "codes"))
r4 = complete(REQ)
record("5a complete#3 returns the Already-completed page",
       r4.status_code == 200 and b"Already completed" in r4.body)
record("5b no mutation: code count and status unchanged",
       len(load(oauth_as.CODES_FILE, "codes")) == n_codes
       and status(REQ) == "completed")

r5 = redeem(code1)
record("6 invalidated old code cannot be redeemed",
       r5.status_code == 400, f"got {r5.status_code}")

# ------------------------------------------------------------- happy path
REQ2 = "REQ001B"
pend = load(oauth_as.PENDING_FILE, "requests")
pend[REQ2] = {
    "client_id": CLIENT_ID, "client_name": "REQ-001 Test Client",
    "redirect_uri": REDIRECT, "scope": "read offline_access",
    "state": "xyz", "code_challenge": CHALLENGE, "resource": "",
    "status": "approved", "created": int(time.time()),
}
save(oauth_as.PENDING_FILE, "requests", pend)
h1 = complete(REQ2)
hcode = code_from(h1)
bad = redeem(hcode, verifier="wrong-verifier-000000000000000000")
record("7a PKCE failure: no redemption, no completion, code stays live",
       bad.status_code == 400 and status(REQ2) == "issued"
       and len(live_codes(REQ2)) == 1)
h2 = redeem(hcode)
record("7b happy path: complete -> issued -> redeem -> completed",
       h1.status_code == 302 and status(REQ2) == "completed"
       and h2.status_code == 200)

# --------------------------------------- concurrency: two completes at once
import threading  # noqa: E402

REQ3 = "REQ001C"
pend = load(oauth_as.PENDING_FILE, "requests")
pend[REQ3] = dict(pend[REQ2], status="approved")
save(oauth_as.PENDING_FILE, "requests", pend)
outs = []
threads = [threading.Thread(
    target=lambda: outs.append(complete(REQ3))) for _ in range(2)]
for t in threads:
    t.start()
for t in threads:
    t.join()
record("8 two concurrent completes: both 302, exactly one live code",
       len(outs) == 2
       and all(o.status_code == 302 for o in outs)
       and len(live_codes(REQ3)) == 1 and status(REQ3) == "issued")

# --------------------------- persistence failure at the mint boundary (F1)
REQ4 = "REQ001D"
pend = load(oauth_as.PENDING_FILE, "requests")
pend[REQ4] = dict(pend[REQ2], status="approved")
save(oauth_as.PENDING_FILE, "requests", pend)
orig_save = oauth_as._save


def flaky_save(path, key, data):
    if path == oauth_as.PENDING_FILE:
        raise OSError("injected pending-save failure")
    return orig_save(path, key, data)


oauth_as._save = flaky_save
raised = False
try:
    complete(REQ4)
except OSError:
    raised = True
finally:
    oauth_as._save = orig_save
orphans = [e for e in load(oauth_as.CODES_FILE, "codes").values()
           if e.get("req_id") == REQ4 and not e["used"]]
record("9a injected pending-save failure surfaces; code saved, "
       "status still 'approved'",
       raised and status(REQ4) == "approved" and len(orphans) == 1)
r9 = complete(REQ4)
record("9b re-drive after the failure invalidates the orphan: "
       "exactly one live code",
       r9.status_code == 302 and len(live_codes(REQ4)) == 1
       and status(REQ4) == "issued")

failed = [n for n, ok in RESULTS if not ok]
print(f"SUMMARY: {len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed"
      + (f"; FAILED: {failed}" if failed else ""))
sys.exit(1 if failed else 0)
