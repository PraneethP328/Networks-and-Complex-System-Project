#!/usr/bin/env python3
"""
Comprehensive Port Coordinates Database Builder
Generates expanded port coordinates with fuzzy matching
"""

import pandas as pd
from pathlib import Path

data_path = Path("/Users/praneethpabbathi/Desktop/My_NCS_Project/praneeth_ncs_project/praneeth_og")

# Load communities
communities_df = pd.read_csv(data_path / "Port_Community_Assignments.csv")
ports_list = communities_df['Port'].unique()

print(f"Total unique ports: {len(ports_list)}")
print(f"\nSample ports:\n")
for i, port in enumerate(sorted(ports_list)[:30]):
    print(f"  {port}")

# Save to file for reference
with open(data_path / "unique_ports.txt", "w") as f:
    for port in sorted(ports_list):
        f.write(f"{port}\n")

print(f"\n✓ Saved to: unique_ports.txt")
