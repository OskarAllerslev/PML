import pyro
import torch
import pyro.distributions as pdist
import torch.distributions as tdist
import arviz
import numpy as np
import matplotlib.pyplot as plt

# We need constraints to specify the integration interval
from torch.distributions import constraints

FIG = "../report/figures/"
pyro.set_rng_seed(1)


class MyDensity(pdist.TorchDistribution):
    # The integration interval
    support = constraints.interval(-3.0, 3.0)
    # Constraint for the starting value used in the sampling
    # (should be within integration interval)
    arg_constraints = {"start": support}

    def __init__(self, start=torch.tensor(0.0)):
        # start = starting value for HMC sampling, default 0
        self.start = start
        super(pdist.TorchDistribution, self).__init__()

    def sample(self, sample_shape=torch.Size()):
        # This is only used to start the HMC sampling
        # It simply returns the starting value for the sampling
        return self.start

    def log_prob(self, x):
        # Return log of the (unnormalized) density
        return -x**2 / 2 + torch.log(torch.sin(x)**2 + 3 * torch.cos(x)**2 * torch.sin(7 * x)**2 + 1)


# Specify the model, which in our case is just our MyDensity distribution
def model():
    pyro.sample("x", MyDensity())


# HMC / NUTS
def HMC(n_samples, num_chains=1):
    # Run HMC / NUTS
    nuts_kernel = pyro.infer.NUTS(model, jit_compile=True)
    mcmc = pyro.infer.MCMC(nuts_kernel, num_samples=n_samples, num_chains=num_chains,
                           warmup_steps=100, disable_progbar=True)
    mcmc.run()

    # Get the samples
    samples = mcmc.get_samples()["x"]

    # Calculate E(x^2)
    expected_val = (samples**2).mean().item()
    return expected_val


if __name__ == "__main__":
    # Run HMC / NUTS
    nuts_kernel = pyro.infer.NUTS(model, jit_compile=True)
    mcmc = pyro.infer.MCMC(nuts_kernel, num_samples=2000, num_chains=2, warmup_steps=100,
                           mp_context="spawn")
    mcmc.run()

    # Get the samples from the MCMC object
    samples = mcmc.get_samples()["x"]

    # calculate E[x**2]
    print("E[x^2] =", (samples**2).mean().item())

    # Use arviz to summarize and investigate
    data = arviz.from_pyro(mcmc)
    summary = arviz.summary(data)
    print(summary)
    arviz.plot_posterior(data)
    plt.savefig(FIG + "nuts_posterior.png", dpi=200)
    arviz.plot_trace(data)
    plt.tight_layout()
    plt.savefig(FIG + "nuts_trace.png", dpi=200)

    # Figures w.r.t. different sample sizes
    Ns = [10, 100, 1000]
    R = 100
    means, sds = [], []
    for N in Ns:
        est = [HMC(N) for _ in range(R)]
        means.append(np.mean(est))
        sds.append(np.std(est, ddof=1))
        print(f"N={N:5d}  mean={means[-1]:.4f}  sd={sds[-1]:.4f}")

    plt.figure(figsize=(6, 3))
    plt.errorbar(Ns, means, yerr=sds, capsize=3, marker="o", label="NUTS")
    plt.axhline(0.9148, color="black", linestyle="--", label="true value")
    plt.xscale("log")
    plt.xlabel("N")
    plt.ylabel("estimate of E[x^2]")
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG + "nuts_repeat.png", dpi=200)