"""Adds the long-range themes to an existing build (i/<theme>/<band>.bin plus manifest entries).
longRange : the first move of the solution is a bishop, rook or queen travelling 5+ squares
edgeToEdge: the same, travelling the full 7 squares
Positions must match build_data.py exactly, so this repeats its ranking and chunk numbering."""
import sys, io, csv, os, json, gzip, random
from array import array
import zstandard, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from longrange_lib import solver_slides
src, out = sys.argv[1], sys.argv[2]
CH = 512
THEMES = {'longRange': 5, 'edgeToEdge': 7}
def rows():
    with open(src,'rb') as f:
        rd = csv.reader(io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f), encoding='utf-8'))
        next(rd)
        for row in rd: yield row
M = json.load(open(out + '/manifest.json'))
BS, bmin = M['bandSize'], M['bandMin']; nb = len(M['bandStart']) - 1
rat = array('H')
for row in rows(): rat.append(int(row[3]))
r = np.frombuffer(rat, dtype=np.uint16); n = len(r)
order = np.argsort(r, kind='stable'); rank = np.empty(n, dtype=np.uint32); rank[order] = np.arange(n, dtype=np.uint32)
del order
cnt = [0]*((n + CH - 1)//CH); idx = {}; samples = []
for i, row in enumerate(rows()):
    c = int(rank[i]) // CH; k = cnt[c]; cnt[c] = k + 1; g = c*CH + k
    s = solver_slides(row[1], row[2].split())
    d = max([dd for kk, p, dd, cap in s if kk == 0], default=0)
    if d < 5: continue
    b = int(row[3]) // BS - bmin
    for t, need in THEMES.items():
        if d >= need: idx.setdefault((t, b), array('I')).append(g)
    if random.random() < 0.0005: samples.append((g, row[0]))
bad = 0
for g, pid in samples:
    c = g // CH
    lines = gzip.decompress(open('%s/c/%02d/%d.gz' % (out, c % 100, c),'rb').read()).decode().split('\n')
    if not lines[g % CH].startswith(pid + '|'): bad += 1
print('position check', len(samples), 'bad', bad, flush=True); assert bad == 0
def varint(a):
    a = np.sort(np.frombuffer(a, dtype=np.uint32)); dl = np.diff(a, prepend=np.uint32(0)).tolist(); o = bytearray()
    for v in dl:
        while v >= 128: o.append((v & 127) | 128); v >>= 7
        o.append(v)
    return bytes(o)
for t in THEMES:
    M['counts'][t] = [0]*nb
    if t not in M['themes']: M['themes'].append(t)
tot = 0
for (t, b), a in idx.items():
    M['counts'][t][b] = len(a); d = out + '/i/' + t; os.makedirs(d, exist_ok=True)
    data = varint(a); tot += len(data); open('%s/%d.bin' % (d, b), 'wb').write(data)
M['themes'].sort()
json.dump(M, open(out + '/manifest.json','w'), separators=(',',':'))
print({t: sum(M['counts'][t]) for t in THEMES}, 'bytes', tot)
