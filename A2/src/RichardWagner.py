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
        z = pyro.sample("z", dist.Bernoulli(0.5)).long()
        x = pyro.sample("x", dist.MultivariateNormal(mu[z], cov))
    return x


x = model(500)

plt.scatter(x[:,0], x[:,1], s = 5)
plt.xlabel("x1")
plt.ylabel("x2")
plt.title("500 samples from the model")
plt.show()


