import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Load the impact data from all three chokepoint analyses
print("Loading chokepoint impact data...")

# Load Hormuz data
hormuz_data = pd.read_csv('hormuz_impact_detailed.csv')
hormuz_trade = hormuz_data['lost_value'].sum()
hormuz_pct = (hormuz_trade / 14.72e12) * 100  # Total global trade

# Load Malacca data
malacca_data = pd.read_csv('malacca_impact_detailed.csv')
malacca_trade = malacca_data['lost_value'].sum()
malacca_pct = (malacca_trade / 14.72e12) * 100

# Load Turkish Straits data
turkish_straits_data = pd.read_csv('turkish_straits_impact_detailed.csv')
turkish_straits_trade = turkish_straits_data['lost_value'].sum()
turkish_straits_pct = (turkish_straits_trade / 14.72e12) * 100

print(f"✓ Data loaded successfully")

# Create comparison visualization
fig, axes = plt.subplots(1, 2, figsize=(16, 7))

# Plot 1: Absolute Trade Value Lost (Trillions USD)
chokepoints = ['Hormuz Strait', 'Malacca Strait', 'Turkish Straits']
trade_lost_trillions = [
    hormuz_trade / 1e12,
    malacca_trade / 1e12,
    turkish_straits_trade / 1e12
]

ax1 = axes[0]
colors1 = ['#e74c3c', '#3498db', '#16a085']
bars1 = ax1.bar(chokepoints, trade_lost_trillions, color=colors1, alpha=0.8, edgecolor='black', linewidth=2)
ax1.set_ylabel('Trade Value Lost (Trillion USD)', fontsize=12, fontweight='bold')
ax1.set_title('GLOBAL CHOKEPOINT COMPARISON: ABSOLUTE TRADE DISRUPTION\nCritical Trade Routes Impact Analysis', 
              fontsize=13, fontweight='bold', pad=15)
ax1.grid(axis='y', alpha=0.3)
ax1.set_ylim([0, max(trade_lost_trillions) * 1.15])

# Add value labels on bars
for bar, value in zip(bars1, trade_lost_trillions):
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height,
             f'${value:.3f}T',
             ha='center', va='bottom', fontsize=11, fontweight='bold')

# Plot 2: Percentage of Global Trade
trade_lost_pct = [hormuz_pct, malacca_pct, turkish_straits_pct]

ax2 = axes[1]
bars2 = ax2.bar(chokepoints, trade_lost_pct, color=colors1, alpha=0.8, edgecolor='black', linewidth=2)
ax2.set_ylabel('Percentage of Global Trade (%)', fontsize=12, fontweight='bold')
ax2.set_title('GLOBAL CHOKEPOINT COMPARISON: RELATIVE IMPACT\n% of Total Global Trade at Risk', 
              fontsize=13, fontweight='bold', pad=15)
ax2.grid(axis='y', alpha=0.3)
ax2.set_ylim([0, max(trade_lost_pct) * 1.15])

# Add value labels on bars
for bar, value in zip(bars2, trade_lost_pct):
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height,
             f'{value:.1f}%',
             ha='center', va='bottom', fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig('visualizations/chokepoint_impact_comparison.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"\n" + "="*90)
print("CHOKEPOINT IMPACT COMPARISON - GLOBAL TRADE")
print("="*90)

print(f"\n{'Chokepoint':<25} {'Trade Lost (USD)':<30} {'Trade Lost (Trillions)':<25} {'% of Global Trade':<20}")
print("-" * 100)

print(f"{'Hormuz Strait':<25} ${hormuz_trade:>27,.0f} ${hormuz_trade/1e12:>22.3f}T {hormuz_pct:>17.1f}%")
print(f"{'Malacca Strait':<25} ${malacca_trade:>27,.0f} ${malacca_trade/1e12:>22.3f}T {malacca_pct:>17.1f}%")
print(f"{'Turkish Straits':<25} ${turkish_straits_trade:>27,.0f} ${turkish_straits_trade/1e12:>22.3f}T {turkish_straits_pct:>17.1f}%")
print("-" * 100)

total_at_risk = hormuz_trade + malacca_trade + turkish_straits_trade
total_pct = (total_at_risk / 14.72e12) * 100
print(f"{'TOTAL AT RISK':<25} ${total_at_risk:>27,.0f} ${total_at_risk/1e12:>22.3f}T {total_pct:>17.1f}%")

print(f"\n" + "="*90)
print("KEY INSIGHTS")
print("="*90)

# Find which is most critical
most_critical = chokepoints[trade_lost_trillions.index(max(trade_lost_trillions))]
most_critical_value = max(trade_lost_trillions)
most_critical_pct = max(trade_lost_pct)

print(f"\n🔴 MOST CRITICAL CHOKEPOINT: {most_critical}")
print(f"   Trade at risk: ${most_critical_value:.3f} Trillion USD ({most_critical_pct:.1f}% of global trade)")

print(f"\n📊 COMBINED CHOKEPOINT RISK:")
print(f"   Total trade at risk from all 3 chokepoints: ${total_at_risk/1e12:.3f} Trillion USD")
print(f"   Percentage of global trade: {total_pct:.1f}%")

print(f"\n⚠️ STRATEGIC IMPLICATIONS:")
print(f"   If ANY ONE chokepoint is closed: {most_critical_pct:.1f}% of global trade disrupted")
print(f"   Turkish Straits handles ${turkish_straits_trade/1e12:.3f}T of trade (Europe-Black Sea corridor)")
print(f"   Malacca handles {malacca_pct:.1f}% of global trade (affects SE Asia & China)")
print(f"   Hormuz handles {hormuz_pct:.1f}% of global trade (affects Middle East & Asia)")

print(f"\n✓ Visualization saved to 'visualizations/chokepoint_impact_comparison.png'")
print(f"\n" + "="*90)
print("✓ CHOKEPOINT COMPARISON ANALYSIS COMPLETE")
print("="*90)
