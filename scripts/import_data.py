import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.database.database import get_connection, init_db
from build_index import rebuild_index


TABLE_COLUMNS = {
    "standards": ["standard_number", "title", "scope", "category", "status", "year", "related_standards", "source_name", "source_url", "last_verified", "notes"],
    "qco_entries": ["product_category", "product_description", "standard_number", "qco_title", "issuing_authority", "mandatory", "effective_date", "source_url", "last_verified"],
    "faqs": ["question", "answer", "category", "source_name", "source_url", "last_verified"],
    "schemes": ["scheme_name", "description", "eligibility", "process", "source_url", "last_verified"],
    "hallmarking": ["topic", "content", "source_url", "last_verified"],
}


def load_records(path: Path) -> list[dict]:
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else [data]
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def import_records(table: str, path: Path) -> int:
    if table not in TABLE_COLUMNS:
        raise ValueError(f"Unsupported table: {table}")
    records = load_records(path)
    columns = TABLE_COLUMNS[table]
    for record in records:
        missing = [column for column in columns if column not in record]
        if missing:
            raise ValueError(f"Record is missing columns: {', '.join(missing)}")
    placeholders = ", ".join("?" for _ in columns)
    statement = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})"
    init_db()
    with get_connection() as conn:
        conn.executemany(statement, [[record.get(column) for column in columns] for record in records])
        conn.commit()
    rebuild_index()
    return len(records)


def main() -> None:
    parser = argparse.ArgumentParser(description="Import verified BIS SmartAssist CSV/JSON data.")
    parser.add_argument("table", choices=TABLE_COLUMNS.keys())
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    count = import_records(args.table, args.path)
    print(f"Imported {count} records into {args.table} and rebuilt index.")


if __name__ == "__main__":
    main()
