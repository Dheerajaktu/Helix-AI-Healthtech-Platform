#!/usr/bin/env python3
"""
Hospital PDF  ->  CSV  ->  MySQL

Pipeline
    1. Read every table row from the PDF (pdfplumber, gridline tables)
    2. Clean the text and rebuild one record per hospital
    3. Write a CSV next to this script (always, so you can eyeball it)
    4. Validate (row count, S.No gaps/duplicates, PIN codes, empty pages)
    5. Optionally load into MySQL (only with --load-db)

Usage
    # Quick test on the first 3 pages (recommended first run)
    python hospital_pdf_import.py --pages 1-3

    # Full PDF -> CSV only (database is NOT touched)
    python hospital_pdf_import.py

    # Full PDF -> CSV -> MySQL
    python hospital_pdf_import.py --load-db

Install
    pip install pdfplumber pandas sqlalchemy pymysql python-dotenv

.env (project root or beside this script)
    DATABASE_URL=mysql+pymysql://USER:PASSWORD@localhost:3306/DBNAME
    NOTE: special characters in the password must be URL-encoded
          (e.g. "@" -> "%40", "#" -> "%23").
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import uuid
from pathlib import Path
from typing import Optional

import pandas as pd
import pdfplumber
from dotenv import load_dotenv
from sqlalchemy import create_engine, text


# --------------------------------------------------
# PATHS
# --------------------------------------------------

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parents[1] if len(SCRIPT_DIR.parents) > 1 else SCRIPT_DIR

DEFAULT_PDF = SCRIPT_DIR / "Hospitals_list.pdf"
DEFAULT_CSV = SCRIPT_DIR / "hospital_records.csv"
DEFAULT_TABLE = "hospital_staging"


# --------------------------------------------------
# COLUMNS
# --------------------------------------------------

# The PDF has 8 columns. Address and City are SEPARATE columns - keep both.
FIELDS = [
    "source_sno",
    "hospital_name",
    "address",
    "city",
    "pin_code",
    "state",
    "contact_no",
    "status",
]

# Exact (normalized) header names. Exact match on purpose: substring matching
# makes "address" swallow other columns.
HEADER_ALIASES = {
    "source_sno": {"sno", "srno", "slno", "serialno", "serialnumber"},
    "hospital_name": {"hospitalname", "nameofhospital", "hospital"},
    "address": {"address"},
    "city": {"city"},
    "pin_code": {"pincode", "pin", "zipcode"},
    "state": {"state"},
    "contact_no": {"contactno", "contactnumber", "contact", "phoneno", "phone"},
    "status": {"status"},
}

# If a table has exactly 8 columns but no header was ever found,
# assume the PDF's column order.
POSITIONAL_MAPPING = {field: idx for idx, field in enumerate(FIELDS)}


# --------------------------------------------------
# CLEANING HELPERS
# --------------------------------------------------

def clean_cell(value: object) -> str:
    """None / newlines / repeated spaces -> one tidy single-line string."""
    if value is None:
        return ""
    value = str(value).replace("\r", " ").replace("\n", " ")
    return re.sub(r"\s+", " ", value).strip()


def normalized(value: object) -> str:
    return re.sub(r"[^a-z0-9]", "", clean_cell(value).lower())


def detect_header(row: list[str]) -> Optional[dict[str, int]]:
    """Return {field: column_index} if this row is the header row."""
    cells = [normalized(c) for c in row]
    mapping: dict[str, int] = {}

    for field, aliases in HEADER_ALIASES.items():
        for idx, cell in enumerate(cells):
            if cell in aliases and idx not in mapping.values():
                mapping[field] = idx
                break

    return mapping if len(mapping) == len(FIELDS) else None


def looks_like_serial_number(value: str) -> bool:
    return bool(re.fullmatch(r"\d+(?:\.0)?", clean_cell(value)))


def parse_pages(spec: str, total: int) -> list[int]:
    """'all' | '1-5' | '1,3,7-9'  ->  sorted list of 1-based page numbers."""
    spec = spec.strip().lower()
    if spec == "all":
        return list(range(1, total + 1))

    pages: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            start, end = part.split("-", 1)
            pages.update(range(int(start), int(end) + 1))
        elif part:
            pages.add(int(part))

    return sorted(p for p in pages if 1 <= p <= total)


# --------------------------------------------------
# PDF EXTRACTION
# --------------------------------------------------

def extract_pdf(pdf_path: Path, pages_spec: str) -> tuple[pd.DataFrame, dict]:
    print("\n====================================")
    print("       HOSPITAL PDF EXTRACTION")
    print("====================================")
    print(f"PDF: {pdf_path}")

    records: list[dict] = []
    stats = {
        "pages_total": 0,
        "pages_read": 0,
        "pages_without_table": [],
        "continuation_merges": 0,
        "skipped_rows": 0,
    }

    current_header: Optional[dict[str, int]] = None
    last_record: Optional[dict] = None

    with pdfplumber.open(str(pdf_path)) as pdf:
        total = len(pdf.pages)
        page_numbers = parse_pages(pages_spec, total)

        stats["pages_total"] = total
        print(f"PDF pages: {total} | Pages to read: {len(page_numbers)}")

        for page_no in page_numbers:
            page = pdf.pages[page_no - 1]
            tables = page.extract_tables()
            stats["pages_read"] += 1

            if not tables:
                stats["pages_without_table"].append(page_no)

            for table in tables:
                for raw_row in table:
                    row = [clean_cell(c) for c in raw_row]

                    if not any(row):
                        continue

                    # Header row (repeated on every page in most Excel prints)
                    header = detect_header(row)
                    if header:
                        current_header = header
                        last_record = None
                        continue

                    # No header seen yet: fall back to the known 8-column order
                    mapping = current_header
                    if mapping is None:
                        if len(row) == len(FIELDS):
                            mapping = POSITIONAL_MAPPING
                        else:
                            stats["skipped_rows"] += 1
                            continue

                    record = {
                        field: (row[idx] if idx < len(row) else "")
                        for field, idx in mapping.items()
                    }

                    sno = record["source_sno"]

                    if looks_like_serial_number(sno):
                        # New hospital
                        record["source_sno"] = str(int(float(sno)))
                        record["source_page"] = page_no
                        records.append(record)
                        last_record = record

                    elif last_record is not None and any(
                        record[f] for f in FIELDS if f != "source_sno"
                    ):
                        # No S.No but has text: a wrapped continuation of the
                        # previous hospital. Append it, and count it so you
                        # can double-check these cases.
                        for field in FIELDS:
                            if field != "source_sno" and record[field]:
                                last_record[field] = (
                                    f"{last_record[field]} {record[field]}".strip()
                                )
                        stats["continuation_merges"] += 1

                    else:
                        stats["skipped_rows"] += 1

            if hasattr(page, "flush_cache"):
                page.flush_cache()  # keep memory flat on 190+ pages

            if stats["pages_read"] % 10 == 0:
                print(
                    f"  pages read: {stats['pages_read']}/{len(page_numbers)}"
                    f" | records so far: {len(records)}"
                )

    if not records:
        raise RuntimeError(
            "No hospital records extracted. The PDF may be scanned "
            "(image-only) or the table has no visible gridlines."
        )

    df = pd.DataFrame(records)[FIELDS + ["source_page"]]

    print(f"\nExtraction finished. Total records: {len(df)}")
    return df, stats


# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

def validate_records(df: pd.DataFrame, stats: dict, partial_run: bool) -> int:
    """Print a report. Returns the number of BLOCKING problems."""
    print("\n====================================")
    print("          DATA VALIDATION")
    print("====================================")

    problems = 0

    print(f"Total records            : {len(df)}")
    print(f"Pages read               : {stats['pages_read']} / {stats['pages_total']}")

    # Pages where no table was found = rows silently lost
    if stats["pages_without_table"]:
        problems += 1
        shown = stats["pages_without_table"][:20]
        print(f"[PROBLEM] Pages with NO table detected: {shown}"
              f"{' ...' if len(stats['pages_without_table']) > 20 else ''}")

    blank_names = int(df["hospital_name"].eq("").sum())
    print(f"Blank hospital names     : {blank_names}")
    if blank_names:
        problems += 1

    dup = int(df["source_sno"].duplicated().sum())
    print(f"Duplicate S.No           : {dup}")
    if dup:
        problems += 1

    numeric = pd.to_numeric(df["source_sno"], errors="coerce").dropna().astype(int)
    if not numeric.empty:
        lo, hi = int(numeric.min()), int(numeric.max())
        print(f"S.No range               : {lo} to {hi}")
        print(f"Unique S.No              : {numeric.nunique()}")

        if not partial_run:
            missing = sorted(set(range(lo, hi + 1)) - set(numeric))
            print(f"Missing S.No (gaps)      : {len(missing)}")
            if missing:
                problems += 1
                print(f"[PROBLEM] First missing  : {missing[:30]}")

    pins = df["pin_code"].fillna("").astype(str).str.strip()
    bad_pins = pins[(pins != "") & (~pins.str.fullmatch(r"\d{6}"))]
    print(f"Invalid non-empty PINs   : {len(bad_pins)}  (warning only)")
    if len(bad_pins):
        sample = df.loc[bad_pins.index[:5], ["source_sno", "pin_code"]].values.tolist()
        print(f"  sample [S.No, PIN]     : {sample}")

    print(f"Blank PIN / State        : {int(pins.eq('').sum())} / "
          f"{int(df['state'].eq('').sum())}  (warning only)")
    print(f"Wrapped rows merged      : {stats['continuation_merges']}")
    print(f"Skipped (noise) rows     : {stats['skipped_rows']}")

    print("\nStatus values found      :")
    for value, count in df["status"].value_counts(dropna=False).head(8).items():
        print(f"   {value or '(blank)':<20} {count}")

    print("====================================")
    if problems:
        print(f"RESULT: {problems} blocking problem(s) found. Review the CSV.")
    else:
        print("RESULT: looks clean.")
    print("====================================")

    return problems


# --------------------------------------------------
# CSV
# --------------------------------------------------

def save_csv(df: pd.DataFrame, csv_path: Path) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    print(f"\nCSV written: {csv_path}")


# --------------------------------------------------
# MYSQL
# --------------------------------------------------

def import_to_mysql(df: pd.DataFrame, table: str) -> None:
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table):
        raise RuntimeError(f"Invalid table name: {table!r}")

    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL not found in .env")
    if not database_url.startswith("mysql+pymysql://"):
        raise RuntimeError("DATABASE_URL must start with mysql+pymysql://")

    run_id = str(uuid.uuid4())
    import_df = df.copy()
    import_df.insert(0, "import_run_id", run_id)

    engine = create_engine(database_url, pool_pre_ping=True)

    create_sql = f"""
        CREATE TABLE IF NOT EXISTS `{table}` (
            id             BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
            import_run_id  VARCHAR(36)  NOT NULL,
            source_sno     VARCHAR(30),
            hospital_name  VARCHAR(500),
            address        TEXT,
            city           VARCHAR(150),
            pin_code       VARCHAR(20),
            state          VARCHAR(100),
            contact_no     VARCHAR(255),
            status         VARCHAR(100),
            source_page    INT,
            created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_{table}_sno (source_sno),
            INDEX idx_{table}_run (import_run_id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """

    try:
        with engine.begin() as conn:
            conn.execute(text(create_sql))

        # engine.begin(): all-or-nothing. A failure mid-way inserts nothing.
        with engine.begin() as conn:
            import_df.to_sql(
                name=table,
                con=conn,
                if_exists="append",
                index=False,
                chunksize=500,
                method="multi",
            )

        print("\n====================================")
        print("        MYSQL IMPORT SUCCESS")
        print("====================================")
        print(f"Database      : {engine.url.database}")
        print(f"Table         : {table}")
        print(f"Inserted rows : {len(import_df)}")
        print(f"Import run id : {run_id}")
        print("To undo this run:")
        print(f"  DELETE FROM `{table}` WHERE import_run_id = '{run_id}';")
        print("====================================")
    finally:
        engine.dispose()


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description="Hospital PDF -> CSV -> MySQL")
    parser.add_argument("--pdf", default=str(DEFAULT_PDF), help="Input PDF path")
    parser.add_argument("--csv", default=str(DEFAULT_CSV), help="Output CSV path")
    parser.add_argument("--pages", default="all",
                        help="Pages to read: 'all', '1-3', or '1,5,10-12'")
    parser.add_argument("--table", default=DEFAULT_TABLE, help="MySQL table name")
    parser.add_argument("--load-db", action="store_true",
                        help="Load the extracted records into MySQL")
    parser.add_argument("--force", action="store_true",
                        help="Load into MySQL even if validation found problems")
    args = parser.parse_args()

    pdf_path = Path(args.pdf).expanduser().resolve()
    if not pdf_path.is_file():
        print(f"PDF not found: {pdf_path}")
        return 1

    load_dotenv(PROJECT_ROOT / ".env")
    load_dotenv(SCRIPT_DIR / ".env")

    try:
        df, stats = extract_pdf(pdf_path, args.pages)
        save_csv(df, Path(args.csv).expanduser().resolve())

        partial = args.pages.strip().lower() != "all"
        problems = validate_records(df, stats, partial_run=partial)

        if not args.load_db:
            print("\nCSV-only mode. MySQL was NOT modified.")
            print("Check the CSV, then re-run with --load-db.")
            return 0

        if partial:
            print("\nRefusing to load: --pages is a partial run. "
                  "Run on the full PDF to load the database.")
            return 1

        if problems and not args.force:
            print("\nRefusing to load into MySQL because validation found "
                  "problems.\nFix them, or re-run with --force if you have "
                  "checked that they are expected.")
            return 1

        print("\nStarting MySQL import...")
        import_to_mysql(df, args.table)
        return 0

    except Exception as error:
        print(f"\nERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())