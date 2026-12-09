import argparse, sqlite3, json
from datetime import date
from build_db import ROOT
def query(db,search='',as_of=None):
    sql='SELECT * FROM sources WHERE (title LIKE ? OR notes LIKE ? OR pinpoint LIKE ?)'
    args=[f'%{search}%']*3
    if as_of:
        date.fromisoformat(as_of)
        sql+=" AND status='verified_historical' AND effective_from<=? AND effective_to>?"
        args.extend([as_of,as_of])
    return [dict(r) for r in db.execute(sql+' ORDER BY id',args)]
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--search',default='');p.add_argument('--as-of');a=p.parse_args()
    with sqlite3.connect((ROOT/'data/justice-compliance.db').as_uri()+'?mode=ro',uri=True) as db:
        db.row_factory=sqlite3.Row
        print(json.dumps(query(db,a.search,a.as_of),indent=2))
