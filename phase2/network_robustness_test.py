import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import csv
import networkx as nx
from collections import defaultdict
import copy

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

# Create directed graph from trade data
print("\nBuilding trade network...")
G = nx.DiGraph()

# Aggregate trade values more efficiently
trade_aggregated = df_trade[df_trade['reporter'] != df_trade['partner']].groupby(['reporter', 'partner'])['value'].sum().reset_index()

for _, row in trade_aggregated.iterrows():
    reporter = row['reporter']
    partner = row['partner']
    value = row['value']
    
    if pd.notna(reporter) and pd.notna(partner):
        G.add_edge(reporter, partner, weight=value)

# Remove 'World' node if it exists
if 'World' in G.nodes():
    G.remove_node('World')

print(f"✓ Network created: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

# Calculate total network trade value
total_trade_value = sum(data['weight'] for u, v, data in G.edges(data=True))
print(f"✓ Total network trade value: ${total_trade_value/1e12:.3f} Trillion USD")

# Load trade hubs from pre-calculated eigenvector centrality
print("\nLoading trade hubs from trade_hubs_centrality.csv...")
hubs_df = pd.read_csv('trade_hubs_centrality.csv')
hubs_list = hubs_df['country'].tolist()

# Filter hubs to only those in the network
targeted_removal_order = [hub for hub in hubs_list if hub in G.nodes()]
print(f"✓ Loaded {len(targeted_removal_order)} trade hubs for targeted removal (by Eigenvector Centrality)")

# Create random removal order from nodes in network
random_removal_order = list(G.nodes())
np.random.shuffle(random_removal_order)

print(f"\n✓ Nodes ranked by betweenness centrality (for targeted removal)")
print(f"✓ Random removal order created")

# Function to calculate remaining trade after node removal
def calculate_remaining_trade(graph, removed_nodes):
    """Calculate total trade value in graph after removing specified nodes"""
    temp_graph = graph.copy()
    for node in removed_nodes:
        if node in temp_graph.nodes():
            temp_graph.remove_node(node)
    
    if temp_graph.number_of_edges() == 0:
        return 0
    
    remaining_value = sum(data['weight'] for u, v, data in temp_graph.edges(data=True))
    return remaining_value

# Perform robustness analysis
print("\nPerforming RANDOM removal robustness analysis...")
random_trade_remaining = [100]  # Start with 100% when no nodes removed
random_nodes_removed = [0]

for i, node_to_remove in enumerate(random_removal_order):
    removed_nodes = random_removal_order[:i+1]
    remaining_trade = calculate_remaining_trade(G, removed_nodes)
    remaining_pct = (remaining_trade / total_trade_value) * 100
    random_trade_remaining.append(remaining_pct)
    random_nodes_removed.append(i + 1)
    
    if (i + 1) % 50 == 0:
        print(f"  Removed {i+1} nodes, remaining trade: {remaining_pct:.2f}%")

print(f"  ✓ Random removal complete")

print("\nPerforming TARGETED removal robustness analysis...")
targeted_trade_remaining = [100]  # Start with 100% when no nodes removed
targeted_nodes_removed = [0]

for i, node_to_remove in enumerate(targeted_removal_order):
    removed_nodes = targeted_removal_order[:i+1]
    remaining_trade = calculate_remaining_trade(G, removed_nodes)
    remaining_pct = (remaining_trade / total_trade_value) * 100
    targeted_trade_remaining.append(remaining_pct)
    targeted_nodes_removed.append(i + 1)
    
    if (i + 1) % 50 == 0:
        print(f"  Removed {i+1} nodes ({targeted_removal_order[i]}), remaining trade: {remaining_pct:.2f}%")

print(f"  ✓ Targeted removal complete")

# Create visualization
fig, axes = plt.subplots(1, 2, figsize=(18, 7))

# Plot 1: Both curves on same graph
ax1 = axes[0]
ax1.plot(random_nodes_removed, random_trade_remaining, linewidth=2.5, marker='o', markersize=3, 
         label='Random Removal', color='#3498db', alpha=0.8)
ax1.plot(targeted_nodes_removed, targeted_trade_remaining, linewidth=2.5, marker='s', markersize=3, 
         label='Targeted Removal (High Centrality)', color='#e74c3c', alpha=0.8)
ax1.set_xlabel('Number of Nodes Removed', fontsize=12, fontweight='bold')
ax1.set_ylabel('Remaining Trade Value (%)', fontsize=12, fontweight='bold')
ax1.set_title('Network Robustness: Random vs Targeted Node Removal', fontsize=13, fontweight='bold', pad=15)
ax1.grid(True, alpha=0.3)
ax1.legend(fontsize=11, loc='upper right')
ax1.set_ylim([-5, 105])

# Add annotations for key points
# Random removal: 50% threshold
idx_50_random = next((i for i, v in enumerate(random_trade_remaining) if v <= 50), len(random_trade_remaining)-1)
if idx_50_random < len(random_nodes_removed):
    ax1.plot(random_nodes_removed[idx_50_random], random_trade_remaining[idx_50_random], 'o', 
             color='#3498db', markersize=10, markerfacecolor='none', markeredgewidth=2)
    ax1.text(random_nodes_removed[idx_50_random], random_trade_remaining[idx_50_random] + 5, 
             f'{random_nodes_removed[idx_50_random]} nodes\n({random_trade_remaining[idx_50_random]:.1f}%)', 
             fontsize=9, ha='center', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

# Targeted removal: 50% threshold
idx_50_targeted = next((i for i, v in enumerate(targeted_trade_remaining) if v <= 50), len(targeted_trade_remaining)-1)
if idx_50_targeted < len(targeted_nodes_removed):
    ax1.plot(targeted_nodes_removed[idx_50_targeted], targeted_trade_remaining[idx_50_targeted], 's', 
             color='#e74c3c', markersize=10, markerfacecolor='none', markeredgewidth=2)
    ax1.text(targeted_nodes_removed[idx_50_targeted], targeted_trade_remaining[idx_50_targeted] - 8, 
             f'{targeted_nodes_removed[idx_50_targeted]} nodes\n({targeted_trade_remaining[idx_50_targeted]:.1f}%)', 
             fontsize=9, ha='center', bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.5))

# Plot 2: Individual subplots
ax2a = axes[1]
ax2a.plot(random_nodes_removed, random_trade_remaining, linewidth=2.5, marker='o', markersize=3, 
         color='#3498db', alpha=0.8, label='Random Removal')
ax2a.fill_between(random_nodes_removed, 0, random_trade_remaining, alpha=0.2, color='#3498db')
ax2a.set_xlabel('Number of Nodes Removed', fontsize=12, fontweight='bold')
ax2a.set_ylabel('Remaining Trade Value (%)', fontsize=12, fontweight='bold')
ax2a.set_title('Random Node Removal', fontsize=12, fontweight='bold', pad=12)
ax2a.grid(True, alpha=0.3)
ax2a.set_ylim([-5, 105])

# Create a separate figure for targeted removal
fig2, ax2b = plt.subplots(1, 1, figsize=(9, 7))
ax2b.plot(targeted_nodes_removed, targeted_trade_remaining, linewidth=2.5, marker='s', markersize=3, 
         color='#e74c3c', alpha=0.8, label='Targeted Removal')
ax2b.fill_between(targeted_nodes_removed, 0, targeted_trade_remaining, alpha=0.2, color='#e74c3c')
ax2b.set_xlabel('Number of Nodes Removed', fontsize=12, fontweight='bold')
ax2b.set_ylabel('Remaining Trade Value (%)', fontsize=12, fontweight='bold')
ax2b.set_title('Targeted Node Removal (High Betweenness Centrality)', fontsize=12, fontweight='bold', pad=12)
ax2b.grid(True, alpha=0.3)
ax2b.set_ylim([-5, 105])

# Add annotations for most critical nodes
print("\n" + "="*90)
print("TOP TRADE HUBS (by Eigenvector Centrality)")
print("="*90)
print(f"\n{'Rank':<5} {'Country':<30} {'Eigenvector Centrality':<25} {'Impact if Removed':<20}")
print("-" * 80)

# Show impact of removing each of top 10 hubs
for rank, hub in enumerate(targeted_removal_order[:10], 1):
    impact = calculate_remaining_trade(G, [hub])
    impact_pct = (impact / total_trade_value) * 100
    pct_lost = 100 - impact_pct
    eigen_centrality = hubs_df[hubs_df['country'] == hub]['eigenvector'].values[0] if hub in hubs_df['country'].values else 0
    print(f"{rank:<5} {hub:<30} {eigen_centrality:>23.4f} {pct_lost:>18.2f}% lost")

plt.figure(fig2.number)
plt.tight_layout()
plt.savefig('visualizations/network_robustness_targeted.png', dpi=300, bbox_inches='tight')
plt.close()

# Save the combined comparison figure
plt.figure(fig.number)
axes[1].axis('off')  # Hide the second subplot as we created separate figure for targeted
plt.tight_layout()
plt.savefig('visualizations/network_robustness_comparison.png', dpi=300, bbox_inches='tight')
plt.close()

# Calculate and display statistics
print("\n" + "="*90)
print("ROBUSTNESS ANALYSIS SUMMARY")
print("="*90)

# Find nodes needed to disrupt 50% trade
nodes_50_random = next((i for i, v in enumerate(random_trade_remaining) if v <= 50), len(random_trade_remaining)-1)
nodes_50_targeted = next((i for i, v in enumerate(targeted_trade_remaining) if v <= 50), len(targeted_trade_remaining)-1)

# Find nodes needed to disrupt 90% trade
nodes_90_random = next((i for i, v in enumerate(random_trade_remaining) if v <= 10), len(random_trade_remaining)-1)
nodes_90_targeted = next((i for i, v in enumerate(targeted_trade_remaining) if v <= 10), len(targeted_trade_remaining)-1)

print(f"\n📊 RANDOM REMOVAL:")
print(f"   Nodes needed to disrupt 50% of trade: {nodes_50_random} ({(nodes_50_random/G.number_of_nodes()*100):.1f}% of network)")
print(f"   Nodes needed to disrupt 90% of trade: {nodes_90_random} ({(nodes_90_random/G.number_of_nodes()*100):.1f}% of network)")
print(f"   Trade remaining after 10 removals: {random_trade_remaining[10]:.2f}%")
print(f"   Trade remaining after 50 removals: {random_trade_remaining[50]:.2f}%")

print(f"\n📊 TARGETED REMOVAL (High Betweenness Centrality First):")
print(f"   Nodes needed to disrupt 50% of trade: {nodes_50_targeted} ({(nodes_50_targeted/G.number_of_nodes()*100):.1f}% of network)")
print(f"   Nodes needed to disrupt 90% of trade: {nodes_90_targeted} ({(nodes_90_targeted/G.number_of_nodes()*100):.1f}% of network)")
print(f"   Trade remaining after 10 removals: {targeted_trade_remaining[10]:.2f}%")
print(f"   Trade remaining after 50 removals: {targeted_trade_remaining[50]:.2f}%")

print(f"\n📊 VULNERABILITY ASSESSMENT:")
vulnerability_factor = (nodes_50_random - nodes_50_targeted) / nodes_50_random * 100 if nodes_50_random > 0 else 0
print(f"   Network is {vulnerability_factor:.1f}% MORE vulnerable to targeted attacks")
print(f"   Removing just {nodes_50_targeted} strategic nodes disrupts HALF of global oil trade!")

# Save top critical hubs to CSV
critical_hubs_df = hubs_df[hubs_df['country'].isin(targeted_removal_order[:50])]
critical_hubs_df.to_csv('critical_trade_nodes.csv', index=False)
print(f"\n✓ Saved top 50 critical trade hubs to 'critical_trade_nodes.csv'")

# Save robustness data
robustness_data = pd.DataFrame({
    'nodes_removed': random_nodes_removed,
    'random_trade_remaining_pct': random_trade_remaining,
    'targeted_trade_remaining_pct': targeted_trade_remaining
})
robustness_data.to_csv('network_robustness_data.csv', index=False)
print(f"✓ Saved robustness analysis data to 'network_robustness_data.csv'")

print("\n" + "="*90)
print("✓ NETWORK ROBUSTNESS TEST COMPLETE")
print("="*90)
print(f"\n✓ Visualizations saved:")
print(f"   - network_robustness_comparison.png (random removal)")
print(f"   - network_robustness_targeted.png (targeted removal)")
