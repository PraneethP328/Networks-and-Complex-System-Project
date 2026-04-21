import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import csv
from collections import defaultdict

# Load the data
file_path = 'TradeData_4_15_2026_16_5_4.csv'

print("Loading trade data...")
df_trade = []
with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
    reader = csv.DictReader(f)
    for row in reader:
        try:
            primary_value = float(row['primaryValue']) if row['primaryValue'] else 0
            ref_year = int(row['refYear'])
            df_trade.append({
                'reporter': row['reporterDesc'],
                'partner': row['partnerDesc'],
                'flow_type': row['flowDesc'],
                'value': primary_value,
                'year': ref_year
            })
        except (ValueError, KeyError, TypeError):
            continue

df_trade = pd.DataFrame(df_trade)
print(f"✓ Loaded {len(df_trade)} trade records")

# Malacca Strait region exporters (Southeast Asian & East Asian exporters that ship through Malacca)
# These are countries whose exports pass through Malacca Strait to reach Western markets
malacca_region_exporters = [
    'China',
    'Indonesia',
    'Malaysia',
    'Singapore',
    'Thailand',
    'Vietnam',
    'Philippines',
    'Japan',
    'Rep. of Korea',
    'Taiwan',
    'Myanmar',
    'Cambodia',
    'Laos',
    'Brunei'
]

print("\n" + "="*90)
print("MALACCA STRAIT CLOSURE ANALYSIS (India-led war scenario)")
print("="*90)
print(f"\nAssumption: Malacca Strait closed by India during war")
print(f"Affected Exporters: {', '.join(malacca_region_exporters)}")

# Find all exports FROM Malacca region exporters
exports_df = df_trade[df_trade['flow_type'] == 'Export'].copy()
malacca_exports = exports_df[exports_df['reporter'].isin(malacca_region_exporters)].copy()

print(f"\nTotal export records from Malacca region: {len(malacca_exports)}")

# Calculate total value of exports through Malacca
malacca_trade_volume = malacca_exports['value'].sum()
print(f"Total trade volume through Malacca: ${malacca_trade_volume:,.0f}")
print(f"Total trade volume through Malacca: ${malacca_trade_volume/1e12:.3f} Trillion USD")

# Group by importing country to see which countries would be affected
detailed_impact = []

for _, row in malacca_exports.iterrows():
    if pd.notna(row['partner']):
        detailed_impact.append({
            'country': row['partner'],
            'lost_value': row['value'],
            'source_exporter': row['reporter']
        })

if detailed_impact:
    detailed_impact_df = pd.DataFrame(detailed_impact)
    detailed_impact_df = detailed_impact_df.groupby('country')['lost_value'].sum().reset_index()
    detailed_impact_df = detailed_impact_df.sort_values('lost_value', ascending=False)
    
    # Get all imports by country (to calculate percentage)
    all_imports = exports_df.groupby('partner')['value'].sum().reset_index()
    all_imports.columns = ['country', 'total_imports']
    
    detailed_impact_df = detailed_impact_df.merge(all_imports, on='country', how='left')
    detailed_impact_df['pct_of_total_imports'] = (detailed_impact_df['lost_value'] / detailed_impact_df['total_imports'] * 100).fillna(0)
    detailed_impact_df = detailed_impact_df.sort_values('lost_value', ascending=False)
    
    # Remove special categories for clean analysis
    special_categories = ['Areas, nes', 'Other Asia, nes', 'Bunkers', 'Free Zones', 'Special Categories', 
                         'North America and Central America, nes', 'Other Europe, nes', 'Other Africa, nes', 
                         'Other America, nes', 'World']
    detailed_impact_clean = detailed_impact_df[~detailed_impact_df['country'].isin(special_categories)].copy()
    
    print("\n" + "="*90)
    print("DETAILED IMPACT: Countries Most Affected by Malacca Closure")
    print("="*90)
    print(f"\n{'Rank':<5} {'Country':<30} {'Lost Import Value':<25} {'Total Imports':<25} {'% Affected':<12}")
    print("-" * 90)
    
    for rank, (idx, row) in enumerate(detailed_impact_clean.head(15).iterrows(), 1):
        lost = row['lost_value']
        total = row['total_imports']
        pct = row['pct_of_total_imports']
        print(f"{rank:<5} {row['country']:<30} ${lost:>22,.0f} ${total:>22,.0f} {pct:>10.1f}%")
    
    detailed_impact_clean.to_csv('malacca_impact_detailed.csv', index=False)
    print(f"\n✓ Saved to 'malacca_impact_detailed.csv'")

print("\n" + "="*90)
print("EFFECT ON EXPORTERS - MALACCA REGION EXPORTERS' LOST MARKETS")
print("="*90)

# Calculate exporter impact
exporter_impact = []
for exporter in malacca_region_exporters:
    exporter_exports = exports_df[exports_df['reporter'] == exporter]['value'].sum()
    malacca_exporter_loss = malacca_exports[malacca_exports['reporter'] == exporter]['value'].sum()
    
    if malacca_exporter_loss > 0:
        pct_of_total = (malacca_exporter_loss / exporter_exports * 100) if exporter_exports > 0 else 0
        exporter_impact.append({
            'country': exporter,
            'lost_export_value': malacca_exporter_loss,
            'total_exports': exporter_exports,
            'pct_of_total_exports': pct_of_total
        })

exporter_impact_df = pd.DataFrame(exporter_impact)
exporter_impact_df = exporter_impact_df.sort_values('lost_export_value', ascending=False)

print(f"\n{'Rank':<5} {'Exporter':<30} {'Lost Export Value':<25} {'% of Total':<12}")
print("-" * 70)

