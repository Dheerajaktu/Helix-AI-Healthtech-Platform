### Dependencies 
```
pip install "camelot-py[base]" pandas sqlalchemy python-dotenv pypdf psycopg2-binary pymysql
PDF se CSV: python hospital_pdf_import.py --pdf "Hospital List.pdf"
CSV verify & import in MySQL/PostgreSQL: DATABASE_URL=postgresql+psycopg2://pgroot:YOUR_PASSWORD@localhost:5432/pg_helix_dev_db
python hospital_pdf_import.py --pdf "Hospital List.pdf" --load-db
```