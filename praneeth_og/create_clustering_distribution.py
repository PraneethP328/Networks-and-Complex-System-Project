#!/usr/bin/env python3
"""
Clustering Coefficient Distribution Visualization - Part 1
Creates histogram of local clustering coefficients with statistics
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

DATA_PATH = Path("/Users/praneethpabbathi/Desktop/My_NCS_Project/praneeth_ncs_project/praneeth_og")
VIZ_PATH = DATA_PATH / "visualizations"

# Load data
clustering_df = pd.read_csv(DATA_PATH / "Clustering_Coefficient_Results.csv")

# Create figure
fig, ax = plt.subplots(figsize=(14, 8))

# Histogram
ax.hist(clustering_df['Clustering_Coefficient'], bins=50, color='#2E86AB', alpha=0.7, edgecolor='black', linewidth=1.2)

# Add mean and median lines
mean_val = clustering_df['Clustering_Coefficient'].mean()
median_val = clustering_df['Clustering_Coefficient'].median()

ax.axvline(mean_val, color='#FF6B6B', linestyle='--', linewidth=3, label=f'Mean: {mean_val:.4f}')
ax.axvline(median_val, color='#4ECDC4', linestyle='--', linewidth=3, label=f'Median: {median_val:.4f}')

# Labels and title
ax.set_xlabel('Local Clustering Coefficient', fontsize=14, fontweight='bold')
ax.set_ylabel('Number of Ports', fontsize=14, fontweight='bold')
ax.set_title('Distribution of Local Clustering Coefficients\nMaritime Trade Network - Part 1', fontsize=16, fontweight='bold')
ax.legend(fontsize=12, loc='upper left')
ax.grid(alpha=0.3)

# Add statistics box
stats_text = f"""Statistics:
Mean: {mean_val:.4f}
Median: {median_val:.4f}
Std Dev: {clustering_df['Clustering_Coefficient'].std():.4f}
Min: {clustering_df['Clustering_Coefficient'].min():.4f}
Max: {clustering_df['Clustering_Coefficient'].max():.4f}"""

ax.text(0.98, 0.97, stats_text, transform=ax.transAxes, fontsize=11,
        verticalalignment='top', horizontalalignment='right', fontfamily='monospace',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8, edgecolor='black'))

plt.tight_layout()
output_path = VIZ_PATH / "Clustering_Distribution.png"
plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
print(f"✓ Saved: {output_path}")
plt.close()
