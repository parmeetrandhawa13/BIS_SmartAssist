# BIS SmartAssist Data Guide

Use manually curated, verified records from official BIS, Government Gazette, or other authorized sources. Do not paste restricted full-text standards unless your team has the required rights.

## Importing Records

1. Copy `.env.example` to `.env`.
2. Put CSV or JSON files in the matching `data/` subfolder.
3. Run:

```bash
cd BIS-SmartAssist
python scripts/import_data.py standards data/standards/verified.json
python scripts/import_data.py qco_entries data/qco/verified.csv
```

Every record should include a source URL and `last_verified` date. Demo records are labeled `DEMO DATA - REPLACE WITH VERIFIED OFFICIAL SOURCE` and must not be treated as official compliance advice.

## Vector Index

The MVP writes retrievable chunks into SQLite through `scripts/build_index.py`. If `chromadb` and `sentence-transformers` are installed and the configured local model is available, the same command also builds the Chroma semantic index. If that stack is unavailable, the command skips Chroma and SQLite retrieval continues to work.

- `source_type`
- `source_id`
- `standard_number`
- `title`
- `source_url`
- `last_verified`
