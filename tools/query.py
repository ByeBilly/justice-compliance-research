import argparse, sqlite3, json, csv, sys
from datetime import date
from build_db import ROOT
TABLES=('sources','obligations','obligation_details','jurisdictions','source_kinds','actors','topics','instruments','source_versions','obligation_records','obligation_sources','source_relations','reviews','provisions','provision_details')
OPS={'eq':'=','ne':'!=','lt':'<','lte':'<=','gt':'>','gte':'>=','contains':'LIKE','prefix':'LIKE','isnull':'IS NULL','notnull':'IS NOT NULL'}
def fields(db,table):
    if table not in TABLES: raise ValueError('Unknown table')
    return [r[1] for r in db.execute(f'PRAGMA table_info("{table}")')]
def escape_like(s): return s.replace('!','!!').replace('%','!%').replace('_','!_')
def query(db,search='',as_of=None,table='sources',filters=(),sort=None,descending=False,limit=100,offset=0,columns=None):
    cols=fields(db,table)
    selected=columns or cols
    if any(c not in cols for c in selected) or (sort and sort not in cols): raise ValueError('Unknown field')
    if not 1<=limit<=10000 or offset<0: raise ValueError('Invalid pagination')
    where=[];args=[]
    if search:
        where.append('('+' OR '.join(f'CAST("{c}" AS TEXT) LIKE ? ESCAPE \'!\'' for c in cols)+')')
        args.extend(['%'+escape_like(search)+'%']*len(cols))
    for field,op,value in filters:
        if field not in cols or op not in OPS: raise ValueError('Unknown filter field/operator')
        if op in ('isnull','notnull'): where.append(f'"{field}" {OPS[op]}')
        elif op in ('contains','prefix'):
            where.append(f'CAST("{field}" AS TEXT) LIKE ? ESCAPE \'!\'')
            args.append(('%' if op=='contains' else '')+escape_like(value)+'%')
        else: where.append(f'"{field}" {OPS[op]} ?');args.append(value)
    if as_of:
        if date.fromisoformat(as_of).isoformat()!=as_of: raise ValueError('Use ISO date')
        status='source_status' if table=='obligation_details' else 'status'
        if table not in ('sources','source_versions','obligation_details'): raise ValueError('Historical filter requires a version-aware table')
        where.append(f'"{status}"=\'verified_historical\' AND effective_from<=? AND effective_to>?');args.extend([as_of,as_of])
    order=[sort] if sort else []
    order.extend(c for c in cols if c not in order)
    sql='SELECT '+','.join(f'"{c}"' for c in selected)+f' FROM "{table}"'
    if where: sql+=' WHERE '+' AND '.join(where)
    sql+=' ORDER BY '+','.join(f'"{c}"'+(' DESC' if descending and c==sort else ' ASC') for c in order)+' LIMIT ? OFFSET ?'
    return [dict(zip(selected,r)) for r in db.execute(sql,args+[limit,offset])]
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--table',choices=TABLES,default='sources');p.add_argument('--search',default='');p.add_argument('--as-of');p.add_argument('--filter',nargs=3,action='append',default=[],metavar=('FIELD','OP','VALUE'));p.add_argument('--sort');p.add_argument('--desc',action='store_true');p.add_argument('--limit',type=int,default=100);p.add_argument('--offset',type=int,default=0);p.add_argument('--columns',nargs='+');p.add_argument('--format',choices=['json','csv'],default='json');p.add_argument('--schema',action='store_true');a=p.parse_args()
    try:
        with sqlite3.connect((ROOT/'data/justice-compliance.db').as_uri()+'?mode=ro',uri=True) as db:
            if a.schema: print(json.dumps({t:fields(db,t) for t in TABLES},indent=2))
            else:
                rows=query(db,a.search,a.as_of,a.table,a.filter,a.sort,a.desc,a.limit,a.offset,a.columns)
                if a.format=='json': print(json.dumps(rows,indent=2,ensure_ascii=False))
                else:
                    w=csv.DictWriter(sys.stdout,fieldnames=a.columns or fields(db,a.table));w.writeheader();w.writerows(rows)
    except (ValueError,sqlite3.Error) as e: p.error(str(e))
