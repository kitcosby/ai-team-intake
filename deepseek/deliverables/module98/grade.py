import json, re, collections, sys
src = open('/home/hatch/workspace/deepseek/module98_source_section.txt', encoding='utf-8').read()
rows = [json.loads(l) for l in open('/home/hatch/workspace/deepseek/deliverables/module98/manifest.jsonl', encoding='utf-8') if l.strip()]
KEYS = ["id","claim","source_span","scope","rationale","dependencies","verification_job","label"]
def norm(s):
    return re.sub(r'\s+', ' ', s).strip()
def norm2(s):  # also collapse spaces around line joins entirely (strict second normalization used in prior modules)
    return re.sub(r'\s+', '', s)
nsrc, nsrc2 = norm(src), norm2(src)
ids = [r['id'] for r in rows]
print('rows', len(rows))
print('ids_sequential', ids == [f'vol1-b2-2VIIHIJKLled-c{i}' for i in range(1, len(rows)+1)])
print('keys_exact_all', all(list(r.keys()) == KEYS for r in rows))
idset = set(ids)
bad_deps = [(r['id'], d) for r in rows for d in r['dependencies'] if d not in idset or d == r['id']]
print('bad_deps', bad_deps)
print('labels', dict(collections.Counter(str(r['label']) for r in rows)))
miss1 = [r['id'] for r in rows if norm(r['claim']) not in nsrc]
miss2 = [r['id'] for r in rows if norm2(r['claim']) not in nsrc2]
print('verbatim_norm1_miss', miss1)
print('verbatim_norm2_miss', miss2)
# coverage: every non-empty source line must appear in the joined claims (norm2)
joined = norm2(' '.join(r['claim'] for r in rows))
uncovered = [ln for ln in src.splitlines() if ln.strip() and norm2(ln) not in joined]
print('uncovered_source_lines', uncovered)
# glyph counts claims vs source
glyphs = ['ε','√','π','∈','−','²','±','∎','·','∞','≠','α','—','–']
for g in glyphs:
    c = sum(r['claim'].count(g) for r in rows); s = src.count(g)
    if c != s: print('glyph_mismatch', repr(g), 'claims', c, 'source', s)
print('glyph_check_done')
# mojibake scan
bad = [r['id'] for r in rows if any(ord(ch) > 0x2500 for ch in json.dumps(r, ensure_ascii=False)) ]
print('suspicious_codepoints_rows', bad)
