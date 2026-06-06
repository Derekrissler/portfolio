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

placeholders = ", ".join(["?"] * len(headers))
with open(input_file, "r") as f:
    reader = csv.reader(f)
    next(reader)
    for row in reader:
        cursor.execute(f"INSERT INTO master VALUES ({placeholders})", row)

conn.commit()
print("Data loaded.\n")

# ============================================================
# 1. EUI by Building (Total Consumption / Gross Area)
# ============================================================
cursor.execute("""
    SELECT sitename,
           SUM(CAST(readingvalue AS REAL)) as total_consumption,
           CAST(grossarea AS REAL) as sqft,
           SUM(CAST(readingvalue AS REAL)) / CAST(grossarea AS REAL) as eui
    FROM master
    WHERE readingvalue IS NOT NULL AND readingvalue != ''
      AND grossarea IS NOT NULL AND grossarea != '' AND CAST(grossarea AS REAL) > 0
    GROUP BY sitename
    ORDER BY eui DESC
""")
eui_results = cursor.fetchall()

print("=" * 80)
print("1. ENERGY USE INTENSITY (EUI) — Top 20 Highest (consumption / sq ft)")
print("   Buildings using the MOST energy relative to their size")
print("=" * 80)
print(f"{'Building':<45} {'Total kWh':>15} {'Sq Ft':>10} {'EUI':>12}")
print("-" * 80)
for row in eui_results[:20]:
    print(f"{row[0]:<45} {row[1]:>15,.0f} {row[2]:>10,.0f} {row[3]:>12,.2f}")

# ============================================================
# 2. EUI by Building per Utility Type
# ============================================================
cursor.execute("""
    SELECT sitename, utility,
           SUM(CAST(readingvalue AS REAL)) as total_consumption,
           CAST(grossarea AS REAL) as sqft,
           SUM(CAST(readingvalue AS REAL)) / CAST(grossarea AS REAL) as eui
    FROM master
    WHERE readingvalue IS NOT NULL AND readingvalue != ''
      AND grossarea IS NOT NULL AND grossarea != '' AND CAST(grossarea AS REAL) > 0
    GROUP BY sitename, utility
    ORDER BY eui DESC
""")
eui_utility_results = cursor.fetchall()

utility_types = {}
for row in eui_utility_results:
    u = row[1]
    if u not in utility_types:
        utility_types[u] = []
    utility_types[u].append(row)

print(f"\n\n{'=' * 80}")
print("2. EUI BY UTILITY TYPE — Top 10 per utility")
print("   Which utility is driving high usage at each building")
print("=" * 80)
for utility, rows in sorted(utility_types.items()):
    print(f"\n  --- {utility} ---")
    print(f"  {'Building':<43} {'Total':>15} {'Sq Ft':>10} {'EUI':>12}")
    print(f"  {'-' * 76}")
    for row in rows[:10]:
        print(f"  {row[0]:<43} {row[2]:>15,.0f} {row[3]:>10,.0f} {row[4]:>12,.2f}")

# ============================================================
# 3. Peak-to-Average Ratio
# ============================================================
cursor.execute("""
    SELECT sitename,
           AVG(CAST(readingwindowmean AS REAL)) as avg_mean,
           MAX(CAST(readingwindowmax AS REAL)) as peak,
           MAX(CAST(readingwindowmax AS REAL)) / AVG(CAST(readingwindowmean AS REAL)) as peak_avg_ratio
    FROM master
    WHERE readingwindowmean IS NOT NULL AND readingwindowmean != ''
      AND readingwindowmax IS NOT NULL AND readingwindowmax != ''
      AND CAST(readingwindowmean AS REAL) > 0
    GROUP BY sitename
    ORDER BY peak_avg_ratio DESC
""")
peak_avg_results = cursor.fetchall()

print(f"\n\n{'=' * 80}")
print("3. PEAK-TO-AVERAGE RATIO — Top 20 Highest")
print("   High ratio = large spikes above normal usage (potential inefficiency)")
print("=" * 80)
print(f"{'Building':<45} {'Avg Mean':>15} {'Peak':>15} {'Ratio':>10}")
print("-" * 80)
for row in peak_avg_results[:20]:
    print(f"{row[0]:<45} {row[1]:>15,.2f} {row[2]:>15,.2f} {row[3]:>10,.2f}")

