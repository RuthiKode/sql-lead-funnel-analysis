"""Load the X Education Leads.csv into SQLite as a raw table. All cleaning happens in SQL (sql/01_clean.sql)."""
import csv, sqlite3, sys, pathlib

csv_path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "Leads.csv")
db_path = pathlib.Path("leads.db")
if db_path.exists():
    db_path.unlink()

with open(csv_path, encoding="utf-8-sig", newline="") as f:
    reader = csv.reader(f)
    header = next(reader)
    rows = list(reader)

con = sqlite3.connect(db_path)
cols = ", ".join(f'"{h}" TEXT' for h in header)
con.execute(f"CREATE TABLE leads_raw ({cols})")
con.executemany(f"INSERT INTO leads_raw VALUES ({','.join('?' * len(header))})", rows)
con.commit()
print(f"Loaded {len(rows)} rows, {len(header)} columns into {db_path}")
