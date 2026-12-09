# Justice Compliance Research
Open-source, source-led historical Australian criminal justice research. Initial scope: Queensland, 2002–2010. This project is independent of any individual case and makes no findings about any person's conduct.
## Quick start
Python 3.11+; no third-party packages required.
```sh
python tools/build_db.py
python -m unittest discover -s tests -v
python tools/query.py --search disclosure
python tools/query.py --as-of 2006-02-20
python tools/export_site.py
python -m http.server 8765 -d site
```
The SQLite database is rebuilt locally or in CI from version-controlled CSV records. The browser interface works over HTTP, not file://. CI uploads the generated database as an artifact; no automatic public deployment. Historical query returns only explicitly verified effective intervals, not later versions or catalogue leads. Empty results mean coverage is missing, not that no duty existed.
## Contents
- data/sources.csv: source index with provenance and version status
- data/obligations.csv: reviewable research questions and linked sources
- schema.sql and tools/: reproducible database and query tools
- site/: static public research interface
- AGENTS.md, MEMORY.md, JOURNAL.md: portable research continuity
## Limits
Initial source index is not a comprehensive archive. No exact 2002–2010 statutory version has yet been validated. No automated source scraping or legal inference. This is research infrastructure, not legal advice.
## Licensing
Code MIT (LICENSE); original documentation and dataset annotations CC BY 4.0; linked third-party materials remain under their own terms. No third-party full texts reproduced. See CONTRIBUTING.md.
