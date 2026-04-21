import pandas as pd
import csv
import networkx as nx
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

# Keep all years and data
df = df.dropna(subset=['reporter', 'partner', 'flow_type', 'value'])

# Filter for Import and Export only
df_trade = df[df['flow_type'].isin(['Import', 'Export'])].copy()

print("="*80)
print("FINDING LARGEST TRADE EDGES (MOST COSTLY FLOWS)")
print("="*80)

# Remove 'World' from analysis
df_trade = df_trade[(df_trade['reporter'] != 'World') & (df_trade['partner'] != 'World')]

# Aggregate trade values by reporter-partner pairs (both directions combined)
# Group by both directions to avoid duplicates (A->B and B->A counted as one edge)
trade_flows = df_trade.groupby(['reporter', 'partner'])['value'].sum().reset_index()

# Create undirected representation to avoid counting both (A,B) and (B,A)
# Sort the pair names alphabetically to normalize them
trade_flows['edge_pair'] = trade_flows.apply(
    lambda row: tuple(sorted([row['reporter'], row['partner']])), 
    axis=1
)

# Aggregate by the normalized edge pair
largest_edges = trade_flows.groupby('edge_pair')['value'].sum().reset_index()
largest_edges.columns = ['edge_pair', 'total_value']
largest_edges['country_a'] = largest_edges['edge_pair'].apply(lambda x: x[0])
largest_edges['country_b'] = largest_edges['edge_pair'].apply(lambda x: x[1])
largest_edges = largest_edges.drop('edge_pair', axis=1)

# Sort by total value
largest_edges = largest_edges.sort_values('total_value', ascending=False)

print(f"\nTotal unique trade edges (undirected): {len(largest_edges)}")

print("\n" + "="*80)
print("TOP 20 LARGEST TRADE EDGES")
print("="*80)

top20 = largest_edges.head(20)

print(f"\n{'Rank':<5} {'Country A':<20} {'Country B':<20} {'Total Value (USD)':<25}")
print("-"*70)

for idx, (i, row) in enumerate(top20.iterrows(), 1):
    print(f"{idx:<5} {row['country_a']:<20} {row['country_b']:<20} ${row['total_value']:,.0f}")

# Save top 20 to CSV
top20.to_csv('top20_largest_edges.csv', index=False)
print("\n✓ Top 20 edges saved to 'top20_largest_edges.csv'")

# Create visualization: Top 15 largest edges
fig, ax = plt.subplots(figsize=(14, 10))

top15 = largest_edges.head(15)
edge_labels = [f"{row['country_a']} ↔ {row['country_b']}" for _, row in top15.iterrows()]
values = top15['total_value'].values / 1e12  # Convert to trillions

# Create horizontal bar chart
colors = plt.cm.RdYlGn(np.linspace(0.3, 0.9, len(top15)))
bars = ax.barh(range(len(top15)), values, color=colors)

ax.set_yticks(range(len(top15)))
ax.set_yticklabels(edge_labels, fontsize=10)
ax.set_xlabel('Total Trade Value (Trillion USD)', fontsize=12, fontweight='bold')
ax.set_title('Top 15 Most Costly Trade Edges (Bilateral Trade Flows)', 
             fontsize=14, fontweight='bold', pad=20)
ax.grid(axis='x', alpha=0.3)
ax.invert_yaxis()

# Add value labels on bars
for i, (bar, val) in enumerate(zip(bars, values)):
    ax.text(val, bar.get_y() + bar.get_height()/2, f'${val:.2f}T', 
            ha='left', va='center', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('largest_edges.png', dpi=300, bbox_inches='tight')
print("✓ Visualization saved to 'largest_edges.png'")
plt.close(fig)

print("\n" + "="*80)
print("EDGE ANALYSIS COMPLETE")
print("="*80)
