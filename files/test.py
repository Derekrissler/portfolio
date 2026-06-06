import sqlite3
import csv

# Input CSV files
csv_file_1 = "/Users/derekrissler/Downloads/dataio/advanced_core/months/meter-readings-april-2025.csv"
csv_file_2 = "/Users/derekrissler/Downloads/dataio/advanced_core/months/meter-readings-feb-2025.csv"
csv_file_3 = "/Users/derekrissler/Downloads/dataio/advanced_core/months/meter-readings-jan-2025.csv"
csv_file_4 = "/Users/derekrissler/Downloads/dataio/advanced_core/months/meter-readings-march-2025.csv"

# Map each file to its month label
files_with_months = [
    (csv_file_1, "April"),
    (csv_file_2, "February"),
    (csv_file_3, "January"),
    (csv_file_4, "March"),
]


# Create an in-memory SQLite database
conn = sqlite3.connect(":memory:")
cursor = conn.cursor()

# Read the header from the first file to build the table schema
with open(csv_file_1, "r") as f:
    reader = csv.reader(f)
    headers = next(reader)

# Create table with all original columns plus a "file_month" column
columns_def = ", ".join([f'"{h}" TEXT' for h in headers])
cursor.execute(f'CREATE TABLE readings ({columns_def}, "file_month" TEXT)')

# Load each CSV into the table, tagging rows with the corresponding month
placeholders = ", ".join(["?"] * (len(headers) + 1))
for filepath, month in files_with_months:
    with open(filepath, "r") as f:
        reader = csv.reader(f)
        next(reader)  # skip header
        for row in reader:
            row.append(month)
            cursor.execute(f"INSERT INTO readings VALUES ({placeholders})", row)

conn.commit()

# Load building metadata CSV
metadata_file = "/Users/derekrissler/Downloads/dataio/advanced_core/building_metadata.csv"
with open(metadata_file, "r") as f:
    reader = csv.reader(f)
    meta_headers = next(reader)

meta_columns_def = ", ".join([f'"{h}" TEXT' for h in meta_headers])
cursor.execute(f"CREATE TABLE metadata ({meta_columns_def})")

meta_placeholders = ", ".join(["?"] * len(meta_headers))
with open(metadata_file, "r") as f:
    reader = csv.reader(f)
    next(reader)  # skip header
    for row in reader:
        cursor.execute(f"INSERT INTO metadata VALUES ({meta_placeholders})", row)

conn.commit()

# Join readings with metadata on simscode = buildingnumber
# Build column list: all readings columns + all metadata columns (except buildingnumber to avoid duplicate)
meta_cols_no_key = [h for h in meta_headers if h != "buildingnumber"]
select_readings = ", ".join([f'r."{h}"' for h in headers + ["file_month"]])
select_meta = ", ".join([f'm."{h}"' for h in meta_cols_no_key])

join_query = f"""
    CREATE TABLE combined AS
    SELECT {select_readings}, {select_meta}
    FROM readings r
    LEFT JOIN metadata m ON r.simscode = m.buildingnumber
"""
cursor.execute(join_query)
conn.commit()

# Get total row count
cursor.execute("SELECT COUNT(*) FROM combined")
total = cursor.fetchone()[0]
print(f"Combined dataset has {total} rows")

# Get combined column names
combined_headers = headers + ["file_month"] + meta_cols_no_key

# Write the full combined table to master.csv
cursor.execute("SELECT * FROM combined")
rows = cursor.fetchall()

output_file = "master.csv"
with open(output_file, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(combined_headers)
    writer.writerows(rows)

conn.close()
print(f"Wrote {total} rows to {output_file}")