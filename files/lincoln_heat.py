import sqlite3
import csv

input_file = "master.csv"

conn = sqlite3.connect(":memory:")
cursor = conn.cursor()

with open(input_file, "r") as f:
    reader = csv.reader(f)
    headers = next(reader)

columns_def = ", ".join([f'"{h}" TEXT' for h in headers])
cursor.execute(f"CREATE TABLE master (rownum INTEGER, {columns_def})")

placeholders = ", ".join(["?"] * (len(headers) + 1))
with open(input_file, "r") as f:
    reader = csv.reader(f)
    next(reader)
    for i, row in enumerate(reader, start=2):
        cursor.execute(f"INSERT INTO master VALUES ({placeholders})", [i] + row)

conn.commit()

cursor.execute("""
    SELECT rownum, *
    FROM master
    WHERE sitename = 'Lincoln Tower' AND utility = 'HEAT'
    ORDER BY rownum
""")
rows = cursor.fetchall()

# Column names with rownum prepended
display_headers = ["row"] + headers
print(f"Found {len(rows)} rows for Lincoln Tower / HEAT\n")
print(f"{'row':>6}  {'readingtime':<22} {'readingvalue':>15} {'readingwindowsum':>18} {'file_month':<10}")
print("-" * 75)

# Get column indices
ri = headers.index("readingtime")
rv = headers.index("readingvalue")
rs = headers.index("readingwindowsum")
fm = headers.index("file_month")

for row in rows:
    rownum = row[0]
    vals = row[1:]  # skip the duplicate rownum from SELECT *
    print(f"{rownum:>6}  {vals[ri]:<22} {vals[rv]:>15} {vals[rs]:>18} {vals[fm]:<10}")

conn.close()
