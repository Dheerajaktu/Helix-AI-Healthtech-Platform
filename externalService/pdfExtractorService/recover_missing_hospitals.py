
import csv
import re
import pdfplumber
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

PDF_FILE = BASE_DIR / "Hospitals_list.pdf"
CSV_FILE = BASE_DIR / "hospital_coordinate_test.csv"

HEADERS = [
    "source_sno",
    "hospital_name",
    "address",
    "city",
    "pin_code",
    "state",
    "contact_no",
    "status",
    "source_page",
]


def clean(value):
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


def load_existing_ids():
    existing = set()

    with open(CSV_FILE, "r", encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            sno = clean(row.get("source_sno"))

            if sno.isdigit():
                existing.add(sno)

    return existing


def main():
    if not PDF_FILE.exists() or not CSV_FILE.exists():
        raise FileNotFoundError("PDF or existing CSV not found.")

    existing_ids = load_existing_ids()
    recovered_ids = set()
    recovered_records = []
    rejected = 0

    print("Existing CSV records:", len(existing_ids))

    with pdfplumber.open(PDF_FILE) as pdf:

        for page_number, page in enumerate(pdf.pages, start=1):

            for table in page.extract_tables():

                for row in table:

                    if not row or len(row) < 8:
                        rejected += 1
                        continue

                    sno = clean(row[0])

                    if not re.fullmatch(r"\d+", sno):
                        continue

                    if sno in existing_ids or sno in recovered_ids:
                        continue

                    values = [clean(value) for value in row[:8]]

                    # Basic validation
                    if not values[1] or not values[2]:
                        rejected += 1
                        continue

                    record = dict(zip(HEADERS[:8], values))
                    record["source_page"] = page_number

                    recovered_records.append(record)
                    recovered_ids.add(sno)

            if page_number % 20 == 0:
                print(f"Scanned {page_number}/{len(pdf.pages)} pages")

    print("\nRecovery candidates:", len(recovered_records))
    print("Rejected rows:", rejected)

    if not recovered_records:
        print("No new records found. CSV unchanged.")
        return

    # Append only missing records
    with open(CSV_FILE, "a", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=HEADERS)
        writer.writerows(recovered_records)

    print("\n========== RECOVERY COMPLETE ==========")
    print("Previously existing:", len(existing_ids))
    print("Newly recovered:", len(recovered_records))
    print("Total now:", len(existing_ids) + len(recovered_records))

    print("\nFirst 10 recovered records:")
    for record in recovered_records[:10]:
        print(record)

    print("\nMySQL was NOT modified.")


if __name__ == "__main__":
    main()