# ============================================================
# 4. Month-over-Month Comparison
# ============================================================
cursor.execute("""
    SELECT sitename, file_month,
           SUM(CAST(readingvalue AS REAL)) as monthly_total
    FROM master
    WHERE readingvalue IS NOT NULL AND readingvalue != ''
    GROUP BY sitename, file_month
    ORDER BY sitename, file_month
""")
monthly_results = cursor.fetchall()

# Build per-building monthly data
building_months = {}
for row in monthly_results:
    bldg = row[0]
    if bldg not in building_months:
        building_months[bldg] = {}
    building_months[bldg][row[1]] = row[2]

# Find buildings with biggest swing (max month / min month)
swings = []
for bldg, months in building_months.items():
    vals = [v for v in months.values() if v > 0]
    if len(vals) >= 2:
        ratio = max(vals) / min(vals)
        swings.append((bldg, months, ratio))
swings.sort(key=lambda x: x[2], reverse=True)

print(f"\n\n{'=' * 80}")
print("4. MONTH-OVER-MONTH SWING — Top 20 Biggest Variation")
print("   Large swings may indicate seasonal waste or systems left running")
print("=" * 80)
print(f"{'Building':<35} {'January':>12} {'February':>12} {'March':>12} {'April':>12} {'Swing':>8}")
print("-" * 80)
for bldg, months, ratio in swings[:20]:
    jan = months.get("January", 0)
    feb = months.get("February", 0)
    mar = months.get("March", 0)
    apr = months.get("April", 0)
    print(f"{bldg:<35} {jan:>12,.0f} {feb:>12,.0f} {mar:>12,.0f} {apr:>12,.0f} {ratio:>7,.1f}x")

# ============================================================
# 5. Reading Variability (Avg Standard Deviation)
# ============================================================
cursor.execute("""
    SELECT sitename,
           AVG(CAST(readingwindowstandarddeviation AS REAL)) as avg_std,
           AVG(CAST(readingwindowmean AS REAL)) as avg_mean,
           AVG(CAST(readingwindowstandarddeviation AS REAL)) / AVG(CAST(readingwindowmean AS REAL)) as cv
    FROM master
    WHERE readingwindowstandarddeviation IS NOT NULL AND readingwindowstandarddeviation != ''
      AND readingwindowmean IS NOT NULL AND readingwindowmean != ''
      AND CAST(readingwindowmean AS REAL) > 0
    GROUP BY sitename
    ORDER BY cv DESC
""")
variability_results = cursor.fetchall()

print(f"\n\n{'=' * 80}")
print("5. COEFFICIENT OF VARIATION — Top 20 Most Erratic")
print("   High CV = readings swing wildly relative to mean (equipment cycling?)")
print("=" * 80)
print(f"{'Building':<45} {'Avg StdDev':>15} {'Avg Mean':>15} {'CV':>10}")
print("-" * 80)
for row in variability_results[:20]:
    print(f"{row[0]:<45} {row[1]:>15,.4f} {row[2]:>15,.4f} {row[3]:>10,.4f}")

# ============================================================
# Summary: Buildings appearing in multiple top-20 lists
# ============================================================
top_eui = {r[0] for r in eui_results[:20]}
top_peak = {r[0] for r in peak_avg_results[:20]}
top_swing = {b for b, _, _ in swings[:20]}
top_cv = {r[0] for r in variability_results[:20]}

all_flagged = {}
for bldg in top_eui | top_peak | top_swing | top_cv:
    flags = []
    if bldg in top_eui:
        flags.append("High EUI")
    if bldg in top_peak:
        flags.append("High Peak/Avg")
    if bldg in top_swing:
        flags.append("High Monthly Swing")
    if bldg in top_cv:
        flags.append("Erratic Readings")
    all_flagged[bldg] = flags

multi_flag = {b: f for b, f in all_flagged.items() if len(f) >= 2}
multi_flag = dict(sorted(multi_flag.items(), key=lambda x: len(x[1]), reverse=True))

print(f"\n\n{'=' * 80}")
print("PRIORITY BUILDINGS — Flagged in 2+ categories")
print("   These buildings are the best candidates for energy reduction")
print("=" * 80)
for bldg, flags in multi_flag.items():
    print(f"  {bldg:<45} [{', '.join(flags)}]")

print(f"\n{len(multi_flag)} buildings flagged in multiple categories out of {len(all_flagged)} total flagged.")

conn.close()
