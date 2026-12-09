# Query reference
Run python tools/build_db.py first. Use --schema to discover every queryable table and field. All fields support eq/ne/lt/lte/gt/gte/contains/prefix/isnull/notnull; supply an empty value for null operators. Multiple filters are ANDed. Search is literal substring across all fields. Sort, select columns, paginate and export JSON/CSV.
```sh
python tools/query.py --schema
python tools/query.py --table obligation_details --filter actor eq Police --filter topic eq Disclosure --sort title --format csv
python tools/query.py --table sources --filter jurisdiction eq Queensland --filter status eq later_version --columns id title url
python tools/query.py --table obligation_details --as-of 2006-02-20
python tools/query.py --table source_relations --filter relation eq amends
```
The CLI uses allowlisted identifiers and bound parameters, read-only SQLite. CSV CLI export is raw data for programmatic use; do not open untrusted CSV in spreadsheets without formula-injection protection. Browser export neutralises common spreadsheet formula prefixes. Browser filters operate on exported data in memory; for large datasets use SQLite CLI or a future paginated API. Browser sorting is locale-based; CLI sorting uses SQLite collation. No verified historical records yet. Current effective intervals are inclusive start/exclusive end. Review is a separate record and never guarantees legal applicability.
