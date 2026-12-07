import pyro
import numpy
import torch
import sklearn
import matplotlib.pyplot as plt
from sklearn.datasets import load_iris
from sklearn import model_selection
import pyro.distributions as pdist
import torch.distributions as tdist
import torch.nn as tnn
import pyro.nn as pnn
import arviz
from pyro.infer import MCMC, NUTS

FIG = "../report/figures/"

"""Set some parameters for inference and make reproducible."""

seed_value = 42  # Replace with your desired seed value
torch.manual_seed(seed_value)
pyro.set_rng_seed(seed_value)
numpy.random.seed(seed_value)

# NUTS settings (as in the NUTS example from the lecture)
NUM_SAMPLES = 500  # samples per chain
WARMUP = 200       # warm-up steps per chain
CHAINS = 2         # number of chains

"""Function to evaluate the accuracy of our trained model."""

def accuracy(pred, data):
  """
  Calculate accuracy of predicted labels (integers).

  pred: predictions, tensor[sample_index, chain_index, data_index, logits]
  data: actual data (digit), tensor[data_index]

  Prediction is taken as most common predicted value.
  Returns accuracy (#correct/#total).
  """
  n=data.shape[0]
  correct=0
  total=0
  for i in range(0, n):
      # Get most common prediction value from logits
      pred_i=int(torch.argmax(torch.sum(pred[:,0,i,:],0)))
      # Compare prediction with data
      if int(data[i])==int(pred_i):
          correct+=1.0
      total+=1.0
  # Return fractional accuracy
  return correct/total

"""The probabilistic model, implemented as a callable class. We could also simply use a function."""

class Model:
    def __init__(self, x_dim=4, y_dim=3, h_dim=5):
        self.x_dim=x_dim
        self.y_dim=y_dim
        self.h_dim=h_dim

    def __call__(self, x, y=None):
        """
        We need None for predictive
        """
        x_dim=self.x_dim
        y_dim=self.y_dim
        h_dim=self.h_dim
        # Number of observations
        n=x.shape[0]
        # standard deviation of Normals
        sd=1 # EXERCISE: 100->1
        # Layer 1
        w1=pyro.sample("w1", pdist.Normal(0, sd).expand([x_dim, h_dim]).to_event(2))
        b1=pyro.sample("b1", pdist.Normal(0, sd).expand([h_dim]).to_event(1))
        # Layer 2 # EXERCISE: added layer
        w2=pyro.sample("w2", pdist.Normal(0, sd).expand([h_dim, h_dim]).to_event(2))
        b2=pyro.sample("b2", pdist.Normal(0, sd).expand([h_dim]).to_event(1))
        # Layer 3
        w3=pyro.sample("w3", pdist.Normal(0, sd).expand([h_dim, y_dim]).to_event(2))
        b3=pyro.sample("b3", pdist.Normal(0, sd).expand([y_dim]).to_event(1))
        # NN
        h1=torch.tanh((x @ w1) + b1)
        h2=torch.tanh((h1 @ w2) + b2) # EXERCISE: added layer
        logits=(h2 @ w3 + b3)
        # Save deterministc variable (logits) in trace
        pyro.deterministic("logits", logits)
        # Categorical likelihood
        with pyro.plate("labels", n):
            obs=pyro.sample("obs", pdist.Categorical(logits=logits), obs=y)


if __name__ == "__main__":
    """Load the iris flower data set from scikit-learn."""

    # Iris data set
    Dx=4 # Input vector dim
    Dy=3 # Number of labels

    iris=sklearn.datasets.load_iris()
    x_all=torch.tensor(iris.data, dtype=torch.float) # Input vector (4D)
    y_all=torch.tensor(iris.target, dtype=torch.int) # Label(3 classes)

    # Make training and test set
    x, x_test, y, y_test = sklearn.model_selection.train_test_split(
        x_all, y_all, test_size=0.33, random_state=42)

    print("Data set / test set sizes: %i, %i." % (x.shape[0], x_test.shape[0]))

    """Make the Model object and sample the posterior with NUTS (instead of SVI)."""

    # Instantiate the Model object
    model=Model()

    # Run NUTS
    nuts_kernel=NUTS(model)
    mcmc=MCMC(nuts_kernel, num_samples=NUM_SAMPLES, warmup_steps=WARMUP, num_chains=CHAINS,
              mp_context="spawn")
    mcmc.run(x, y)

    """Check the quality of the sampling with arviz."""

    data=arviz.from_pyro(mcmc)
    summary=arviz.summary(data, var_names=["w1", "b1", "w2", "b2", "w3", "b3"])
    print(summary)
    print("max r_hat: %.2f, min ess_bulk: %.0f" % (summary["r_hat"].max(), summary["ess_bulk"].min()))

    arviz.plot_trace(data, var_names=["b3"])
    plt.tight_layout()
    plt.savefig(FIG + "iris_trace.png", dpi=200)

    """Get the posterior predictive distribution by applying the model with the NUTS samples to the test set."""

    posterior_samples=mcmc.get_samples()

    posterior_predictive=pyro.infer.Predictive(model, posterior_samples=posterior_samples, return_sites=["logits"])(
    x_test, None
    )

    """Evaluate the accuracy of the model on the test set."""

    # Print accuracy
    logits=posterior_predictive['logits'].reshape(-1, 1, len(x_test), Dy)
    print("Shape of posterior preditive for y (logits):", logits.shape)
    print("Success: %.2f" % accuracy(logits, y_test))