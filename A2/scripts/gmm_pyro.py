import pyro
import torch
import pyro.distributions as dist
import matplotlib.pyplot as plt

pyro.set_rng_seed(1)

w = torch.tensor([0.5, 0.5])
mu = torch.tensor([[1.0, 1.0], [3.0, 5.0]])
cov = torch.eye(2)


def model(n_samples):
    with pyro.plate("samples", n_samples):
        z = pyro.sample("z", dist.Categorical(w))
        x = pyro.sample("x", dist.MultivariateNormal(mu[z], cov))
    return x


def conditional_density(x1, x2_grid):
    # lambda_k(x1) ∝ pi_k N(x1 | mu_k1, 1)
    log_lam = torch.log(w) + dist.Normal(mu[:, 0], 1.0).log_prob(torch.tensor(x1))
    lam = torch.softmax(log_lam, dim=0)
    # p(x2 | x1) = sum_k lambda_k N(x2 | mu_k2, 1)
    mix = dist.MixtureSameFamily(dist.Categorical(lam), dist.Normal(mu[:, 1], 1.0))
    return mix.log_prob(x2_grid).exp(), lam


def plot_conditional(x1_values, x2_grid=torch.linspace(-3, 9, 500)):
    for x1 in x1_values:
        dens, _ = conditional_density(x1, x2_grid)
        plt.plot(x2_grid, dens, label=f"$p(x_2 | x_1={x1})$")
    plt.xlabel("x2")
    plt.ylabel("density")
    plt.legend()


x = model(500)
plt.scatter(x[:, 0], x[:, 1], s=5)
plt.xlabel("x1"); plt.ylabel("x2"); plt.title("500 samples from the model")
plt.show()

plot_conditional([2, 3])
plt.title("Conditional densities of x2")
plt.show()