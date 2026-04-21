import numpy as np
import matplotlib.pyplot as plt
import networkx as nx
from pathlib import Path
from scipy.stats import poisson, lognorm
import scipy.stats as stats
import warnings
warnings.filterwarnings('ignore')

# Set up paths
data_path = Path("/Users/praneethpabbathi/Desktop/My_NCS_Project/praneeth_ncs_project/praneeth_og")
graphml_path = data_path / "Maritime_Network_Phase1.graphml"

print("Loading maritime network...")
G = nx.read_graphml(graphml_path)

if G.is_directed():
    G = G.to_undirected()

# Get degree sequence
real_degrees = np.array([d for _, d in G.degree()])
real_degrees = real_degrees[real_degrees > 0]

print("Computing power-law parameters...")

# ================================
# Power Law (MLE + KS)
# ================================

def estimate_gamma(data, k_min):
    data = data[data >= k_min]
    n = len(data)
    return 1 + n / np.sum(np.log(data / (k_min - 0.5)))

def ks_powerlaw(data, k_min, gamma):
    data = np.sort(data[data >= k_min])
    n = len(data)
    ecdf = np.arange(1, n+1) / n
    cdf_theory = 1 - (data / k_min) ** (1 - gamma)
    return np.max(np.abs(ecdf - cdf_theory))

# ================================
# Find Optimal k_min
# ================================
k_min_candidates = range(min(real_degrees), max(real_degrees))

results = []

for k_min in k_min_candidates:
    filtered = real_degrees[real_degrees >= k_min]
    if len(filtered) < 100:
        continue
    gamma = estimate_gamma(filtered, k_min)
    ks = ks_powerlaw(filtered, k_min, gamma)
    results.append((k_min, ks, gamma, len(filtered)))

# Best k_min
optimal_k_min, ks_sf, gamma, tail_size = min(results, key=lambda x: x[1])
data_tail = real_degrees[real_degrees >= optimal_k_min]

# ================================
# ER Model (Poisson)
# ================================
lambda_er = np.mean(data_tail)

# ================================
# Log-Normal Model (FIT ON TAIL)
# ================================
shape, loc, scale = stats.lognorm.fit(data_tail, floc=0)

print(f"Optimal k_min: {optimal_k_min}")
print(f"Gamma: {gamma:.4f}")
print(f"Creating CCDF plots...")

# ================================
# Prepare CCDF Data (Full Dataset and Tail)
# ================================

# ---- Full data CCDF ----
data_full = np.sort(real_degrees)
n_full = len(data_full)
ccdf_emp_full = 1 - np.arange(1, n_full+1) / n_full

# X values for smooth curves (full data)
x_full = np.logspace(np.log10(min(data_full)), np.log10(max(data_full)), 300)

# Power-law CCDF (full data)
pl_ccdf_full = (x_full / optimal_k_min) ** (1 - gamma)
pl_ccdf_full[x_full < optimal_k_min] = np.nan  # only valid in tail

# Log-normal CCDF (full data)
ln_ccdf_full = 1 - lognorm.cdf(x_full, shape, loc=loc, scale=scale)

# ER (Poisson) CCDF (full data)
poisson_ccdf_full = 1 - poisson.cdf(np.floor(x_full), mu=lambda_er)

# ---- Tail-only CCDF ----
data = np.sort(data_tail)
n = len(data)
ccdf_emp = 1 - np.arange(1, n+1) / n

# x range ONLY in tail
x = np.logspace(np.log10(optimal_k_min), np.log10(max(data_tail)), 200)

# Power-law CCDF (tail only)
pl_ccdf = (x / optimal_k_min) ** (1 - gamma)

# Log-normal CCDF (tail only)
ln_ccdf = 1 - lognorm.cdf(x, shape, loc=loc, scale=scale)

# ER (Poisson) CCDF (tail only)
poisson_ccdf = 1 - poisson.cdf(np.floor(x), mu=lambda_er)

# ================================
# Plot 1: CCDF Full Data Comparison
# ================================
plt.figure(figsize=(10, 6))
plt.loglog(data_full, ccdf_emp_full, 'o', markersize=4, alpha=0.6, label='Empirical CCDF')
plt.loglog(x_full, pl_ccdf_full, linewidth=2, label='Power-law fit')
plt.loglog(x_full, ln_ccdf_full, linewidth=2, label='Log-normal fit')
plt.loglog(x_full, poisson_ccdf_full, linewidth=2, label='ER (Poisson)')
plt.xlabel("Degree (k)")
plt.ylabel("P(K ≥ k)")
plt.title("CCDF (Log-Log) — Straight Line Comparison")
plt.legend()
plt.grid(True, which="both", ls="--", alpha=0.3)
plt.savefig(data_path / "CCDF_FullData_Comparison.png", dpi=300, bbox_inches='tight')
print(f"✓ Saved: CCDF_FullData_Comparison.png")
plt.close()

# ================================
# Plot 2: CCDF Tail Only Comparison
# ================================
plt.figure(figsize=(10, 6))
plt.loglog(data, ccdf_emp, 'o', markersize=4, alpha=0.7, label='Empirical (tail)')
plt.loglog(x, pl_ccdf, linewidth=2, label='Power-law')
plt.loglog(x, ln_ccdf, linewidth=2, label='Log-normal')
plt.axvline(optimal_k_min, linestyle='--', color='gray', label=f'k_min={optimal_k_min}')
plt.xlabel("Degree (k)")
plt.ylabel("P(K ≥ k)")
plt.title("CCDF (Log-Log) — Tail Comparison")
plt.legend()
plt.grid(True, which="both", ls="--", alpha=0.3)
plt.savefig(data_path / "CCDF_TailOnly_Comparison.png", dpi=300, bbox_inches='tight')
print(f"✓ Saved: CCDF_TailOnly_Comparison.png")
plt.close()

print("\n✅ All CCDF plots saved successfully!")
