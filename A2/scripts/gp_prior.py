import numpy as np
import matplotlib.pyplot as plt

# S = {0, 0.01, ..., 1} and kernel parameter gamma = 10
S = np.linspace(0, 1, 101)
gamma = 10

# Gaussian (RBF) kernel matrix K_ij = exp(-gamma (s_i - s_j)^2)
K = np.exp(-gamma * (S[:, None] - S[None, :])**2)

# draw 5 samples from the GP prior p(f | S) = N(0, K)
rng = np.random.default_rng(1)
f = rng.multivariate_normal(np.zeros(len(S)), K, size=5)

plt.figure(figsize=(6, 3))
plt.plot(S, f.T)
plt.xlabel("s")
plt.ylabel("f(s)")
plt.title("Samples from the GP prior, gamma = 10")
plt.tight_layout()
plt.savefig("../report/figures/gp_prior.png", dpi=200)
plt.show()