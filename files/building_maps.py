import sqlite3
import csv

# Input CSV file
input_file = "master.csv"

# Create an in-memory SQLite database
conn = sqlite3.connect(":memory:")
cursor = conn.cursor()

# Read headers and create table
with open(input_file, "r") as f:
    reader = csv.reader(f)
    headers = next(reader)

columns_def = ", ".join([f'"{h}" TEXT' for h in headers])
cursor.execute(f"CREATE TABLE master ({columns_def})")

# Load data
placeholders = ", ".join(["?"] * len(headers))
with open(input_file, "r") as f:
    reader = csv.reader(f)
    next(reader)
    for row in reader:
        cursor.execute(f"INSERT INTO master VALUES ({placeholders})", row)

conn.commit()
print("Data loaded.")

# --- Map 1: Building -> Total Energy Consumption (sum of readingvalue) ---
cursor.execute("""
    SELECT sitename, SUM(CAST(readingvalue AS REAL)) as total_consumption
    FROM master
    WHERE readingvalue IS NOT NULL AND readingvalue != ''
    GROUP BY sitename
    ORDER BY total_consumption DESC
""")
building_total_consumption = {row[0]: row[1] for row in cursor.fetchall()}

# --- Map 2: Building -> Average Reading Value ---
cursor.execute("""
    SELECT sitename, AVG(CAST(readingvalue AS REAL)) as avg_reading
    FROM master
    WHERE readingvalue IS NOT NULL AND readingvalue != ''
    GROUP BY sitename
    ORDER BY avg_reading DESC
""")
building_avg_reading = {row[0]: row[1] for row in cursor.fetchall()}

# --- Map 3: Building -> Number of Meters ---
cursor.execute("""
    SELECT sitename, COUNT(DISTINCT meterid) as meter_count
    FROM master
    GROUP BY sitename
    ORDER BY meter_count DESC
""")
building_meter_count = {row[0]: row[1] for row in cursor.fetchall()}

# --- Map 4: Building -> Utility Types ---
cursor.execute("""
    SELECT sitename, GROUP_CONCAT(DISTINCT utility) as utilities
    FROM master
    GROUP BY sitename
    ORDER BY sitename
""")
building_utilities = {row[0]: row[1] for row in cursor.fetchall()}

# --- Map 5: Building -> Gross Area (sq ft) ---
cursor.execute("""
    SELECT sitename, grossarea
    FROM master
    WHERE grossarea IS NOT NULL AND grossarea != ''
    GROUP BY sitename
""")
building_gross_area = {row[0]: row[1] for row in cursor.fetchall()}

# --- Map 6: Building -> Location (latitude, longitude) ---
cursor.execute("""
    SELECT sitename, latitude, longitude
    FROM master
    WHERE latitude IS NOT NULL AND latitude != ''
    GROUP BY sitename
""")
building_location = {row[0]: (row[1], row[2]) for row in cursor.fetchall()}

# --- Map 7: Building -> Campus Name ---
cursor.execute("""
    SELECT sitename, campusname
    FROM master
    WHERE campusname IS NOT NULL AND campusname != ''
    GROUP BY sitename
""")
building_campus = {row[0]: row[1] for row in cursor.fetchall()}

# --- Map 8: Building -> Peak Reading (max readingwindowmax) ---
cursor.execute("""
    SELECT sitename, MAX(CAST(readingwindowmax AS REAL)) as peak
    FROM master
    WHERE readingwindowmax IS NOT NULL AND readingwindowmax != ''
    GROUP BY sitename
    ORDER BY peak DESC
""")
building_peak_reading = {row[0]: row[1] for row in cursor.fetchall()}

conn.close()

# Print summaries
maps = {
    "Total Consumption": building_total_consumption,
    "Avg Reading": building_avg_reading,
    "Meter Count": building_meter_count,
    "Utility Types": building_utilities,
    "Gross Area": building_gross_area,
    "Location (lat, lon)": building_location,
    "Campus": building_campus,
    "Peak Reading": building_peak_reading,
}

for name, m in maps.items():
    print(f"\n--- {name} ({len(m)} buildings) ---")
    for key, val in list(m.items())[:5]:
        print(f"  {key}: {val}")
    if len(m) > 5:
        print(f"  ... and {len(m) - 5} more")
