CREATE TABLE IF NOT EXISTS videos (
  slug TEXT PRIMARY KEY,
  date TEXT NOT NULL,
  slot INTEGER NOT NULL,
  topic TEXT NOT NULL,
  main_subject TEXT, subtopic TEXT, category TEXT, premise TEXT, angle TEXT, hook TEXT,
  script TEXT,
  output_dir TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'in_progress',     -- in_progress | completed | failed | superseded
  quality_json TEXT, metadata_json TEXT, sources_json TEXT,
  publication_status TEXT NOT NULL DEFAULT 'unpublished',
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (date, slot)
);
