import pandas as pd
import csv
import matplotlib.pyplot as plt
import numpy as np

# Read the CSV file
with open('TradeData_4_15_2026_16_5_4.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    data = list(reader)

# Convert to DataFrame
df = pd.DataFrame(data)

# Select relevant columns
columns_to_keep = ['reporterDesc', 'partnerDesc', 'flowDesc', 'primaryValue', 'refYear']
df = df[columns_to_keep].copy()

# Rename columns for clarity
df.columns = ['reporter', 'partner', 'flow_type', 'value', 'year']

# Convert value to numeric
df['value'] = pd.to_numeric(df['value'], errors='coerce')
df['year'] = pd.to_numeric(df['year'], errors='coerce')

# Keep all data
df = df.dropna(subset=['reporter', 'partner', 'flow_type', 'value'])

# Filter for Import and Export only
df_trade = df[df['flow_type'].isin(['Import', 'Export'])].copy()

# Remove 'World'
df_trade = df_trade[(df_trade['reporter'] != 'World') & (df_trade['partner'] != 'World')]

print("="*90)
print("HORMUZ STRAIT CLOSURE IMPACT ANALYSIS")
print("="*90)

# Gulf exporters (countries that ship through Hormuz)
gulf_exporters = [
    'Saudi Arabia', 'Iraq', 'United Arab Emirates', 'Kuwait', 'Iran', 'Qatar', 'Oman'
]

# All countries that import from Gulf exporters
print("\nStep 1: Identifying all trade flows through Hormuz...")
print("-" * 90)

hormuz_dependent = []

for _, row in df_trade.iterrows():
    reporter = row['reporter']
    partner = row['partner']
    value = row['value']
    flow_type = row['flow_type']
    
    # Check if this is an export FROM a Gulf exporter (would go through Hormuz)
    if reporter in gulf_exporters and flow_type == 'Export':
        hormuz_dependent.append({
            'exporter': reporter,
            'importer': partner,
            'flow_type': flow_type,
            'value': value,
            'uses_hormuz': 1
        })
    # Check if this is an import TO a Gulf exporter FROM outside (would come through Hormuz)
    elif partner in gulf_exporters and flow_type == 'Import':
        hormuz_dependent.append({
            'exporter': reporter,
            'importer': partner,
            'flow_type': flow_type,
            'value': value,
            'uses_hormuz': 1
        })

hormuz_df = pd.DataFrame(hormuz_dependent)

print(f"\nTotal trade flows involving Gulf exporters: {len(hormuz_df)}")
print(f"Total trade value through Hormuz region: ${hormuz_df['value'].sum():,.0f}")

# Calculate total trade by importer (imports from Gulf)
print("\n" + "="*90)
print("BEFORE HORMUZ CLOSURE - Imports from Gulf Exporters by Country")
print("="*90)

# Get all imports FROM Gulf exporters (exports from Gulf)
gulf_exports = hormuz_df[hormuz_df['flow_type'] == 'Export'].copy()
imports_by_country = gulf_exports.groupby('importer')['value'].sum().reset_index()
imports_by_country.columns = ['country', 'total_imports_from_gulf']
imports_by_country = imports_by_country.sort_values('total_imports_from_gulf', ascending=False)

print(f"\n{'Rank':<5} {'Country':<25} {'Imports from Gulf':<30} {'% of Total':<15}")
print("-" * 75)

total_gulf_trade = imports_by_country['total_imports_from_gulf'].sum()

for idx, (i, row) in enumerate(imports_by_country.iterrows(), 1):
    pct = (row['total_imports_from_gulf'] / total_gulf_trade) * 100
    print(f"{idx:<5} {row['country']:<25} ${row['total_imports_from_gulf']:>27,.0f} {pct:>13.2f}%")

# Save before scenario
imports_by_country.to_csv('hormuz_imports_before.csv', index=False)
print(f"\n✓ Saved to 'hormuz_imports_before.csv'")

# Calculate impact after Hormuz closure
print("\n" + "="*90)
print("AFTER HORMUZ CLOSURE - Impact Analysis")
print("="*90)

# The trade that would be disrupted = all exports from Gulf exporters
disrupted_value = gulf_exports['value'].sum()
print(f"\nTotal trade disrupted: ${disrupted_value:,.0f}")
print(f"Percentage of total Hormuz trade: {(disrupted_value/total_gulf_trade)*100:.1f}%")

# Per country impact
print(f"\n{'Rank':<5} {'Country':<25} {'Lost Imports':<30} {'% Loss':<15} {'% of Global':<15}")
print("-" * 90)

impact_df = imports_by_country.copy()
impact_df['lost_value'] = impact_df['total_imports_from_gulf']
impact_df['pct_loss'] = 100.0  # 100% loss since all Gulf exports blocked

for idx, (i, row) in enumerate(impact_df.iterrows(), 1):
    pct_global = (row['lost_value'] / disrupted_value) * 100
    print(f"{idx:<5} {row['country']:<25} ${row['lost_value']:>27,.0f} {100.0:>13.1f}% {pct_global:>13.2f}%")

# Calculate total imports for each country (to show what % of their total imports are affected)
print("\n" + "="*90)
print("DETAILED IMPACT: % of Each Country's TOTAL Oil Imports Affected")
print("="*90)

# Get total imports for each country (from all sources)
all_imports_by_country = df_trade[df_trade['flow_type'] == 'Import'].groupby('reporter')['value'].sum().reset_index()
all_imports_by_country.columns = ['country', 'total_imports']

# Merge with Hormuz impact
detailed_impact = impact_df[['country', 'lost_value']].copy()
detailed_impact = detailed_impact.merge(all_imports_by_country, left_on='country', right_on='country', how='left')
detailed_impact['pct_of_total_imports'] = (detailed_impact['lost_value'] / detailed_impact['total_imports'] * 100)
detailed_impact = detailed_impact.sort_values('pct_of_total_imports', ascending=False)

# Remove special categories for cleaner analysis
special_categories = ['Areas, nes', 'Other Asia, nes', 'Bunkers', 'Free Zones', 'Special Categories']
detailed_impact_clean = detailed_impact[~detailed_impact['country'].isin(special_categories)].copy()

print(f"\n{'Rank':<5} {'Country':<25} {'Hormuz Imports':<25} {'Total Imports':<25} {'% Affected':<15}")
print("-" * 95)

for idx, (i, row) in enumerate(detailed_impact_clean.head(10).iterrows(), 1):
    print(f"{idx:<5} {row['country']:<25} ${row['lost_value']:>22,.0f} ${row['total_imports']:>22,.0f} {row['pct_of_total_imports']:>13.1f}%")

# Save detailed impact
detailed_impact.to_csv('hormuz_impact_detailed.csv', index=False)
print(f"\n✓ Saved to 'hormuz_impact_detailed.csv'")

# Now analyze impact on EXPORTERS (Gulf exporters lose markets)
print("\n" + "="*90)
print("EFFECT ON EXPORTERS - GULF EXPORTERS' LOST MARKETS")
print("="*90)

# Get all exports FROM Gulf exporters
gulf_exports_by_country = gulf_exports.groupby('exporter')['value'].sum().reset_index()
gulf_exports_by_country.columns = ['country', 'lost_export_value']
gulf_exports_by_country = gulf_exports_by_country.sort_values('lost_export_value', ascending=False)

print(f"\n{'Rank':<5} {'Exporter':<25} {'Lost Export Value':<30} {'% of Total':<15}")
print("-" * 75)

total_exports_lost = gulf_exports_by_country['lost_export_value'].sum()

for idx, (i, row) in enumerate(gulf_exports_by_country.iterrows(), 1):
    pct = (row['lost_export_value'] / total_exports_lost) * 100
    print(f"{idx:<5} {row['country']:<25} ${row['lost_export_value']:>27,.0f} {pct:>13.2f}%")

# Save exporter impact
gulf_exports_by_country.to_csv('hormuz_exports_lost.csv', index=False)
print(f"\n✓ Saved to 'hormuz_exports_lost.csv'")

# Get each exporter's total exports to understand % impact
all_exports_by_exporter = df_trade[df_trade['flow_type'] == 'Export'].groupby('reporter')['value'].sum().reset_index()
all_exports_by_exporter.columns = ['country', 'total_exports']

exporter_impact = gulf_exports_by_country.merge(all_exports_by_exporter, left_on='country', right_on='country', how='left')
exporter_impact['pct_of_total_exports'] = (exporter_impact['lost_export_value'] / exporter_impact['total_exports'] * 100)
exporter_impact = exporter_impact.sort_values('pct_of_total_exports', ascending=False)

print(f"\n" + "="*90)
print("EXPORTER IMPACT: % of Each Country's TOTAL Oil Exports Affected")
print("="*90)

print(f"\n{'Rank':<5} {'Exporter':<25} {'Lost Exports':<25} {'Total Exports':<25} {'% Affected':<15}")
print("-" * 95)

for idx, (i, row) in enumerate(exporter_impact.iterrows(), 1):
    print(f"{idx:<5} {row['country']:<25} ${row['lost_export_value']:>22,.0f} ${row['total_exports']:>22,.0f} {row['pct_of_total_exports']:>13.1f}%")

# Save exporter detailed impact
exporter_impact.to_csv('hormuz_exporter_impact_detailed.csv', index=False)
print(f"\n✓ Saved to 'hormuz_exporter_impact_detailed.csv'")

# Create visualization: Importers and Exporters Impact (2 subplots)
fig, axes = plt.subplots(1, 2, figsize=(16, 8))

# Plot 1: Importers - Lost import value (Top 10, cleaned)
top10 = detailed_impact_clean.nlargest(10, 'lost_value').sort_values('lost_value', ascending=True)
ax1 = axes[0]
colors1 = plt.cm.Reds(np.linspace(0.4, 0.9, len(top10)))
bars1 = ax1.barh(range(len(top10)), top10['lost_value'].values / 1e12, color=colors1)
ax1.set_yticks(range(len(top10)))
ax1.set_yticklabels(top10['country'].values, fontsize=11)
ax1.set_xlabel('Lost Import Value (Trillion USD)', fontsize=12, fontweight='bold')
ax1.set_title('🌍 HORMUZ STRAIT CLOSURE IMPACT - IMPORTERS\nTop 10 Countries: Lost Oil Import Value', 
              fontsize=13, fontweight='bold', pad=15)
ax1.grid(axis='x', alpha=0.3)

for i, (bar, val) in enumerate(zip(bars1, top10['lost_value'].values / 1e12)):
    ax1.text(val, bar.get_y() + bar.get_height()/2, f'${val:.2f}T', 
             ha='left', va='center', fontsize=10, fontweight='bold')

# Plot 2: Exporters - Lost export value
top_exporters_value = exporter_impact.nlargest(7, 'lost_export_value').sort_values('lost_export_value', ascending=True)
ax2 = axes[1]
colors2 = plt.cm.Blues(np.linspace(0.4, 0.9, len(top_exporters_value)))
bars2 = ax2.barh(range(len(top_exporters_value)), top_exporters_value['lost_export_value'].values / 1e12, color=colors2)
ax2.set_yticks(range(len(top_exporters_value)))
ax2.set_yticklabels(top_exporters_value['country'].values, fontsize=11)
ax2.set_xlabel('Lost Export Value (Trillion USD)', fontsize=12, fontweight='bold')
ax2.set_title('🏭 HORMUZ STRAIT CLOSURE IMPACT - EXPORTERS\nGulf Producers: Lost Oil Export Markets', 
              fontsize=13, fontweight='bold', pad=15)
ax2.grid(axis='x', alpha=0.3)

for i, (bar, val) in enumerate(zip(bars2, top_exporters_value['lost_export_value'].values / 1e12)):
    ax2.text(val, bar.get_y() + bar.get_height()/2, f'${val:.2f}T', 
             ha='left', va='center', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('visualizations/hormuz_closure_impact.png', dpi=300, bbox_inches='tight')
print(f"✓ Visualization saved to 'visualizations/hormuz_closure_impact.png' (2-panel analysis)")
plt.close(fig)

# Summary statistics
print("\n" + "="*90)
print("SUMMARY STATISTICS")
print("="*90)

print(f"\n📊 Gulf Exporters Analyzed: {len(gulf_exporters)}")
print(f"   {', '.join(gulf_exporters)}")

print(f"\n📊 Trade Statistics:")
print(f"   Total trade through Hormuz: ${disrupted_value:,.0f}")
print(f"   Affected importing countries: {len(detailed_impact[detailed_impact['lost_value'] > 0])}")

# Top 5 most affected
top5_by_value = detailed_impact_clean.nlargest(5, 'lost_value')
top5_by_pct = detailed_impact_clean.nlargest(5, 'pct_of_total_imports')

print(f"\n📊 Top 5 Most Affected Importers (by import value - cleaned):")
for idx, (i, row) in enumerate(top5_by_value.iterrows(), 1):
    print(f"   {idx}. {row['country']:<20} ${row['lost_value']:>15,.0f}")

print(f"\n📊 Top 5 Most Vulnerable Importers (by % of total imports - cleaned):")
for idx, (i, row) in enumerate(top5_by_pct.iterrows(), 1):
    print(f"   {idx}. {row['country']:<20} {row['pct_of_total_imports']:>14.1f}% of imports")

# Top 5 exporters most affected
top5_exporters_value = exporter_impact.nlargest(5, 'lost_export_value')
top5_exporters_pct = exporter_impact.nlargest(5, 'pct_of_total_exports')

print(f"\n📊 Top 5 Exporters Most Affected (by export value):")
for idx, (i, row) in enumerate(top5_exporters_value.iterrows(), 1):
    print(f"   {idx}. {row['country']:<20} ${row['lost_export_value']:>15,.0f}")

print(f"\n📊 Top 5 Exporters Most Vulnerable (by % of total exports):")
for idx, (i, row) in enumerate(top5_exporters_pct.iterrows(), 1):
    print(f"   {idx}. {row['country']:<20} {row['pct_of_total_exports']:>14.1f}% of exports")

print("\n" + "="*90)
print("✓ HORMUZ CLOSURE ANALYSIS COMPLETE")
print("="*90)
