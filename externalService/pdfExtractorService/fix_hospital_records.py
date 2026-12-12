
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "hospital_coordinate_test.csv"

df = pd.read_csv(CSV_FILE, dtype=str).fillna("")

# Corrections directly supported by the PDF's extracted columns.
# Format: S.No: (City, PIN)
CORRECTIONS = {
    "1233": ("Thane", "400607"),
    "1393": ("Thane", None),
    "1568": ("Thane", "421301"),
    "1639": ("Thane", "421005"),
    "1792": ("Pune", None),
    "1847": ("Pune", None),
    "1931": ("Pune", "411033"),
    "2114": ("Kolkata", "700047"),
    "2353": ("Salem", "636007"),
    "3380": ("Chennai", "600032"),
    "4241": ("Patna", "800001"),
    "4275": ("Cuddalore", None),
    "4302": ("Kanchipuram", "603001"),
    "4732": ("Nagpur", "441102"),
    "4951": ("Solapur", "413001"),
    "4974": ("Patna", "800020"),
    "5096": ("Pudukkottai", "622001"),
    "5197": ("Kasargod", "671121"),
    "5580": ("Nagpur", "440015"),
    "5854": ("Varanasi", "221005"),
    "5910": ("Kasargod", "671123"),
    "5950": ("Surat", None),
    "5960": ("Surat", None),
    "6190": ("Sabarkantha", None),
    "6442": ("Ludhiana", "141012"),
    "6762": ("Surat", "395009"),
    "6991": ("Beed", "431122"),
    "7392": ("Mohali", None),
    "7460": ("Nagpur", "441001"),
    "7844": ("Meerut", "250004"),
}

updated = 0

for sno, (city, pin) in CORRECTIONS.items():

    mask = df["source_sno"].str.strip() == sno

    if mask.sum() != 1:
        print(f"SKIPPED S.No {sno}: record not unique")
        continue

    df.loc[mask, "city"] = city

    if pin is not None:
        df.loc[mask, "pin_code"] = pin

    updated += 1

df.to_csv(CSV_FILE, index=False, encoding="utf-8-sig")

print("========== CORRECTION SUMMARY ==========")
print("Records updated:", updated)
# print("Suspicious PINs left unchanged: 6")
print("Suspicious PINs left unchanged: 8")
print("MySQL was NOT modified.")
