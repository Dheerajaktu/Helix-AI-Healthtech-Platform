
import csv
import pdfplumber
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

PDF_FILE = BASE_DIR / "Hospitals_list.pdf"
CSV_FILE = BASE_DIR / "hospital_coordinate_test.csv"

# Fixed PDF column boundaries
COLUMN_BOUNDS = [
    (50.88, 65.04),
    (65.04, 183.72),
    (183.72, 320.52),
    (320.52, 378.96),
    (378.96, 401.88),
    (401.88, 453.36),
    (453.36, 534.72),
    (534.72, 559.44),
]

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


def extract_row(page, row, page_number):
    cells = row.cells

    if not cells or not cells[0]:
        return None

    y0 = cells[0][1]
    y1 = cells[0][3]

    words = page.extract_words()

    row_words = [
        word for word in words
        if y0 <= (word["top"] + word["bottom"]) / 2 < y1
    ]

    values = []

    for x0, x1 in COLUMN_BOUNDS:
        selected = [
            word for word in row_words
            if x0 <= (word["x0"] + word["x1"]) / 2 < x1
        ]

        selected.sort(key=lambda word: (word["top"], word["x0"]))

        value = " ".join(word["text"] for word in selected)
        values.append(value.strip())

    if not values[0].isdigit():
        return None

    record = dict(zip(HEADERS[:8], values))
    record["source_page"] = page_number

    return record


def main():
    if not PDF_FILE.exists():
        raise FileNotFoundError(f"PDF not found: {PDF_FILE}")

    records = []

    with pdfplumber.open(PDF_FILE) as pdf:

        total_pages = len(pdf.pages)

        print(f"Testing pages: 1 to {total_pages}")

        for page_index in range(total_pages):
            page = pdf.pages[page_index]

            tables = page.find_tables()

            if not tables:
                print(f"WARNING: No table on page {page_index + 1}")
                continue

            table = tables[0]

            print(f"Processing page {page_index + 1}")

            for row in table.rows:
                record = extract_row(
                    page,
                    row,
                    page_index + 1
                )

                if record:
                    records.append(record)

    with open(CSV_FILE, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=HEADERS)
        writer.writeheader()
        writer.writerows(records)

    print("\n========== EXTRACTION SUMMARY ==========")
    print(f"Total records: {len(records)}")
    print(f"CSV created: {CSV_FILE}")

    print("\nFirst 10 records:")

    for record in records[:10]:
        print(record)

    print("\nMySQL was NOT modified.")


if __name__ == "__main__":
    main()
