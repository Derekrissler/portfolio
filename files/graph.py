import matplotlib.pyplot as plt
import numpy as np

# Create figure
fig, ax = plt.subplots(1, 1, figsize=(12, 10))

# Define the range for plotting
x1 = np.linspace(0, 4, 400)

# Constraint 1: 1500x₁ + 1000x₂ ≥ 2000
# x₂ ≥ (2000 - 1500x₁)/1000
x2_c1 = (2000 - 1500*x1) / 1000

# Constraint 2: 50x₁ + 100x₂ ≥ 150
# x₂ ≥ (150 - 50x₁)/100
x2_c2 = (150 - 50*x1) / 100

# Constraint 3: x₁ - 2x₂ ≤ 0
# x₂ ≥ x₁/2
x2_c3 = x1 / 2

# Plot constraint lines
ax.plot(x1, x2_c1, 'b-', linewidth=2, label='Constraint 1: 1500x₁ + 1000x₂ = 2000 (Calories)')
ax.plot(x1, x2_c2, 'r-', linewidth=2, label='Constraint 2: 50x₁ + 100x₂ = 150 (Protein)')
ax.plot(x1, x2_c3, 'g-', linewidth=2, label='Constraint 3: x₁ = 2x₂ (25% from shakes)')

# Fill feasible region
# The feasible region satisfies all constraints
x1_fill = np.linspace(0, 2, 400)
# Lower bound: maximum of all three constraint lower bounds
x2_lower = np.maximum(np.maximum((2000 - 1500*x1_fill) / 1000, (150 - 50*x1_fill) / 100), x1_fill / 2)
# Upper bound: plot limit
x2_upper = np.full_like(x1_fill, 2.5)

# Fill feasible region
ax.fill_between(x1_fill, x2_lower, x2_upper, where=(x2_lower <= x2_upper),
                alpha=0.3, color='yellow')

# Mark corner points
corner_points = {
    'B (1.5, 0.75)': (1.5, 0.75),
    'C (0.5, 1.25)': (0.5, 1.25)
}

for label, (x, y) in corner_points.items():
    ax.plot(x, y, 'ko', markersize=10, zorder=5)
    ax.annotate(label, (x, y), xytext=(10, 10), textcoords='offset points',
                fontsize=12, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.7))

# Mark optimal point with special emphasis
optimal_x, optimal_y = 0.5, 1.25
ax.plot(optimal_x, optimal_y, 'r*', markersize=25, zorder=6, label='OPTIMAL POINT')

# Add isoquant lines (objective function)
# Z = 12x₁ + 8x₂
# x₂ = (Z - 12x₁)/8
z_values = [16, 20, 24, 28]
for z in z_values:
    x2_iso = (z - 12*x1) / 8
    if z == 16:
        ax.plot(x1, x2_iso, 'k--', linewidth=2.5, alpha=0.8, label=f'Isocost: Z = ${z} (Optimal)')
    else:
        ax.plot(x1, x2_iso, 'k--', linewidth=1, alpha=0.4, label=f'Isocost: Z = ${z}')

# Add arrow showing direction of decreasing cost
ax.annotate('', xy=(0.3, 0.5), xytext=(1.0, 1.2),
            arrowprops=dict(arrowstyle='->', lw=2, color='purple'))
ax.text(0.7, 0.9, 'Decreasing Cost', fontsize=11, color='purple', fontweight='bold',
        rotation=-35)

# Labels and formatting
ax.set_xlabel('x₁ (Number of Pizzas)', fontsize=14, fontweight='bold')
ax.set_ylabel('x₂ (Number of Protein Shakes)', fontsize=14, fontweight='bold')
ax.set_title('Linear Programming: Frugal Fast-Food Fan Problem\nGraphical Solution Method', 
             fontsize=16, fontweight='bold')
ax.legend(loc='upper right', fontsize=10)
ax.grid(True, alpha=0.3)
ax.set_xlim(0, 3.5)
ax.set_ylim(0, 2.5)

# Add text box with solution
textstr = 'OPTIMAL SOLUTION:\n' + \
          'Point C: (0.5, 1.25)\n' + \
          '• 0.5 pizzas\n' + \
          '• 1.25 protein shakes\n' + \
          '• Minimum Cost = $16\n\n' + \
          'Verification:\n' + \
          '• Calories: 2000 ✓\n' + \
          '• Protein: 150g ✓\n' + \
          '• Shake calories: 62.5% ✓'
props = dict(boxstyle='round', facecolor='lightblue', alpha=0.8)
ax.text(2.3, 1.8, textstr, fontsize=10, verticalalignment='top',
        bbox=props, family='monospace')

plt.tight_layout()
plt.savefig('frugal_fastfood_graph.png', dpi=300, bbox_inches='tight')
plt.close()

print("Graph created successfully!")