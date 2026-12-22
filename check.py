"""Validate tools.json and regenerate both public comparison formats."""
import csv, json, re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

tools = json.loads(Path("tools.json").read_text())
keys = "name category task price limit question source docs checked".split()
assert tools and len({t['name'].casefold() for t in tools}) == len(tools)
for t in tools:
    assert set(t) == set(keys), t
    for k, v in t.items():
        assert isinstance(v,str) and v.strip() == v and 0 < len(v) <= 360
        assert v[0] not in '=+-@' and not re.search(r'[\r\n<>|\[\]\\]',v)
    for k in ('docs','source'):
        u = urlsplit(t[k])
        assert u.scheme == 'https' and u.hostname and not u.username and ')' not in t[k]
    assert date.fromisoformat(t['checked']) <= date.today()
    assert t['category'] in ['Visibility','Agent experience','Buyer research']
with open('tools.csv','w',newline='') as f:
    w=csv.DictWriter(f,keys,lineterminator='\n')
    w.writeheader()
    w.writerows(tools)
with open('COMPARISON.md','w') as f:
    print('# AI Vis tool comparison\n\nVendor documentation only. Prices apply to the named plan. Check the source for local billing terms.\n',file=f)
    for category in sorted({t['category'] for t in tools}):
        print('## '+category+'\n\n| Tool | Task | Selected offer | Limits | Ask before buying | Checked |\n|---|---|---|---|---|---|',file=f)
        for t in tools:
            if t['category']==category:
                print('| [{name}]({docs}) | {task} | [{price}]({source}) | {limit} | {question} | {checked} |'.format(**t),file=f)
        if category != "Visibility": print(file=f)
