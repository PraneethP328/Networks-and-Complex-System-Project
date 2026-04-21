#!/usr/bin/env python3
"""
Actual vs Random Network Comparison Visualization - Part 1
Compares clustering coefficients between actual and random networks
"""

import pandas as pd
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
from pathlib import Path

DATA_PATH = Path("/Users/praneethpabbathi/Desktop/My_NCS_Project/praneeth_ncs_project/praneeth_og")
VIZ_PATH = DATA_PATH / "visualizations"
GRAPHML_PATH = DATA_PATH / "Maritime_Network_Phase1.graphml"

# Load network
G = nx.read_graphml(GRAPHML_PATH)
G_undirected = G.to_undirected()
largest_cc = max(nx.connected_components(G_undirected), key=len)
G_analysis = G_undirected.subgraph(largest_cc).copy()

# Load clustering data
clustering_df = pd.read_csv(DATA_PATH / "Clustering_Coefficient_Results.csv")

# Calculate metrics
global_clustering = nx.transitivity(G_analysis)
actual_avg_local_clustering = clustering_df['Clustering_Coefficient'].mean()

# Generate random networks
num_nodes = G_analysis.number_of_nodes()
num_edges = G_analysis.number_of_edges()
p = 2 * num_edges / (num_nodes * (num_nodes - 1))

random_clustering_coeff = []
random_avg_clustering = []

for i in range(10):
    G_random = nx.erdos_renyi_graph(num_nodes, p, seed=42+i)
    rand_transit = nx.transitivity(G_random)
    random_clustering_coeff.append(rand_transit)
    rand_local = nx.clustering(G_random)
    random_avg_clustering.append(np.mean(list(rand_local.values())))

random_avg_global = np.mean(random_clustering_coeff)
random_avg_local = np.mean(random_avg_clustering)
random_std_global = np.std(random_clustering_coeff)
random_std_local = np.std(random_avg_clustering)

ratio_global = global_clustering / random_avg_global if random_avg_global > 0 else 0
ratio_local = actual_avg_local_clustering / random_avg_local if random_avg_local > 0 else 0

# Create figure
fig, ax = plt.subplots(figsize=(14, 8))

categories = ['Global Clustering\nCoefficient', 'Average Local\nClustering Coefficient']
actual_values = [global_clustering, actual_avg_local_clustering]
random_values = [random_avg_global, random_avg_local]
random_errors = [random_std_global, random_std_local]

x_pos = np.arange(len(categories))
width = 0.35

bars1 = ax.bar(x_pos - width/2, actual_values, width, label='Actual Maritime Network', 
               color='#2E86AB', alpha=0.8, edgecolor='black', linewidth=1.5)
bars2 = ax.bar(x_pos + width/2, random_values, width, label='Random Network (Mean)', 
               color='#F97316', alpha=0.8, edgecolor='black', linewidth=1.5)
ax.errorbar(x_pos + width/2, random_values, yerr=random_errors, fmt='none', 
            ecolor='black', capsize=8, capthick=2, linewidth=2)

ax.set_ylabel('Clustering Coefficient', fontsize=14, fontweight='bold')
ax.set_title('Actual vs Random Network Comparison\nMaritime Trade Network - Part 1', fontsize=16, fontweight='bold')
ax.set_xticks(x_pos)
ax.set_xticklabels(categories, fontsize=12, fontweight='bold')
ax.legend(fontsize=12, loc='upper left')
ax.grid(alpha=0.3, axis='y')

# Add ratio annotations
ax.text(0, max(actual_values[0], random_values[0]) * 1.15, f'{ratio_global:.2f}x', 
        ha='center', fontsize=13, fontweight='bold', color='green',
        bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7))
ax.text(1, max(actual_values[1], random_values[1]) * 1.15, f'{ratio_local:.2f}x',
        ha='center', fontsize=13, fontweight='bold', color='green',
        bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7))

# Add interpretation
interpretation = (f"Maritime network shows {ratio_global:.1f}x MORE clustering than random networks.\n"
                 f"This indicates STRONG geographic/regional patterns in port connectivity.")
ax.text(0.5, 0.02, interpretation, transform=ax.transAxes, fontsize=11,
        ha='center', va='bottom', fontweight='bold',
        bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7, edgecolor='black', linewidth=2))

plt.tight_layout()
output_path = VIZ_PATH / "Clustering_vs_Random.png"
plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
print(f"✓ Saved: {output_path}")
plt.close()
