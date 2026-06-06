import sqlite3
import csv
import matplotlib.pyplot as plt
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error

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
print("Data loaded.")

# ---------------------------------------------------------------
# Build a dataset: predict daily building consumption from features
# ---------------------------------------------------------------
cursor.execute("""
    SELECT
        sitename,
        utility,
        file_month,
        CAST(grossarea AS REAL) as grossarea,
        CAST(floorsaboveground AS REAL) as floors,
        CAST(readingwindowsum AS REAL) as daily_sum,
        CAST(readingwindowmean AS REAL) as daily_mean,
        CAST(readingwindowstandarddeviation AS REAL) as daily_std,
        CAST(month AS INTEGER) as month_num,
        CAST(day AS INTEGER) as day_num
    FROM master
    WHERE readingwindowsum IS NOT NULL AND readingwindowsum != ''
      AND grossarea IS NOT NULL AND grossarea != '' AND CAST(grossarea AS REAL) > 0
      AND readingwindowmean IS NOT NULL AND readingwindowmean != ''
      AND CAST(readingwindowsum AS REAL) > 0
""")
raw = cursor.fetchall()

# Encode utility type as numeric
utility_map = {"ELECTRICITY": 0, "GAS": 1, "STEAM": 2, "COOLING": 3, "HEAT": 4}
month_map = {"January": 1, "February": 2, "March": 3, "April": 4}

X = []
y = []
labels = []

for row in raw:
    sitename, utility, file_month, grossarea, floors, daily_sum, daily_mean, daily_std, month_num, day_num = row
    if utility not in utility_map:
        continue
    if floors is None:
        floors = 1.0
    X.append([utility_map[utility], grossarea, floors, month_num, day_num])
    y.append(daily_sum)
    labels.append((sitename, utility, file_month))

X = np.array(X)
y = np.array(y)
print(f"Dataset: {len(X)} samples, {X.shape[1]} features")

# ---------------------------------------------------------------
# Train/test split and Random Forest model
# ---------------------------------------------------------------
X_train, X_test, y_train, y_test, labels_train, labels_test = train_test_split(
    X, y, labels, test_size=0.2, random_state=42
)

model = RandomForestRegressor(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
r2 = r2_score(y_test, y_pred)
mae = mean_absolute_error(y_test, y_pred)
print(f"R² Score: {r2:.4f}")
print(f"Mean Absolute Error: {mae:,.2f}")

# ---------------------------------------------------------------
# Feature importance
# ---------------------------------------------------------------
feature_names = ["Utility Type", "Gross Area (sqft)", "Floors", "Month", "Day"]
importances = model.feature_importances_

# ---------------------------------------------------------------
# Monthly consumption trend for top 10 buildings
# ---------------------------------------------------------------
cursor.execute("""
    SELECT sitename, file_month, SUM(CAST(readingwindowsum AS REAL)) as monthly_total
    FROM master
    WHERE readingwindowsum IS NOT NULL AND readingwindowsum != ''
      AND CAST(readingwindowsum AS REAL) > 0
      AND sitename NOT IN ('McCracken Power Plant', 'Biological Science Building',
                           'OSU Electric Substation', 'West Campus Substation')
    GROUP BY sitename, file_month
    ORDER BY sitename, file_month
""")
monthly = cursor.fetchall()

# Get top 10 by total
cursor.execute("""
    SELECT sitename, SUM(CAST(readingwindowsum AS REAL)) as total
    FROM master
    WHERE readingwindowsum IS NOT NULL AND readingwindowsum != ''
      AND CAST(readingwindowsum AS REAL) > 0
      AND sitename NOT IN ('McCracken Power Plant', 'Biological Science Building',
                           'OSU Electric Substation', 'West Campus Substation')
    GROUP BY sitename
    ORDER BY total DESC
    LIMIT 10
""")
top10 = [r[0] for r in cursor.fetchall()]

# Organize monthly data for top 10
month_order = ["January", "February", "March", "April"]
building_monthly = {b: {m: 0 for m in month_order} for b in top10}
for sitename, file_month, total in monthly:
    if sitename in building_monthly:
        building_monthly[sitename][file_month] = total

conn.close()

# ---------------------------------------------------------------
# Create figure with 3 subplots
# ---------------------------------------------------------------
fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle("Energy Consumption Analysis & Prediction", fontsize=16, fontweight="bold")

# Plot 1: Actual vs Predicted (sampled for readability)
ax1 = axes[0, 0]
sample_size = min(500, len(y_test))
idx = np.random.choice(len(y_test), sample_size, replace=False)
ax1.scatter(y_test[idx], y_pred[idx], alpha=0.3, s=10, c="steelblue")
max_val = max(y_test[idx].max(), y_pred[idx].max())
ax1.plot([0, max_val], [0, max_val], "r--", linewidth=1, label="Perfect prediction")
ax1.set_xlabel("Actual Daily Sum")
ax1.set_ylabel("Predicted Daily Sum")
ax1.set_title(f"Actual vs Predicted (R²={r2:.3f})")
ax1.legend()

# Plot 2: Feature Importance
ax2 = axes[0, 1]
sorted_idx = np.argsort(importances)
ax2.barh([feature_names[i] for i in sorted_idx], importances[sorted_idx], color="darkorange")
ax2.set_xlabel("Importance")
ax2.set_title("Feature Importance (Random Forest)")

# Plot 3: Monthly trend for top 10 buildings
ax3 = axes[1, 0]
x_pos = np.arange(len(month_order))
width = 0.08
for i, bldg in enumerate(top10):
    vals = [building_monthly[bldg][m] for m in month_order]
    ax3.bar(x_pos + i * width, vals, width, label=bldg[:20])
ax3.set_xticks(x_pos + width * 4.5)
ax3.set_xticklabels(month_order)
ax3.set_ylabel("Total Window Sum")
ax3.set_title("Monthly Consumption — Top 10 Buildings")
ax3.legend(fontsize=6, loc="upper right")

# Plot 4: Consumption by utility type
cursor2 = sqlite3.connect(":memory:")  # quick re-query
# Use pre-computed data instead
utility_totals = {}
for i, row in enumerate(raw):
    util = row[1]
    daily_sum = row[5]
    utility_totals[util] = utility_totals.get(util, 0) + daily_sum

ax4 = axes[1, 1]
utils = list(utility_totals.keys())
vals = [utility_totals[u] for u in utils]
colors = ["#2196F3", "#FF9800", "#F44336", "#4CAF50", "#9C27B0"]
ax4.bar(utils, vals, color=colors[:len(utils)])
ax4.set_ylabel("Total Consumption")
ax4.set_title("Total Consumption by Utility Type")
ax4.tick_params(axis="x", rotation=15)

plt.tight_layout()
plt.savefig("energy_analysis.png", dpi=150)
plt.show()
print("Saved figure to energy_analysis.png")
