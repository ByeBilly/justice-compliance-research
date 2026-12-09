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

## Advanced relational search
See [query reference](docs/QUERY.md). The database normalizes jurisdictions, instruments, versions, source types, actors, topics, obligations, obligation-source links, source relations and reviews. Three views provide convenient joined records. CLI supports filtering every field, multi-filter AND, sorting, pagination, projection, JSON/CSV export and verified as-of queries. Browser interface uses the generated dataset.json; run export_site.py before serving. For large datasets use SQLite directly; server-side API and performance benchmarks are future work. Cloud build for the relational upgrade passed: https://github.com/ByeBilly/justice-compliance-research/actions/runs/48204739305.

## Primary-text research and measurable growth
Run `python tools/metrics.py` to rebuild and report database bytes, SHA-256, table counts and integrity. Query `python tools/query.py --table provision_details --filter actor eq Police` to retrieve primary-text summaries with source URLs and printed pages. These summaries reflect the original enactment, not verified applicability at a later date. Independent review and historical amendments remain outstanding.

## Research navigation
Start with the [direct research links and reading guide](docs/SOURCES.md). Follow original documents and inspect datasets without needing command-line skills. Research findings should link directly to their supporting material.
