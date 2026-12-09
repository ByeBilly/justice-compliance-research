PRAGMA foreign_keys=ON;
CREATE TABLE sources(id TEXT PRIMARY KEY,jurisdiction TEXT NOT NULL,kind TEXT NOT NULL,title TEXT NOT NULL,pinpoint TEXT NOT NULL,url TEXT NOT NULL,version_date TEXT,effective_from TEXT,effective_to TEXT,status TEXT NOT NULL CHECK(status IN ('later_version','secondary_copy','catalogue','history_index','verified_historical')),notes TEXT NOT NULL,CHECK(effective_to IS NULL OR (effective_from IS NOT NULL AND effective_to > effective_from)),CHECK(status <> 'verified_historical' OR (effective_from IS NOT NULL AND effective_to IS NOT NULL)));
CREATE TABLE obligations(id TEXT PRIMARY KEY,source_id TEXT NOT NULL REFERENCES sources(id),actor TEXT NOT NULL,topic TEXT NOT NULL,question TEXT NOT NULL,status TEXT NOT NULL CHECK(status IN ('research_pending','reviewed')));
CREATE INDEX sources_dates ON sources(status,effective_from,effective_to);
CREATE INDEX obligations_source ON obligations(source_id);
