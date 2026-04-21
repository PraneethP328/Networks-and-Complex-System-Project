import pandas as pd
import csv
import matplotlib.pyplot as plt

# Read the CSV file properly, handling the extra trailing column
with open('TradeData_4_15_2026_16_5_4.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    data = list(reader)

# Convert to DataFrame
df = pd.DataFrame(data)

# Select relevant columns
columns_to_keep = ['reporterDesc', 'partnerDesc', 'partner2Desc', 'flowDesc', 'primaryValue', 'refYear']
df = df[columns_to_keep].copy()

# Rename columns for clarity
df.columns = ['reporter', 'partner', 'partner2', 'flow_type', 'value', 'year']

# Convert value to numeric, handling any non-numeric values
df['value'] = pd.to_numeric(df['value'], errors='coerce')
df['year'] = pd.to_numeric(df['year'], errors='coerce')

# Keep all years (using original unfiltered data)
# DO NOT remove special categories like "nes", "World", "Bunkers" etc.
# df = df[df['year'] != 2016]  # COMMENTED OUT - keep all data

# Drop rows with NaN values in critical columns
df = df.dropna(subset=['reporter', 'flow_type', 'value'])

print("Data shape:", df.shape)
print("\nFirst few rows:")
print(df.head())
print("\nFlow types:", df['flow_type'].unique())
print("\nYears in data:", sorted(df['year'].unique()))

# Separate imports and exports
imports_df = df[df['flow_type'] == 'Import'].copy()
exports_df = df[df['flow_type'] == 'Export'].copy()

print("\n--- IMPORTS ANALYSIS ---")
print(f"Total import records: {len(imports_df)}")

# Group by reporter and year, sum values, then average across years
imports_by_reporter = imports_df.groupby(['reporter', 'year'])['value'].sum().reset_index()
imports_avg = imports_by_reporter.groupby('reporter')['value'].mean().reset_index()
imports_avg.columns = ['reporter', 'avg_value']
imports_avg = imports_avg.sort_values('avg_value', ascending=False)

print("\nTop 4 Importers (by average annual import value):")
top4_importers = imports_avg.head(4)
for idx, row in top4_importers.iterrows():
    print(f"{row['reporter']}: ${row['avg_value']:,.2f}")

print("\n--- EXPORTS ANALYSIS ---")
print(f"Total export records: {len(exports_df)}")

# Group by reporter and year, sum values, then average across years
exports_by_reporter = exports_df.groupby(['reporter', 'year'])['value'].sum().reset_index()
exports_avg = exports_by_reporter.groupby('reporter')['value'].mean().reset_index()
exports_avg.columns = ['reporter', 'avg_value']
exports_avg = exports_avg.sort_values('avg_value', ascending=False)

print("\nTop 4 Exporters (by average annual export value):")
top4_exporters = exports_avg.head(4)
for idx, row in top4_exporters.iterrows():
    print(f"{row['reporter']}: ${row['avg_value']:,.2f}")

# Save results to CSV files
top4_importers.to_csv('top4_importers.csv', index=False)
top4_exporters.to_csv('top4_exporters.csv', index=False)

print("\n✓ Results saved to 'top4_importers.csv' and 'top4_exporters.csv'")

# Create visualization 1: Top 4 Importers (separate PNG)
fig1, ax1 = plt.subplots(figsize=(10, 6))

importers_data = top4_importers.sort_values('avg_value', ascending=True)
colors_imp = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D']

bars1 = ax1.barh(importers_data['reporter'], importers_data['avg_value']/1e12, color=colors_imp)
ax1.set_xlabel('Average Annual Import Value (Trillion $)', fontsize=12, fontweight='bold')
ax1.set_title('Top 4 Oil Importers (2014-2015 Average)', fontsize=13, fontweight='bold')
ax1.grid(axis='x', alpha=0.3)

# Add value labels on bars
for i, bar in enumerate(bars1):
    width = bar.get_width()
    ax1.text(width, bar.get_y() + bar.get_height()/2, f'${width:.2f}T', 
             ha='left', va='center', fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig('top4_importers.png', dpi=300, bbox_inches='tight')
print("✓ Visualization saved to 'top4_importers.png'")
plt.close(fig1)

# Create visualization 2: Top 4 Exporters (separate PNG)
fig2, ax2 = plt.subplots(figsize=(10, 6))

exporters_data = top4_exporters.sort_values('avg_value', ascending=True)
colors_exp = ['#6A994E', '#BC4749', '#2E86AB', '#A23B72']

bars2 = ax2.barh(exporters_data['reporter'], exporters_data['avg_value']/1e12, color=colors_exp)
ax2.set_xlabel('Average Annual Export Value (Trillion $)', fontsize=12, fontweight='bold')
ax2.set_title('Top 4 Oil Exporters (2014-2015 Average)', fontsize=13, fontweight='bold')
ax2.grid(axis='x', alpha=0.3)

# Add value labels on bars
for i, bar in enumerate(bars2):
    width = bar.get_width()
    ax2.text(width, bar.get_y() + bar.get_height()/2, f'${width:.2f}T', 
             ha='left', va='center', fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig('top4_exporters.png', dpi=300, bbox_inches='tight')
print("✓ Visualization saved to 'top4_exporters.png'")
plt.close(fig2)
