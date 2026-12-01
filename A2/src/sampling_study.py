import numpy as np
import matplotlib.pyplot as plt

grid = np.linspace(-3, 3, 100000)
rng = np.random.default_rng(1)


def p(x):
    #assert(abs(x) <= 3)
    inside = (x >= -3) & (x <=3) 
    res = np.exp(-(x*x) * 0.5) * ( np.sin(x)**2 + 3 * np.cos(x)**2 * np.sin(7 * x)**2 +1)
    return res * inside

def q_normal(x):
    return np.exp(-x*2 * 0.5) / np.sqrt(2 * np.pi)

def rejection_g(N, U):
    accepted, tried = [], 0
    while len(accepted) < N:
        O = rng.uniform(0,1)
        if U == True:
            M = p(grid).max()
            X = rng.uniform(-3,3 )
            tried += 1
            if O * M <= p(X):
                accepted.append(X)
        else:
            M = (p(grid) / q_normal(grid)).max()
            X = rng.normal(0,1 ) 
            tried += 1
            if O * M*q_normal(X) <= p(X):
                accepted.append(X)


    return np.array(accepted), N / tried 

samples, rate = rejection_g(1000, True)
Z = np.trapezoid(p(grid), grid)
plt.hist(samples, bins=200, density=True, alpha=0.5, label="samples")
plt.plot(grid, p(grid) / Z, color="black", label="p(x) / Z")
plt.xlabel("x")
plt.ylabel("density")
plt.title(f"Rejection sampling, acceptance rate {rate:.2f}")
plt.legend()
plt.show()


#def self_normalized_importance_sampling()














