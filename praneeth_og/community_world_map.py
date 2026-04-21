#!/usr/bin/env python3
"""
Maritime Shipping Network - Community World Map Visualization
Creates a world map showing weighted Louvain communities
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

print("=" * 80)
print("MARITIME SHIPPING NETWORK - COMMUNITY WORLD MAP")
print("=" * 80)

# ============================================================================
# SECTION 1: Load Community Data
# ============================================================================
data_path = Path("/Users/praneethpabbathi/Desktop/My_NCS_Project/praneeth_ncs_project/praneeth_og")

# Try loading Weighted_Communities_Louvain first, fall back to Port_Community_Assignments
community_file = None
if (data_path / "Weighted_Communities_Louvain.csv").exists():
    community_file = data_path / "Weighted_Communities_Louvain.csv"
    print("\n✓ Using: Weighted_Communities_Louvain.csv")
elif (data_path / "Port_Community_Assignments.csv").exists():
    community_file = data_path / "Port_Community_Assignments.csv"
    print("\n✓ Using: Port_Community_Assignments.csv")
else:
    print("❌ ERROR: No community file found!")
    exit(1)

communities_df = pd.read_csv(community_file)

print(f"Communities data loaded: {len(communities_df)} ports")
print(f"Community 0: {(communities_df['Community'] == 0).sum()} ports")
print(f"Community 1: {(communities_df['Community'] == 1).sum()} ports")
print(f"\nSample data:")
print(communities_df.head(10))

# ============================================================================
# SECTION 2: Comprehensive Port Coordinates Database
# ============================================================================
print("\n" + "=" * 80)
print("LOADING PORT COORDINATES DATABASE")
print("=" * 80)

port_coordinates = {
    # CHINA
    "China, Shanghai": (31.2304, 121.4737),
    "China, Ningbo": (29.8683, 121.5440),
    "China, Qingdao": (36.0671, 120.3826),
    "China, Xiamen": (24.4798, 118.0894),
    "China, Yantian": (37.5270, 121.9542),
    "China, Shekou": (22.4753, 113.8137),
    "China, Hong Kong SAR, Hong Kong": (22.3193, 114.1694),
    "China, Hong Kong": (22.3193, 114.1694),
    "China, Nansha": (22.7316, 113.5897),
    "China, Shenzhen": (22.5431, 114.0579),
    "China, Dalian": (38.9140, 121.6147),
    "China, Tianjin": (39.1434, 117.6010),
    "China, Xingang": (39.0030, 117.7380),
    "China, Weihai": (37.5100, 121.9667),
    "China, Taicang": (31.5896, 121.1991),
    "China, Jiangyin": (32.1584, 120.2894),
    "China, Taiwan Province of, Kaohsiung": (22.6042, 120.2905),
    "China, Kaohsiung": (22.6042, 120.2905),
    "China, Taiwan": (23.6978, 120.9605),
    
    # SINGAPORE & MALAYSIA
    "Singapore, Singapore": (1.3521, 103.8198),
    "Malaysia, Port Klang": (3.0184, 101.5225),
    "Malaysia, Tanjung Pelepas": (1.3256, 103.3201),
    "Malaysia, Kuching": (1.5241, 110.3592),
    "Malaysia, Penang": (5.3117, 100.3288),
    
    # SOUTHEAST ASIA
    "Thailand, Bangkok": (13.7563, 100.5018),
    "Thailand, Laem Chabang": (13.1043, 100.8865),
    "Viet Nam, Ho Chi Minh City": (10.7769, 106.6869),
    "Vietnam, Ho Chi Minh City": (10.7769, 106.6869),
    "Vietnam, Hai Phong": (20.8479, 106.6847),
    "Myanmar, Yangon": (16.8661, 96.1951),
    "Cambodia, Sihanoukville": (10.6280, 103.6297),
    "Indonesia, Jakarta": (-6.2088, 106.8456),
    "Indonesia, Surabaya": (-7.2575, 112.7521),
    "Indonesia, Balikpapan": (-1.2769, 116.8289),
    "Philippines, Manila": (14.5995, 120.9842),
    "Philippines, Cebu": (10.3157, 123.8854),
    
    # SOUTH ASIA
    "India, Jawaharlal Nehru Port": (19.0176, 72.9662),
    "India, Chennai": (13.1939, 80.2822),
    "India, Kolkata": (22.5726, 88.3639),
    "India, Cochin": (9.9312, 76.2673),
    "Pakistan, Karachi": (24.8607, 66.9910),
    "Sri Lanka, Colombo": (6.9271, 80.7780),
    "Bangladesh, Chittagong": (22.2671, 91.8028),
    
    # JAPAN & KOREA
    "Japan, Tokyo": (35.6762, 139.6503),
    "Japan, Yokohama": (35.4437, 139.6380),
    "Japan, Kobe": (34.6901, 135.1955),
    "Japan, Nagoya": (35.1815, 136.8863),
    "Japan, Osaka": (34.6937, 135.5023),
    "Japan, Shimizu": (35.1235, 138.4993),
    "Republic of Korea, Pusan": (35.0973, 129.0331),
    "Republic of Korea, Inchon": (37.2753, 126.6244),
    "Republic of Korea, Kwangyang (Gwangyang)": (34.9315, 127.6128),
    "Republic of Korea, Gunsan (Kunsan)": (35.9859, 126.5669),
    "Republic of Korea, Mokpo": (34.8134, 126.3919),
    "Republic of Korea, Pyeongaek": (36.9965, 126.6456),
    "Republic of Korea, Donghae": (37.5328, 129.1187),
    
    # MIDDLE EAST
    "Saudi Arabia, Jeddah": (21.5433, 39.1727),
    "Saudi Arabia, Yanbu": (24.1213, 38.0678),
    "Saudi Arabia, Ras Tanura": (26.6409, 50.0383),
    "United Arab Emirates, Dubai": (25.2048, 55.2708),
    "United Arab Emirates, Jebel Ali": (25.0044, 55.0177),
    "United Arab Emirates, Port Rashid": (25.2657, 55.3093),
    "Qatar, Doha": (25.2854, 51.5310),
    "Qatar, Mesaieed": (24.9667, 51.3500),
    "Kuwait, Shuwaikh": (29.3765, 47.7721),
    "Iran, Bandar Abbas": (27.1834, 56.2808),
    "Iraq, Umm Qasr": (30.0292, 47.9112),
    "Oman, Salalah": (17.0151, 54.0924),
    "Oman, Muscat": (23.6100, 58.5400),
    "Israel, Haifa": (32.8267, 34.9898),
    "Lebanon, Beirut": (33.3128, 35.4783),
    
    # EGYPT & SUEZ
    "Egypt, Suez": (29.9668, 32.5498),
    "Egypt, Port Said": (31.2629, 32.2958),
    "Egypt, Alexandria": (31.1975, 29.9027),
    
    # EUROPE - NETHERLANDS, BELGIUM, FRANCE
    "Netherlands (Kingdom of the), Rotterdam": (51.9225, 4.2792),
    "Netherlands, Rotterdam": (51.9225, 4.2792),
    "Netherlands, Amsterdam": (52.3676, 4.9041),
    "Belgium, Antwerp": (51.2194, 4.4024),
    "Belgium, Zeebrugge": (51.3516, 3.1957),
    "France, Le Havre": (49.5432, 0.1076),
    "France, Marseille": (43.2965, 5.3698),
    "France, Dunkerque": (51.0372, 2.3794),
    
    # EUROPE - GERMANY, SCANDINAVIA
    "Germany, Bremerhaven": (53.5395, 8.5701),
    "Germany, Hamburg": (53.5511, 9.9037),
    "Germany, Wilhelmshaven": (53.5196, 8.1083),
    "Sweden, Gothenburg": (57.7089, 11.9746),
    "Sweden, Stockholm": (59.3293, 18.0686),
    "Denmark, Aarhus": (56.1629, 10.2039),
    "Poland, Gdansk": (54.3520, 18.6466),
    "Poland, Szczecin": (53.7267, 14.5547),
    
    # EUROPE - UK, IBERIA, MEDITERRANEAN
    "United Kingdom, London": (51.5074, -0.1278),
    "United Kingdom, Southampton": (50.8971, -1.4012),
    "United Kingdom, Liverpool": (53.4084, -2.9916),
    "Spain, Algeciras": (36.1699, -5.4340),
    "Spain, Barcelona": (41.3851, 2.1734),
    "Spain, Valencia": (39.4699, -0.3763),
    "Spain, Tarragona": (41.1900, 1.2600),
    "Portugal, Lisbon": (38.7223, -9.1393),
    "Portugal, Leixoes": (41.1868, -8.7116),
    "Italy, Genoa": (44.4056, 8.9463),
    "Italy, Venice": (45.4408, 12.5679),
    "Italy, Gioia Tauro": (38.3919, 15.6396),
    "Italy, Taranto": (40.4669, 17.2669),
    "Greece, Piraeus": (37.9338, 23.6435),
    "Greece, Thessaloniki": (40.6401, 22.9444),
    "Croatia, Rijeka": (45.3271, 14.4398),
    "Ukraine, Odesa": (46.4858, 30.7326),
    "Russia, St. Petersburg": (59.9311, 30.3609),
    "Russia, Novorossiysk": (44.7238, 37.7692),
    "Russia, Vladivostok": (43.1332, 131.9113),
    
    # ATLANTIC - AFRICA
    "Morocco, Casablanca": (33.5731, -7.5898),
    "Morocco, Tanger Med": (35.9656, -5.3485),
    "Morocco, Tangier": (35.7595, -5.8340),
    "Nigeria, Lagos": (6.5244, 3.3857),
    "Ghana, Tema": (5.6324, -0.0084),
    "Ivory Coast, Abidjan": (5.5471, -4.0165),
    "Senegal, Dakar": (14.6928, -17.0551),
    "Angola, Luanda": (-8.8383, 13.2344),
    "South Africa, Cape Town": (-33.9249, 18.4241),
    "South Africa, Durban": (-29.8587, 31.0218),
    "South Africa, Richards Bay": (-28.7862, 32.0834),
    "Kenya, Mombasa": (-4.0435, 39.6682),
    "Mauritius, Port Louis": (-20.1609, 57.5012),
    "Madagascar, Toliara": (-23.3829, 43.6671),
    
    # AMERICAS - NORTH AMERICA
    "United States of America, New York": (40.7128, -74.0060),
    "United States of America, New York/New Jersey": (40.7128, -74.0060),
    "United States of America, Los Angeles": (33.7490, -118.1937),
    "United States of America, Long Beach": (33.7534, -118.2097),
    "United States of America, Houston": (29.7604, -95.3698),
    "United States of America, Savannah": (32.0809, -81.0912),
    "United States of America, Norfolk": (36.8507, -76.2859),
    "United States of America, Seattle": (47.6062, -122.3321),
    "United States of America, Oakland": (37.7213, -122.2726),
    "United States, New York": (40.7128, -74.0060),
    "United States, Los Angeles": (33.7490, -118.1937),
    "United States, Houston": (29.7604, -95.3698),
    "United States, Savannah": (32.0809, -81.0912),
    "Canada, Vancouver": (49.2827, -123.1207),
    "Canada, Montreal": (45.5017, -73.5673),
    "Canada, Halifax": (44.6426, -63.2181),
    "Mexico, Lazaro Cardenas": (17.9667, -102.2000),
    "Mexico, Mexico City": (19.4326, -99.1332),
    "Panama, Balboa": (8.9588, -79.5269),
    "Panama, Colon": (9.3522, -79.9289),
    
    # AMERICAS - CARIBBEAN & CENTRAL AMERICA
    "Jamaica, Kingston": (17.9994, -76.8023),
    "Bahamas, Nassau": (25.0343, -77.3963),
    "Trinidad and Tobago, Port of Spain": (10.6918, -61.2225),
    "Colombia, Cartagena": (10.3906, -75.5140),
    "Costa Rica, Puerto Limon": (10.0025, -83.0331),
    
    # AMERICAS - SOUTH AMERICA
    "Brazil, Santos": (-23.9645, -46.3334),
    "Brazil, Rio de Janeiro": (-22.9068, -43.1729),
    "Brazil, Salvador": (-12.9789, -38.5109),
    "Brazil, Paranagua": (-25.5159, -48.5925),
    "Peru, Callao": (-12.0464, -77.1528),
    "Chile, San Antonio": (-33.5950, -71.6170),
    "Chile, Valparaiso": (-33.0457, -71.6194),
    "Argentina, Buenos Aires": (-34.6037, -58.3816),
    "Venezuela, La Guaira": (10.6031, -66.9414),
    "Uruguay, Montevideo": (-34.9011, -56.1645),
    
    # AUSTRALIA & NEW ZEALAND
    "Australia, Sydney": (-33.8688, 151.2093),
    "Australia, Melbourne": (-37.8136, 144.9631),
    "Australia, Port Hedland": (-20.3158, 118.5729),
    "Australia, Brisbane": (-27.4698, 153.0251),
    "Australia, Fremantle": (-32.0503, 115.7459),
    "New Zealand, Auckland": (-37.0082, 174.7850),
    "New Zealand, Port Chalmers": (-45.8821, 170.5533),
    "Papua New Guinea, Port Moresby": (-9.4438, 147.1803),
}

print(f"✓ Port coordinates database loaded: {len(port_coordinates)} ports")

# ============================================================================
# SECTION 3: Smart Port Coordinate Matching
# ============================================================================
print("\n" + "=" * 80)
print("MATCHING PORTS TO COORDINATES")
print("=" * 80)

def find_port_coordinates(port_name, coords_dict):
    """
    Flexible port name matching to handle variations
    """
    # Exact match first
    if port_name in coords_dict:
        return coords_dict[port_name]
    
    # Normalize: handle common variations
    port_lower = port_name.lower().strip()
    
    # Try to match by country and partial city name
    if ',' in port_name:
        parts = port_name.split(',')
        country = parts[0].strip()
        city = parts[1].strip() if len(parts) > 1 else ""
        
        # Look for keys that match country and contain city keywords
        for key, coord in coords_dict.items():
            key_lower = key.lower()
            if country.lower() in key_lower:
                # Check if city keywords match
                city_tokens = city.lower().split()
                if any(token in key_lower for token in city_tokens if len(token) > 2):
                    return coord
    
    # Try substring matching
    for key, coord in coords_dict.items():
        if key_lower in port_name.lower() or port_name.lower() in key.lower():
            return coord
    
    return None

# Apply matching
communities_df['coordinates'] = communities_df['Port'].apply(
    lambda port: find_port_coordinates(port, port_coordinates)
)

# Check results
ports_with_coords = communities_df[communities_df['coordinates'].notna()]
ports_missing = communities_df[communities_df['coordinates'].isna()]

print(f"\n📍 Port Coordinate Coverage:")
print(f"Ports with coordinates: {len(ports_with_coords)}/{len(communities_df)} ({len(ports_with_coords)/len(communities_df)*100:.1f}%)")
print(f"Ports missing coordinates: {len(ports_missing)}")

if len(ports_missing) > 0:
    print(f"\nMissing ports (first 20):")
    for idx, port in enumerate(ports_missing['Port'].head(20), 1):
        print(f"  {idx}. {port}")

# Show community distribution with coordinates
print(f"\n📊 Community Distribution with Coordinates:")
for comm in sorted(communities_df['Community'].unique()):
    total = (communities_df['Community'] == comm).sum()
    with_coords = len(communities_df[(communities_df['Community'] == comm) & (communities_df['coordinates'].notna())])
    pct = (with_coords/total*100) if total > 0 else 0
    print(f"Community {comm}: {with_coords}/{total} ports ({pct:.1f}%)")

# ============================================================================
# SECTION 4: Create World Map Visualization
# ============================================================================
print("\n" + "=" * 80)
print("CREATING WORLD MAP VISUALIZATION")
print("=" * 80)

# Filter ports with coordinates
ports_with_coords_filtered = ports_with_coords.dropna(subset=['coordinates'])

# Create color mapping for communities
colors_map = {
    0: '#3498DB',  # Blue for Community 0 (Asian cluster)
    1: '#E74C3C'   # Red for Community 1 (European cluster)
}

print(f"\nGenerating map with {len(ports_with_coords_filtered)} ports...")

# Create world map using Cartopy
fig = plt.figure(figsize=(24, 16))
ax = plt.axes(projection=ccrs.PlateCarree())
ax.set_global()

# Add map features
ax.add_feature(cfeature.COASTLINE, linewidth=0.7, edgecolor='black')
ax.add_feature(cfeature.BORDERS, linestyle=':', linewidth=0.5, edgecolor='gray')
ax.add_feature(cfeature.LAND, facecolor='#F5F5F0', edgecolor='lightgray')
ax.add_feature(cfeature.OCEAN, facecolor='#E8F4F8')
ax.gridlines(draw_labels=False, linestyle='--', alpha=0.15, color='gray')

# Plot ports colored by community
print("Plotting ports by community...")
for idx, row in ports_with_coords_filtered.iterrows():
    lat, lon = row['coordinates']
    community = int(row['Community'])
    
    # Use Community column for sizing if available, otherwise use uniform size
    if 'Weighted_Degree' in row.index:
        weighted_degree = row['Weighted_Degree']
        max_degree = ports_with_coords_filtered['Weighted_Degree'].max()
        node_size = 50 + (weighted_degree / max_degree) * 300
    else:
        node_size = 100
    
    color = colors_map[community]
    
    ax.scatter(lon, lat, s=node_size, c=[color], alpha=0.7,
              edgecolors='black', linewidth=0.8, zorder=2,
              transform=ccrs.PlateCarree())

# Add title and legend
ax.set_title('Maritime Port Communities - Global Distribution\n(Marker size represents port importance)', 
             fontsize=18, fontweight='bold', pad=20)

# Create legend with community info
comm_0_count = (ports_with_coords_filtered['Community'] == 0).sum()
comm_1_count = (ports_with_coords_filtered['Community'] == 1).sum()
legend_text = f"Community 0 (Blue): {comm_0_count} ports\nCommunity 1 (Red): {comm_1_count} ports\nTotal: {len(ports_with_coords_filtered)} ports"

ax.text(0.02, 0.02, legend_text, transform=ax.transAxes,
        fontsize=12, verticalalignment='bottom', horizontalalignment='left',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.95, edgecolor='black'))

plt.tight_layout()

# Save the map
world_map_path = data_path / "Community_Detection_World_Map.png"
plt.savefig(world_map_path, dpi=300, bbox_inches='tight', facecolor='white')
print(f"\n✓ World map saved to: {world_map_path}")
print(f"✓ File size: {world_map_path.stat().st_size / 1024 / 1024:.2f} MB")

# ============================================================================
# SECTION 5: Generate Top Hub Ports per Community
# ============================================================================
print("\n" + "=" * 80)
print("IDENTIFYING TOP HUB PORTS PER COMMUNITY")
print("=" * 80)

# Get top 3 ports per community based on degree or availability
top_hubs = []

for comm in sorted(communities_df['Community'].unique()):
    comm_df = communities_df[communities_df['Community'] == comm]
    
    # Try to sort by degree if available, otherwise by frequency of appearance
    if 'Weighted_Degree' in comm_df.columns:
        top_3 = comm_df.nlargest(3, 'Weighted_Degree')
    else:
        # Just take first 3
        top_3 = comm_df.head(3)
    
    for rank, (idx, port_row) in enumerate(top_3.iterrows(), 1):
        top_hubs.append({
            'Community': comm,
            'Rank': rank,
            'Port': port_row['Port']
        })
    
    print(f"\nCommunity {comm} - Top 3 Hubs:")
    for rank, (idx, port_row) in enumerate(top_3.iterrows(), 1):
        print(f"  {rank}. {port_row['Port']}")

# Save top hubs
top_hubs_df = pd.DataFrame(top_hubs)
top_hubs_path = data_path / "Top_Hub_Ports_Per_Community.csv"
top_hubs_df.to_csv(top_hubs_path, index=False)
print(f"\n✓ Top hubs saved to: {top_hubs_path}")

# ============================================================================
# SECTION 6: Save Summary Statistics
# ============================================================================
print("\n" + "=" * 80)
print("SAVING SUMMARY STATISTICS")
print("=" * 80)

summary_stats = {
    'Total Ports': len(communities_df),
    'Ports with Coordinates': len(ports_with_coords),
    'Ports Missing Coordinates': len(ports_missing),
    'Coverage Percentage': f"{len(ports_with_coords)/len(communities_df)*100:.1f}%",
    'Community 0 Ports': (communities_df['Community'] == 0).sum(),
    'Community 1 Ports': (communities_df['Community'] == 1).sum(),
}

print("\n📊 Summary Statistics:")
for key, value in summary_stats.items():
    print(f"  {key}: {value}")

# Save communities with coordinates to CSV
communities_export = communities_df[communities_df['coordinates'].notna()].copy()
communities_export['latitude'] = communities_export['coordinates'].apply(lambda x: x[0] if x else None)
communities_export['longitude'] = communities_export['coordinates'].apply(lambda x: x[1] if x else None)
communities_export = communities_export.drop('coordinates', axis=1)

export_path = data_path / "Communities_With_Coordinates.csv"
communities_export.to_csv(export_path, index=False)
print(f"\n✓ Communities with coordinates saved to: {export_path}")

print("\n" + "=" * 80)
print("✓ ALL PROCESSES COMPLETED SUCCESSFULLY!")
print("=" * 80)
