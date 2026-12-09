import csv,json
from build_db import ROOT
with (ROOT/'data/sources.csv').open(newline='',encoding='utf-8') as f:
    rows=list(csv.DictReader(f))
(ROOT/'site/sources.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