for rank, (idx, row) in enumerate(exporter_impact_df.iterrows(), 1):
    lost = row['lost_export_value']
    pct = row['pct_of_total_exports']
    print(f"{rank:<5} {row['country']:<30} ${lost:>22,.0f} {pct:>10.1f}%")

exporter_impact_df.to_csv('malacca_exports_lost.csv', index=False)
print(f"\n✓ Saved to 'malacca_exports_lost.csv'")

print("\n" + "="*90)
print("EXPORTER IMPACT: % of Each Malacca Region Exporter's Total Exports Affected")
print("="*90)

print(f"\n{'Rank':<5} {'Exporter':<30} {'Lost Exports':<25} {'Total Exports':<25} {'% Affected':<12}")
print("-" * 90)

for rank, (idx, row) in enumerate(exporter_impact_df.iterrows(), 1):
    lost = row['lost_export_value']
    total = row['total_exports']
    pct = row['pct_of_total_exports']
    print(f"{rank:<5} {row['country']:<30} ${lost:>22,.0f} ${total:>22,.0f} {pct:>10.1f}%")

exporter_impact_df.to_csv('malacca_exporter_impact_detailed.csv', index=False)
print(f"\n✓ Saved to 'malacca_exporter_impact_detailed.csv'")

# Create visualization: Importers and Exporters Impact (2 subplots)
fig, axes = plt.subplots(1, 2, figsize=(16, 8))

# Plot 1: Importers - Lost import value (Top 10, cleaned)
top10 = detailed_impact_clean.nlargest(10, 'lost_value').sort_values('lost_value', ascending=True)
ax1 = axes[0]
colors1 = plt.cm.Greens(np.linspace(0.4, 0.9, len(top10)))
bars1 = ax1.barh(range(len(top10)), top10['lost_value'].values / 1e12, color=colors1)
ax1.set_yticks(range(len(top10)))
ax1.set_yticklabels(top10['country'].values, fontsize=11)
ax1.set_xlabel('Lost Import Value (Trillion USD)', fontsize=12, fontweight='bold')
ax1.set_title('🌏 MALACCA STRAIT CLOSURE IMPACT - IMPORTERS\nTop 10 Countries: Lost Import Value from SE Asia', 
              fontsize=13, fontweight='bold', pad=15)
ax1.grid(axis='x', alpha=0.3)

for i, (bar, val) in enumerate(zip(bars1, top10['lost_value'].values / 1e12)):
    ax1.text(val, bar.get_y() + bar.get_height()/2, f'${val:.2f}T', 
             ha='left', va='center', fontsize=10, fontweight='bold')

# Plot 2: Exporters - Lost export value
top_exporters_value = exporter_impact_df.nlargest(14, 'lost_export_value').sort_values('lost_export_value', ascending=True)
ax2 = axes[1]
colors2 = plt.cm.Blues(np.linspace(0.4, 0.9, len(top_exporters_value)))
bars2 = ax2.barh(range(len(top_exporters_value)), top_exporters_value['lost_export_value'].values / 1e12, color=colors2)
ax2.set_yticks(range(len(top_exporters_value)))
ax2.set_yticklabels(top_exporters_value['country'].values, fontsize=11)
ax2.set_xlabel('Lost Export Value (Trillion USD)', fontsize=12, fontweight='bold')
ax2.set_title('🏭 MALACCA STRAIT CLOSURE IMPACT - EXPORTERS\nSoutheast Asia & East Asia: Lost Export Markets', 
              fontsize=13, fontweight='bold', pad=15)
ax2.grid(axis='x', alpha=0.3)

for i, (bar, val) in enumerate(zip(bars2, top_exporters_value['lost_export_value'].values / 1e12)):
    ax2.text(val, bar.get_y() + bar.get_height()/2, f'${val:.2f}T', 
             ha='left', va='center', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('visualizations/malacca_closure_impact.png', dpi=300, bbox_inches='tight')
plt.close()

print("\n" + "="*90)
print("SUMMARY STATISTICS")
print("="*90)

print(f"\n📊 Malacca Region Exporters Analyzed: {len(exporter_impact_df)}")
print(f"   {', '.join([x for x in exporter_impact_df['country'].values])}")

print(f"\n📊 Trade Statistics:")
print(f"   Total trade through Malacca: ${malacca_trade_volume:,.0f}")
print(f"   Total trade through Malacca: ${malacca_trade_volume/1e12:.3f} Trillion USD")
print(f"   Affected importing countries: {len(detailed_impact_df)}")

top5_importers = detailed_impact_clean.head(5)
print(f"\n📊 Top 5 Most Affected Importers (by import value - cleaned):")
for idx, (i, row) in enumerate(top5_importers.iterrows(), 1):
    print(f"   {idx}. {row['country']:<30} ${row['lost_value']/1e9:.2f}B")

top5_vulnerable = detailed_impact_clean.nlargest(5, 'pct_of_total_imports')
print(f"\n📊 Top 5 Most Vulnerable Importers (by % of total imports - cleaned):")
for idx, (i, row) in enumerate(top5_vulnerable.iterrows(), 1):
    print(f"   {idx}. {row['country']:<30} {row['pct_of_total_imports']:.1f}% of imports")

top5_exporters = exporter_impact_df.head(5)
print(f"\n📊 Top 5 Exporters Most Affected (by export value):")
for idx, (i, row) in enumerate(top5_exporters.iterrows(), 1):
    print(f"   {idx}. {row['country']:<30} ${row['lost_export_value']/1e9:.2f}B")

print(f"\n✓ Visualization saved to 'malacca_closure_impact.png' (2-panel analysis)")

print("\n" + "="*90)
print("✓ MALACCA CLOSURE ANALYSIS COMPLETE")
print("="*90)
