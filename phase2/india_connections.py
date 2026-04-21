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

# Remove 'World' from analysis
df_trade = df_trade[(df_trade['reporter'] != 'World') & (df_trade['partner'] != 'World')]

print("="*80)
print("COUNTRIES CONNECTED TO INDIA")
print("="*80)

# Find all trades involving India (both as reporter and partner)
india_trades = df_trade[
    (df_trade['reporter'] == 'India') | 
    (df_trade['partner'] == 'India')
].copy()

print(f"\nTotal trade records involving India: {len(india_trades)}")

# Create edges where India is involved
india_connections = []

for _, row in india_trades.iterrows():
    reporter = row['reporter']
    partner = row['partner']
    value = row['value']
    flow_type = row['flow_type']
    year = row['year']
    
    if reporter == 'India':
        other_country = partner
    else:
        other_country = reporter
    
    india_connections.append({
        'other_country': other_country,
        'flow_type': flow_type,
        'value': value,
        'year': year
    })

# Convert to DataFrame
india_df = pd.DataFrame(india_connections)

# Aggregate by country and flow type
india_by_country_flow = india_df.groupby(['other_country', 'flow_type'])['value'].sum().reset_index()
india_by_country_flow.columns = ['country', 'flow_type', 'value']

# Get total trade (imports + exports combined)
india_by_country_total = india_df.groupby('other_country')['value'].sum().reset_index()
india_by_country_total.columns = ['country', 'total_trade']
india_by_country_total = india_by_country_total.sort_values('total_trade', ascending=False)

print("\n" + "="*80)
print("TOP 20 COUNTRIES CONNECTED TO INDIA (BY TOTAL TRADE VALUE)")
print("="*80)

top20_india = india_by_country_total.head(20)

print(f"\n{'Rank':<5} {'Country':<25} {'Total Trade Value (USD)':<30}")
print("-"*60)

for idx, (i, row) in enumerate(top20_india.iterrows(), 1):
    print(f"{idx:<5} {row['country']:<25} ${row['total_trade']:,.0f}")

# Save to CSV
top20_india.to_csv('india_connected_countries.csv', index=False)
print("\n✓ Top 20 countries connected to India saved to 'india_connected_countries.csv'")

# Get imports and exports separately for top 15
print("\n" + "="*80)
print("TOP 15 COUNTRIES - IMPORTS/EXPORTS BREAKDOWN")
print("="*80)

top15_india = india_by_country_total.head(15)

breakdown_data = []
for country in top15_india['country']:
    imports = india_by_country_flow[
        (india_by_country_flow['country'] == country) & 
        (india_by_country_flow['flow_type'] == 'Import')
    ]['value'].sum()
    
    exports = india_by_country_flow[
        (india_by_country_flow['country'] == country) & 
        (india_by_country_flow['flow_type'] == 'Export')
    ]['value'].sum()
    
    breakdown_data.append({
        'country': country,
        'imports_to_india': imports,
        'exports_from_india': exports,
        'total': imports + exports
    })

breakdown_df = pd.DataFrame(breakdown_data)
breakdown_df = breakdown_df.sort_values('total', ascending=False)

print(f"\n{'Country':<25} {'Imports to India':<25} {'Exports from India':<25}")
print("-"*75)

for _, row in breakdown_df.iterrows():
    print(f"{row['country']:<25} ${row['imports_to_india']:>23,.0f} ${row['exports_from_india']:>23,.0f}")

# Create visualization: Top 15 countries connected to India
fig, ax = plt.subplots(figsize=(14, 10))

top15_data = india_by_country_total.head(15).sort_values('total_trade', ascending=True)
countries = top15_data['country'].values
values = top15_data['total_trade'].values / 1e12  # Convert to trillions

colors = plt.cm.Blues(np.linspace(0.4, 0.9, len(top15_data)))
bars = ax.barh(range(len(top15_data)), values, color=colors)

ax.set_yticks(range(len(top15_data)))
ax.set_yticklabels(countries, fontsize=11)
ax.set_xlabel('Total Trade Value (Trillion USD)', fontsize=12, fontweight='bold')
ax.set_title('Top 15 Countries Connected to India (Total Trade Volume)', 
             fontsize=14, fontweight='bold', pad=20)
ax.grid(axis='x', alpha=0.3)

# Add value labels on bars
for i, (bar, val) in enumerate(zip(bars, values)):
    ax.text(val, bar.get_y() + bar.get_height()/2, f'${val:.2f}T', 
            ha='left', va='center', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('india_connections.png', dpi=300, bbox_inches='tight')
print("\n✓ Visualization saved to 'india_connections.png'")
plt.close(fig)

# Create a second visualization: Imports vs Exports comparison
fig, ax = plt.subplots(figsize=(14, 10))

top15_breakdown = breakdown_df.sort_values('total', ascending=True)
countries_breakdown = top15_breakdown['country'].values
imports = top15_breakdown['imports_to_india'].values / 1e12
exports = top15_breakdown['exports_from_india'].values / 1e12

x = np.arange(len(countries_breakdown))
width = 0.35

bars1 = ax.barh(x - width/2, imports, width, label='Imports to India', color='#E74C3C')
bars2 = ax.barh(x + width/2, exports, width, label='Exports from India', color='#3498DB')

ax.set_yticks(x)
ax.set_yticklabels(countries_breakdown, fontsize=11)
ax.set_xlabel('Trade Value (Trillion USD)', fontsize=12, fontweight='bold')
ax.set_title('India Trade Partners: Imports vs Exports (Top 15)', 
             fontsize=14, fontweight='bold', pad=20)
ax.legend(fontsize=11, loc='lower right')
ax.grid(axis='x', alpha=0.3)

# Add value labels on bars
for bars in [bars1, bars2]:
    for bar in bars:
        width_val = bar.get_width()
        if width_val > 0:
            ax.text(width_val, bar.get_y() + bar.get_height()/2, f'${width_val:.2f}T', 
                    ha='left', va='center', fontsize=9, fontweight='bold')

plt.tight_layout()
plt.savefig('india_imports_exports.png', dpi=300, bbox_inches='tight')
print("✓ Imports/Exports comparison saved to 'india_imports_exports.png'")
plt.close(fig)

print("\n" + "="*80)
print("INDIA CONNECTIVITY ANALYSIS COMPLETE")
print("="*80)
