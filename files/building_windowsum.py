import sqlite3
import csv
import json

input_file = "master.csv"

conn = sqlite3.connect(":memory:")
cursor = conn.cursor()

with open(input_file, "r") as f:
    reader = csv.reader(f)
    headers = next(reader)

columns_def = ", ".join([f'"{h}" TEXT' for h in headers])
cursor.execute(f"CREATE TABLE master ({columns_def})")

placeholders = ", ".join(["?"] * len(headers))
with open(input_file, "r") as f:
    reader = csv.reader(f)
    next(reader)
    for row in reader:
        cursor.execute(f"INSERT INTO master VALUES ({placeholders})", row)

conn.commit()

# 5 maps: one per utility type, building -> total readingwindowsum
utilities = ["ELECTRICITY", "GAS", "STEAM", "COOLING", "HEAT"]
utility_maps = {}

for util in utilities:
    cursor.execute("""
        SELECT sitename, SUM(CAST(readingwindowsum AS REAL)) as total
        FROM master
        WHERE utility = ? AND readingwindowsum IS NOT NULL AND readingwindowsum != ''
        GROUP BY sitename
        ORDER BY total DESC
    """, (util,))
    utility_maps[util] = {row[0]: row[1] for row in cursor.fetchall()}

conn.close()

# Print each map
for util in utilities:
    m = utility_maps[util]
    print(f"\n{'=' * 70}")
    print(f"{util} — {len(m)} buildings")
    print(f"{'=' * 70}")
    print(f"{'Building':<45} {'Total Window Sum':>20}")
    print("-" * 65)
    for name, total in m.items():
        print(f"{name:<45} {total:>20,.2f}")

# Export all 5 maps to a single JSON
with open("utility_maps.json", "w") as f:
    json.dump(utility_maps, f, indent=2)
print(f"\nExported all 5 utility maps to utility_maps.json")
