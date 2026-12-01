import time
import numpy as np
import matplotlib.pyplot as plt

grid = np.linspace(-3, 3, 100000)
rng = np.random.default_rng(1)


def p(x):
    #assert(abs(x) <= 3)
    inside = (x >= -3) & (x <=3) 
    res = np.exp(-(x*x) * 0.5) * ( np.sin(x)**2 + 3 * np.cos(x)**2 * np.sin(7 * x)**2 +1)
    return res * inside

def q_uniform(x):
    return np.full_like(x, 1/6)

def q_normal(x):
    return np.exp(-x**2 * 0.5) / np.sqrt(2 * np.pi)

class RejectionSampler:
    def __init__(self, name, p, q_sample, q_pdf, M):
        self.name = name
        self.p = p
        self.q_sample = q_sample
        self.q_pdf = q_pdf
        self.M = M

    def sample(self, N):
        accepted, tried = [], 0
        while len(accepted) < N:
            O = rng.uniform(0,1)
            X = self.q_sample()
            tried += 1
            if O * self.M * self.q_pdf(X) <= self.p(X):
                accepted.append(X)
        return np.array(accepted), N / tried 


    def estimate(self, N):
        samples, rate = self.sample(N)
        return np.mean(samples**2), rate

class SNIS:
    def __init__(self, name, p, q_sample, q_pdf):
        self.name = name
        self.p = p
        self.q_sample = q_sample
        self.q_pdf = q_pdf

    def estimate(self, N):
        x = self.q_sample(N)
        w = self.p(x) / self.q_pdf(x)
        return np.sum(w * x**2) / np.sum(w), None


def run_experiment(methods, Ns, R):
    results = {}
    for m in methods:
        for N in Ns:
            estimates, rates = [], []
            t0 = time.perf_counter()
            for r in range(R):
                est, rate = m.estimate(N)
                estimates.append(est)
                rates.append(rate)
            elapsed = time.perf_counter() - t0
            results[(m.name, N)] = {
                "mean": np.mean(estimates), 
                "sd": np.std(estimates, ddof = 1),
                "rate": None if rates[0] is None else np.mean(rates),
                "time": elapsed / R,
             }
    return results


def print_table(results):
    print(f"{'method':<12} {'N':>6} {'mean':>8} {'sd':>8} {'acc. rate':>10} {'ms/est':>8}")
    for (name, N), r in results.items():
        rate = "-" if r["rate"] is None else f"{r['rate']:.3f}"
        print(f"{name:<12} {N:>6} {r['mean']:>8.4f} {r['sd']:>8.4f} {rate:>10} {1000 * r['time']:>8.3f}")

def plot_results(results, methods, Ns, true_value):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
    for i, m in enumerate(methods):
        means = [results[(m.name, N)]["mean"] for N in Ns]
        sds = [results[(m.name, N)]["sd"] for N in Ns]
        x = np.array(Ns) * (1 + 0.06 * (i - 1))  # small shift so error bars don't overlap
        ax1.errorbar(x, means, yerr=sds, capsize=3, marker="o", label=m.name)
        ax2.plot(Ns, sds, marker="o", label=m.name)
    ax1.axhline(true_value, color="black", linestyle="--", label="true value")
    ax1.set(xscale="log", xlabel="N", ylabel="estimate of E[X²]", title="Mean ± sd over repetitions")
    ax2.set(xscale="log", yscale="log", xlabel="N", ylabel="sd of estimator", title="Estimator sd")
    ax1.legend()
    ax2.legend()
    fig.tight_layout()


if __name__ == "__main__":
    M_unif = (p(grid) / q_uniform(grid)).max()
    M_norm = (p(grid) / q_normal(grid)).max()

    methods = [
        RejectionSampler("RS uniform", p, lambda: rng.uniform(-3, 3), q_uniform, M_unif),
        RejectionSampler("RS normal", p, lambda: rng.normal(0, 1), q_normal, M_norm),
        SNIS("SNIS normal", p, lambda n: rng.normal(0, 1, n), q_normal),
    ]
    Ns = [10, 100, 1000]
    R = 1000

    results = run_experiment(methods, Ns, R)
    print_table(results)
    true_value = np.trapezoid(grid**2 * p(grid), grid) / np.trapezoid(p(grid), grid)
    print(f"true EX^2 = {true_value:.4f}")
    plot_results(results, methods, Ns, true_value)
    plt.show()













