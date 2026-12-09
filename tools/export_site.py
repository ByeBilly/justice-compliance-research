import json,sqlite3
from build_db import ROOT,build
from query import TABLES,fields
with sqlite3.connect(build()) as db:
    result={}
    for table in TABLES:
        cols=fields(db,table)
        result[table]={'fields':cols,'rows':[dict(zip(cols,r)) for r in db.execute(f'SELECT * FROM "{table}" ORDER BY '+','.join(f'"{c}"' for c in cols))]}
(ROOT/'site/dataset.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
