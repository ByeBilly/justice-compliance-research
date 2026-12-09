import json,sqlite3,hashlib
from build_db import ROOT,build
p=build()
with sqlite3.connect(p) as db:
    tables=[r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    counts={t:db.execute('SELECT count(*) FROM "'+t+'"').fetchone()[0] for t in tables}
    metrics={'table_rows':counts,'verified_historical_intervals':db.execute("SELECT count(*) FROM sources WHERE status='verified_historical'").fetchone()[0],'primary_text_provisions':db.execute("SELECT count(*) FROM provisions WHERE text_status='primary_text_read'").fetchone()[0],'distinct_source_urls':db.execute('SELECT count(DISTINCT url) FROM sources').fetchone()[0],'database_bytes':p.stat().st_size,'database_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'integrity':db.execute('PRAGMA integrity_check').fetchone()[0],'foreign_key_errors':len(db.execute('PRAGMA foreign_key_check').fetchall())}
print(json.dumps(metrics,indent=2))
