
#!/usr/bin/env python3
"""
Hospital PDF -> CSV -> MySQL staging table

Usage:
    python externalService/pdfExtractorService/hospital_pdf_import.py
    python externalService/pdfExtractorService/hospital_pdf_import.py --flavor stream
    python externalService/pdfExtractorService/hospital_pdf_import.py --load-db

CSV is saved beside this script.
MySQL import appends records; it does not delete existing data.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import uuid
from pathlib import Path
from typing import Optional

import camelot
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text


# --------------------------------------------------
# PATH CONFIGURATION
# --------------------------------------------------

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parents[1]

DEFAULT_PDF = SCRIPT_DIR / "Hospitals_list.pdf"
DEFAULT_CSV = SCRIPT_DIR / "hospital_records.csv"


# --------------------------------------------------
# EXPECTED PDF COLUMNS
# --------------------------------------------------

EXPECTED_FIELDS = [
    "source_sno",
    "hospital_name",
    "address_city",
    "pin_code",
    "state",
    "contact_no",
    "status",
]

HEADER_ALIASES = {
    "source_sno": ("sno", "serialno", "srno", "serialnumber"),
    "hospital_name": ("hospitalname", "hospital"),
    "address_city": ("addresscity", "address", "city"),
    "pin_code": ("pincode", "pin"),
    "state": ("state",),
    "contact_no": ("contactno", "contact", "phone", "mobile"),
    "status": ("status",),
}


# --------------------------------------------------
# DATA CLEANING
# --------------------------------------------------

def clean_cell(value: object) -> str:
    if value is None:
        return ""

    value = str(value).replace("\r", " ").replace("\n", " ")
    value = re.sub(r"\s+", " ", value)

    return value.strip()


def normalized(value: object) -> str:
    return re.sub(r"[^a-z0-9]", "", clean_cell(value).lower())


def is_header_row(row: list[str]) -> Optional[dict[str, int]]:

    cells = [normalized(cell) for cell in row]
    mapping = {}

    for field, aliases in HEADER_ALIASES.items():

        for idx, cell in enumerate(cells):

            if any(alias == cell or alias in cell for alias in aliases):
                mapping[field] = idx
                break

    if len(mapping) == len(EXPECTED_FIELDS):
        return mapping

    return None


def looks_like_serial_number(value: str) -> bool:

    value = clean_cell(value)

    return bool(re.fullmatch(r"\d+(?:\.0)?", value))


# --------------------------------------------------
# PDF EXTRACTION
# --------------------------------------------------

def extract_pdf(pdf_path: Path, flavor: str) -> pd.DataFrame:

    print("\n====================================")
    print("       HOSPITAL PDF EXTRACTION")
    print("====================================")

    print(f"PDF: {pdf_path}")
    print(f"Extraction mode: {flavor}")

    tables = camelot.read_pdf(
        str(pdf_path),
        pages="all",
        flavor=flavor
    )

    print(f"Tables detected: {len(tables)}")

    if len(tables) == 0:
        raise RuntimeError(
            "No tables detected. Try --flavor stream "
            "instead of lattice."
        )

    records = []
    current_header = None
    last_record = None

    for table_number, table in enumerate(tables, start=1):

        page_number = int(table.page)

        rows = table.df.astype(str).values.tolist()

        for row in rows:

            row = [clean_cell(value) for value in row]

            if not any(row):
                continue

            header = is_header_row(row)

            if header:
                current_header = header
                last_record = None
                continue

            if current_header is None:
                continue

            record = {}

            for field in EXPECTED_FIELDS:

                index = current_header[field]

                record[field] = (
                    row[index] if index < len(row) else ""
                )

            sno = record["source_sno"]

            # New hospital record
            if looks_like_serial_number(sno):

                record["source_sno"] = str(int(float(sno)))

                if not record["hospital_name"]:
                    continue

                record["source_page"] = page_number

                records.append(record)
                last_record = record

            # Continuation row: append text to previous record
            elif last_record is not None and any(record.values()):

                for field in EXPECTED_FIELDS:

                    value = record[field]

                    if value and field != "source_sno":

                        existing = last_record[field]

                        if value not in existing:
                            last_record[field] = (
                                f"{existing} {value}".strip()
                            )

        if table_number % 10 == 0:
            print(
                f"Processed tables: {table_number}/{len(tables)} "
                f"| Records: {len(records)}"
            )

    if not records:
        raise RuntimeError(
            "No hospital records extracted. "
            "Check the PDF table layout or try --flavor stream."
        )

    df = pd.DataFrame(records)

    df = df[EXPECTED_FIELDS + ["source_page"]]

    print("\nPDF extraction completed.")
    print(f"Total extracted rows: {len(df)}")

    return df


# --------------------------------------------------
# DATA VALIDATION
# --------------------------------------------------

def validate_records(df: pd.DataFrame):

    print("\n====================================")
    print("          DATA VALIDATION")
    print("====================================")

    print(f"Total records: {len(df)}")

    print(
        "Blank hospital names:",
        df["hospital_name"].eq("").sum()
    )

    print(
        "Blank serial numbers:",
        df["source_sno"].eq("").sum()
    )

    duplicate_count = df["source_sno"].duplicated().sum()

    print("Duplicate serial numbers:", duplicate_count)

    pins = df["pin_code"].fillna("").astype(str).str.strip()

    invalid_pins = pins[
        (pins != "") & (~pins.str.fullmatch(r"\d{6}"))
    ]

    print("Invalid non-empty PIN codes:", len(invalid_pins))

    numeric_sno = pd.to_numeric(
        df["source_sno"],
        errors="coerce"
    ).dropna()

    if not numeric_sno.empty:

        print(
            f"S.No range: {int(numeric_sno.min())} "
            f"to {int(numeric_sno.max())}"
        )

        print(f"Unique S.No: {numeric_sno.nunique()}")

    print("====================================")


# --------------------------------------------------
# CSV EXPORT
# --------------------------------------------------

def save_csv(df: pd.DataFrame, csv_path: Path):

    csv_path.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(
        csv_path,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"\nCSV successfully generated:")
    print(csv_path)


# --------------------------------------------------
# MYSQL IMPORT
# --------------------------------------------------

def import_to_mysql(df: pd.DataFrame):

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError(
            "DATABASE_URL not found in project root .env file."
        )

    if not database_url.startswith("mysql+pymysql://"):
        raise RuntimeError(
            "Please configure DATABASE_URL using "
            "mysql+pymysql://"
        )

    run_id = str(uuid.uuid4())

    import_df = df.copy()

    import_df.insert(
        0,
        "import_run_id",
        run_id
    )

    engine = create_engine(
        database_url,
        pool_pre_ping=True
    )

    create_table_sql = """
        CREATE TABLE IF NOT EXISTS hospital_staging (

            id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,

            import_run_id VARCHAR(36) NOT NULL,

            source_sno VARCHAR(30),

            hospital_name TEXT,

            address_city TEXT,

            pin_code VARCHAR(20),

            state VARCHAR(100),

            contact_no TEXT,

            status VARCHAR(100),

            source_page INT,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            INDEX idx_hospital_sno (source_sno),

            INDEX idx_import_run (import_run_id)

        ) ENGINE=InnoDB
          DEFAULT CHARSET=utf8mb4
          COLLATE=utf8mb4_unicode_ci
    """

    try:

        with engine.begin() as connection:

            connection.execute(
                text(create_table_sql)
            )

        print("\nMySQL table ready: hospital_staging")

        # Insert in batches of 500
        import_df.to_sql(
            name="hospital_staging",
            con=engine,
            if_exists="append",
            index=False,
            chunksize=500,
            method="multi"
        )

        print("\n====================================")
        print("        MYSQL IMPORT SUCCESS")
        print("====================================")

        print("Database: mysql_helix_dev_db")
        print("Table: hospital_staging")
        print(f"Inserted rows: {len(import_df)}")
        print(f"Import Run ID: {run_id}")

        print("====================================")

    finally:

        engine.dispose()


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description="Hospital PDF extraction and MySQL importer"
    )

    parser.add_argument(
        "--pdf",
        default=str(DEFAULT_PDF),
        help="Input PDF path"
    )

    parser.add_argument(
        "--flavor",
        choices=["lattice", "stream"],
        default="lattice",
        help="PDF table extraction mode"
    )

    parser.add_argument(
        "--load-db",
        action="store_true",
        help="Import extracted records into MySQL"
    )

    args = parser.parse_args()

    pdf_path = Path(args.pdf).expanduser().resolve()

    if not pdf_path.is_file():

        print(f"PDF not found: {pdf_path}")
        return 1

    # Load .env from Helix project root
    load_dotenv(PROJECT_ROOT / ".env")

    try:

        df = extract_pdf(
            pdf_path,
            args.flavor
        )

        # Always generate CSV first
        save_csv(
            df,
            DEFAULT_CSV
        )

        validate_records(df)

        if args.load_db:

            print("\nStarting MySQL import...")

            import_to_mysql(df)

        else:

            print("\nCSV-only mode.")
            print("MySQL database was NOT modified.")
            print("Verify CSV before using --load-db.")

        return 0

    except Exception as error:

        print(f"\nERROR: {error}", file=sys.stderr)

        return 1


if __name__ == "__main__":
    sys.exit(main())
