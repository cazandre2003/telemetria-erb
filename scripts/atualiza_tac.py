"""Base de TACs para o TelemetrIA.

Baixa tac_full.csv de github.com/MoazEb/tac-database (MIT) e gera tac.gz no formato compacto
lido pela ferramenta:  linhas "modelo|código|ano", uma linha em branco e depois "deltaTAC_hex,índice_hex"
(TACs em ordem crescente).  Publica tac-versao.json com data, contagens e hash do CSV de origem."""
import csv, gzip, hashlib, io, json, re, sys, urllib.request, datetime, os

SRC = 'https://raw.githubusercontent.com/MoazEb/tac-database/main/tac_full.csv'
ACR = {'HTC', 'LG', 'ZTE', 'TCL', 'BLU', 'HP', 'IBM', 'NEC', 'BQ', 'CAT', 'RCA', 'NIU', 'TP-LINK', 'D-LINK', 'IIIF150', 'ALCATEL', 'BLACKVIEW'}
KEEP_UP = {'HTC', 'LG', 'ZTE', 'TCL', 'BLU', 'HP', 'IBM', 'NEC', 'BQ', 'RCA', 'NIU', 'POCO', 'OPPO', 'BLU', 'HMD', 'CMF'}
YEAR = re.compile(r'((?:19|20)\d\d)$')

SPECIAL = {'IPHONE': 'iPhone', 'IPAD': 'iPad', 'IPOD': 'iPod', 'IMAC': 'iMac', 'MACBOOK': 'MacBook', 'AIRPODS': 'AirPods'}
def word(w):
    if w.upper() in SPECIAL: return SPECIAL[w.upper()]
    if any(ch.isdigit() for ch in w) or w in KEEP_UP or not w.isupper(): return w
    return w.capitalize()

def title(s):
    return ' '.join(word(w) for w in s.split())

def convert(brand, specs):
    specs = (specs or '').strip()
    parts = [p.strip() for p in specs.split(',') if p.strip()]
    year = ''
    for i in range(len(parts) - 1, -1, -1):
        if re.fullmatch(r'(?:19|20)\d\d', parts[i]):
            year = parts.pop(i); break
    parts = [p for p in parts if not re.fullmatch(r'(?i)(global|[a-z]+(?: [a-z]+)?) model|global', p)]
    if not parts: return title(brand), '', year
    name = title(parts[0])
    code = ''
    if len(parts) > 1:
        code = parts[1]
        m = YEAR.search(code)
        if m and not year: year = m.group(1)
        if m: code = code[:m.start()].rstrip()
        bw = brand.split()
        if code.lower().startswith(brand.lower() + ' '): code = code[len(brand) + 1:]
        elif bw and code.lower().startswith(bw[0].lower() + ' '): code = code[len(bw[0]) + 1:]
        if name.lower() == brand.lower() and code.lower().startswith(brand.lower() + ' '): code = code[len(brand) + 1:]
    return name, code.strip(), year

def build(csv_text):
    rows = {}
    for r in csv.DictReader(io.StringIO(csv_text)):
        t = (r.get('TAC') or '').strip()
        if not t.isdigit(): continue
        rows[int(t)] = convert((r.get('Brand') or '').strip(), r.get('SPECS'))
    models, idx = [], {}
    lines, prev = [], 0
    for tac in sorted(rows):
        key = '|'.join(rows[tac])
        if key not in idx: idx[key] = len(models); models.append(key)
        lines.append('%x,%x' % (tac - prev, idx[key])); prev = tac
    txt = '\n'.join(models) + '\n\n' + '\n'.join(lines)
    return gzip.compress(txt.encode('utf-8'), 9, mtime=0), len(rows), len(models)

def main(out='.'):
    req = urllib.request.Request(SRC, headers={'User-Agent': 'TelemetrIA-TAC/1.0'})
    raw = urllib.request.urlopen(req, timeout=120).read()
    sha = hashlib.sha256(raw).hexdigest()
    vpath = os.path.join(out, 'tac-versao.json')
    old = json.load(open(vpath)) if os.path.exists(vpath) else {}
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    if old.get('origemSha256') == sha and os.path.exists(os.path.join(out, 'tac.gz')) and '--forcar' not in sys.argv:
        old['verificadoEm'] = now; json.dump(old, open(vpath, 'w'), ensure_ascii=False, indent=1); print('sem mudança na origem'); return
    gz, n, m = build(raw.decode('utf-8', 'replace'))
    open(os.path.join(out, 'tac.gz'), 'wb').write(gz)
    v = {'fonte': 'github.com/MoazEb/tac-database (MIT)', 'versao': hashlib.sha256(gz).hexdigest()[:16], 'tacs': n, 'modelos': m,
         'bytes': len(gz), 'origemSha256': sha, 'geradoEm': now, 'verificadoEm': now}
    json.dump(v, open(vpath, 'w'), ensure_ascii=False, indent=1); print(v)

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '.')
