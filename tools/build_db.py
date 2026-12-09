import csv, sqlite3
from pathlib import Path
from datetime import date
ROOT=Path(__file__).resolve().parents[1]
def build(target=None):
    target=Path(target or ROOT/'data/justice-compliance.db')
    target.parent.mkdir(parents=True,exist_ok=True)
    tmp=target.with_suffix('.tmp')
    if tmp.exists(): tmp.unlink()
    try:
        with sqlite3.connect(tmp) as db:
            db.executescript((ROOT/'schema.sql').read_text())
            for table,fields in [('sources','id jurisdiction kind title pinpoint url version_date effective_from effective_to status notes'),('obligations','id source_id actor topic question status')]:
                cols=fields.split()
                with (ROOT/'data'/f'{table}.csv').open(newline='',encoding='utf-8') as f:
                    reader=csv.DictReader(f)
                    if reader.fieldnames!=cols: raise ValueError(f'{table}: unexpected columns')
                    for row in reader:
                        if None in row or any(v is None for v in row.values()): raise ValueError('Malformed CSV')
                        for key in ('version_date','effective_from','effective_to'):
                            if row.get(key): date.fromisoformat(row[key])
                        if table=='sources' and not row['url'].startswith('https://'): raise ValueError('HTTPS source required')
                        vals=[(row[c] or None) if c in ('version_date','effective_from','effective_to') else row[c] for c in cols]
                        db.execute(f"INSERT INTO {table} VALUES ({','.join('?' for _ in cols)})",vals)
            if db.execute('PRAGMA integrity_check').fetchone()!=('ok',): raise ValueError('Integrity failure')
        tmp.replace(target)
    finally:
        if tmp.exists(): tmp.unlink()
    return target
if __name__=='__main__': print(build())
