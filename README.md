# Global Maritime Trade Network Analysis

A comprehensive study of the global maritime trade network using Complex Systems and Network Science methodologies.

## 📊 Project Overview

This project analyzes the global maritime trade network through multiple phases:

- **Phase 1**: Network foundation and centrality analysis
- **Phase 2**: Trade disruption impact analysis for critical chokepoints

## 🌐 Live Deployment

View the interactive analysis: [https://PraneethP328.github.io/Networks-and-Complex-System-Project/](https://PraneethP328.github.io/Networks-and-Complex-System-Project/)

## 📁 Repository Structure

```
.
├── index.html                    # Main interactive webpage
├── phase2/                       # Phase 2 analysis - Trade disruption data
│   ├── TradeData_4_15_2026_16_5_4.csv    # Trade volume data (40MB+)
│   ├── trade_network.graphml     # NetworkX graph in GraphML format
│   ├── visualizations/           # Analysis visualizations (publication-quality PNG)
│   │   ├── hormuz_closure_impact.png
│   │   ├── malacca_closure_impact.png
│   │   ├── turkish_straits_closure_impact.png
│   │   ├── chokepoint_impact_comparison.png
│   │   ├── network_robustness_comparison.png
│   │   └── [more visualizations]
│   └── [analysis scripts & CSVs]
├── praneeth_og/                  # Phase 1 analysis outputs
│   ├── Phase1_*.ipynb            # Jupyter notebooks
│   ├── visualizations/           # Phase 1 analysis charts
│   └── [centrality & community detection data]
└── README.md                     # This file
```

## 🔍 Key Analyses

### Phase 1: Network Foundation
- **944** maritime ports analyzed
- **40,266** trade routes mapped
- Network centrality metrics (Eigenvector, Betweenness, Closeness)
- Degree distribution analysis
- Community detection (modularity-based)
- Network clustering and robustness

### Phase 2: Trade Disruption Impact
- **Strait of Hormuz**: $0.853T annual trade
- **Strait of Malacca**: $0.691T annual trade
- **Turkish Straits**: $0.180T annual trade
- **Total World Trade at Risk**: $1.724T (5.75% of global trade)

## 📊 Visualizations

All visualizations are publication-quality (300 DPI PNG format):

- Maritime network topology maps
- Centrality analysis heatmaps
- Degree distribution curves (normal, log-binned, CCDF)
- Community detection world maps
- Trade disruption impact charts
- Network robustness analysis
- Chokepoint impact comparison

## 🛠️ Technologies Used

- **Python 3.x** - Data processing and analysis
- **NetworkX** - Graph/network analysis
- **Pandas** - Data manipulation
- **Matplotlib** - Visualization
- **Shapely** - Geometric calculations
- **GraphML** - Network format

## 📝 Methodology

### Data Sources
1. **PLSCI** (Port Liner Shipping Connectivity Index) - Individual port connectivity
2. **LSBCI** (Liner Shipping Bilateral Connectivity Index) - Bilateral relationships
3. **Edge Weights** - Geometric mean of PLSCI × LSBCI

### Network Metrics
- **Weighted Centrality** - Accounts for actual trade volumes
- **Community Detection** - Modularity optimization
- **Degree Distribution** - Power-law analysis
- **Clustering Coefficient** - Local connectivity patterns

### Trade Impact Analysis
- Route disruption using searoute library validation
- Import/export impact quantification
- Global trade percentage calculations

## 🎓 Key Findings

1. **Network Structure**: Maritime trade follows power-law degree distribution, indicating scale-free network topology
2. **Critical Hubs**: Asian ports dominate global connectivity (Singapore, Shanghai, Hong Kong)
3. **Chokepoint Vulnerability**: Three major straits account for ~5.75% of global maritime trade
4. **Network Resilience**: Strategic chokepoints create significant systemic risk

## 📚 Phase 1 Analysis Files

- `Phase1_Centrality_Analysis.ipynb` - Weighted centrality metrics
- `Phase1_Degree_Distribution_Analysis.ipynb` - Degree analysis & power-law
- `Phase1_Modularity_Community_Detection.ipynb` - Community structure
- `Phase1_Preprocessing.ipynb` - Data preparation

## 🔗 External Resources

- NetworkX Documentation: https://networkx.org/
- Shapely Geometry: https://shapely.readthedocs.io/
- Maritime Data Sources: UNCTAD, World Bank Shipping Statistics

## 👤 Author

Praneeth Pabbathi

## 📄 License

This project is part of a Networks and Complex Systems coursework assignment.

---

**Last Updated**: April 21, 2025
**Repository**: https://github.com/PraneethP328/Networks-and-Complex-System-Project
