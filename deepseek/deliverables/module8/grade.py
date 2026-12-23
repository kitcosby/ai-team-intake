import json, re, collections, sys

src = open('/home/hatch/workspace/deepseek/module8_source_section.txt').read()
def norm(s):
    return re.sub(r'\s+', ' ', s).strip().lower()
src_n = norm(src)

rows, bad = [], []
for fn in ['manifest_part1.jsonl','manifest_part2.jsonl']:
    for i, line in enumerate(open(f'/home/hatch/workspace/deepseek/deliverables/module8/{fn}'), 1):
        line = line.strip()
        if not line: continue
        try:
            rows.append(json.loads(line))
        except Exception as e:
            bad.append((fn, i, str(e), line[:120]))

print(f"parsed rows: {len(rows)}  unparseable lines: {len(bad)}")
for b in bad: print("BADLINE:", b)

ids = [r.get('id','') for r in rows]
nums = []
for i in ids:
    m = re.search(r'-c(\d+)$', i)
    nums.append(int(m.group(1)) if m else None)
print("id range:", min(n for n in nums if n), "-", max(n for n in nums if n))
seq_ok = nums == list(range(1, len(rows)+1))
print("ids strictly sequential 1..N in order:", seq_ok)
if not seq_ok:
    print("id sequence as parsed:", nums)
dups = [k for k,v in collections.Counter(ids).items() if v>1]
print("duplicate ids:", dups)

idset = set(ids)
dep_bad = []
for r in rows:
    for d in r.get('dependencies', []):
        if d not in idset: dep_bad.append((r['id'], d))
print("dangling dependency refs:", dep_bad)

print("label tally:", dict(collections.Counter(r.get('label') for r in rows)))
allowed = {"PROVED","CHECKED","ASSERTED","INCOMPLETE","STANDARD","DEFINITION",None}
print("labels outside allowed set:", [r['id'] for r in rows if r.get('label') not in allowed])
print("upgrades (PROVED/CHECKED):", [r['id'] for r in rows if r.get('label') in ("PROVED","CHECKED")])

ver, miss = [], []
for r in rows:
    c = norm(r.get('claim',''))
    if c.startswith('[spine'): ver.append(r['id']); continue
    (ver if c in src_n else miss).append(r['id'])
print(f"verbatim-in-source: {len(ver)} / {len(rows)}")
print("NOT verbatim in source:", miss)
