"""Load SAT Competition 2026 main-track scores + GBD track tags + LymphoSAT bundle manifest."""
import re, csv, html, json, os, collections

SAT = os.path.join if False else None
BASE = os.environ.get('SAT2026_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'))
BASE = os.path.normpath(BASE)

def load_gbd():
    h = open(os.path.join(BASE, 'gbd.html'), encoding='utf-8', errors='ignore').read()
    body = h[h.find('<tbody>'):h.find('</tbody>')]
    rows = re.findall(r'<tr>(.*?)</tr>', body, flags=re.S)
    out = []
    for r in rows:
        c = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip()
             for x in re.findall(r'<td>(.*?)</td>', r, flags=re.S)]
        if len(c) == 9:          # one row has an empty isohash2 cell rendered without <td>
            c = c[:7] + [''] + c[7:]
        assert len(c) == 10, c
        out.append(dict(hash=c[0], isohash=c[1], family=c[2], author=c[3], result=c[4],
                        minisat1m=c[6], isohash2=c[7], filename=c[8], track=c[9]))
    assert len(out) == 400
    for d in out:
        toks = set(d['track'].split(','))
        d['prior_track'] = bool(toks - {'main_2026', 'submissions_2026'})
        d['submitted_2026'] = 'submissions_2026' in toks
        if d['submitted_2026'] and not d['prior_track']:
            d['cls'] = 'new'
        elif toks == {'main_2026'}:
            d['cls'] = 'only26'
        else:
            d['cls'] = 'old'
    return out

def load_scores():
    rows = list(csv.DictReader(open(os.path.join(BASE, 'scores.csv'))))
    assert len(rows) == 13200
    for r in rows:
        r['score'] = float(r['score']); r['runtime'] = float(r['runtime'])
        m = re.match(r'(.*)\[([^\]]+)\]$', r['solverid'])
        r['solver'], r['tag'] = m.group(1), m.group(2)
    return rows

def load_bundle():
    p = os.path.join(BASE, 'green_src/green/lymphosat/src/solver/bundle.json')
    return json.load(open(p))
