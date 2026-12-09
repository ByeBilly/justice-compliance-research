import csv, sqlite3, hashlib, os, tempfile
from pathlib import Path
from datetime import date
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
def read_rows(name, fields):
    with (ROOT/'data'/f'{name}.csv').open(newline='',encoding='utf-8') as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=fields.split(): raise ValueError(f'{name}: unexpected columns')
        for row in reader:
            if None in row or any(v is None for v in row.values()): raise ValueError(f'{name}: malformed CSV')
            yield row
def key(*values):
    return hashlib.sha256('\0'.join(values).encode()).hexdigest()[:24]
def build(target=None):
    target=Path(target or ROOT/'data/justice-compliance.db')
    target.parent.mkdir(parents=True,exist_ok=True)
    fd,name=tempfile.mkstemp(dir=target.parent,suffix='.tmp');os.close(fd);tmp=Path(name)
    try:
        with sqlite3.connect(tmp) as db:
            db.executescript((ROOT/'schema.sql').read_text())
            for r in read_rows('sources','id jurisdiction kind title pinpoint url version_date effective_from effective_to status notes'):
                for field in ('version_date','effective_from','effective_to'):
                    if r[field] and date.fromisoformat(r[field]).isoformat()!=r[field]: raise ValueError('Use ISO date')
                u=urlsplit(r['url'])
                if u.scheme!='https' or not u.hostname or u.username or u.password: raise ValueError('Invalid source URL')
                j=key(r['jurisdiction']);i=key(j,r['title'])
                db.execute('INSERT OR IGNORE INTO jurisdictions VALUES (?,?)',(j,r['jurisdiction']))
                db.execute('INSERT OR IGNORE INTO source_kinds VALUES (?)',(r['kind'],))
                db.execute('INSERT OR IGNORE INTO instruments VALUES (?,?,?)',(i,j,r['title']))
                db.execute('INSERT INTO source_versions VALUES (?,?,?,?,?,?,?,?,?,?)',(r['id'],i,r['kind'],r['pinpoint'],r['url'],r['version_date'] or None,r['effective_from'] or None,r['effective_to'] or None,r['status'],r['notes']))
            for r in read_rows('obligations','id source_id actor topic question status'):
                a=key(r['actor']);t=key(r['topic'])
                db.execute('INSERT OR IGNORE INTO actors VALUES (?,?)',(a,r['actor']))
                db.execute('INSERT OR IGNORE INTO topics VALUES (?,?)',(t,r['topic']))
                values=(r['id'],a,t,r['question'],r['status'])
                prior=db.execute('SELECT * FROM obligation_records WHERE id=?',(r['id'],)).fetchone()
                if prior is None: db.execute('INSERT INTO obligation_records VALUES (?,?,?,?,?)',values)
                elif prior!=values: raise ValueError('Conflicting obligation ID')
                db.execute('INSERT INTO obligation_sources VALUES (?,?)',(r['id'],r['source_id']))
            for name,fields in [('source_relations','id from_source_id to_source_id relation pinpoint verification_status'),('reviews','id source_id review_date reviewer method verdict notes'),('provisions','id source_id instrument section printed_pages actor topic summary text_status applicability_status')]:
                cols=fields.split()
                for r in read_rows(name,fields):
                    if name=='reviews' and date.fromisoformat(r['review_date']).isoformat()!=r['review_date']: raise ValueError('Use ISO date')
                    db.execute(f"INSERT INTO {name} VALUES ({','.join('?' for _ in cols)})",[r[c] for c in cols])
            if db.execute("SELECT id FROM source_versions v WHERE status='verified_historical' AND NOT EXISTS (SELECT 1 FROM reviews r WHERE r.source_id=v.id AND verdict='verified')").fetchall(): raise ValueError('Verified historical sources require review record')
            if db.execute('PRAGMA integrity_check').fetchone()!=('ok',) or db.execute('PRAGMA foreign_key_check').fetchall(): raise ValueError('Integrity failure')
        tmp.replace(target)
    finally:
        if tmp.exists(): tmp.unlink()
    return target
if __name__=='__main__': print(build())
