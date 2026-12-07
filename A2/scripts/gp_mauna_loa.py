import numpy as np
import matplotlib.pyplot as plt
import scipy.linalg
import scipy.spatial
import scipy.optimize as opt

FIG = "../report/figures/"


def gaussian_kernel(X, Xprime, gamma=2):
    dists = scipy.spatial.distance.cdist(X, Xprime, metric='sqeuclidean')
    return np.exp(-gamma * dists)


def special_kernel(X, Xprime, eta):
    a = eta[0]
    b = eta[1]
    K = (1 + X @ Xprime.T)**2 + a * np.multiply.outer(np.sin(2*np.pi*X.reshape(-1) + b), np.sin(2*np.pi*Xprime.reshape(-1) + b))
    return K


# load and normalize Mauna Loa data
data = np.genfromtxt('../data/co2_mm_mlo.csv', delimiter=',')
# 10 years of data for learning
X = (data[:120, 2] - 1958).reshape(-1, 1)   # column vector, cdist needs 2D input
y_raw = data[:120, 3]
y_mean = np.mean(y_raw)
y_std = np.sqrt(np.var(y_raw))
y = (y_raw - y_mean) / y_std
# the next 5 years for prediction
X_predict = (data[120:180, 2] - 1958).reshape(-1, 1)
y_predict = data[120:180, 3]


# B) negative log likelihood, -log N(y | 0, K + noise_var I) (section 6.3 in the notes)
def negLogLikelihood(params, kernel):
    noise_y = params[0]
    eta = params[1:]
    C = kernel(X, X, eta) + noise_y * np.eye(len(X))
    L = np.linalg.cholesky(C)
    alpha = scipy.linalg.cho_solve((L, True), y)
    return 0.5 * y @ alpha + np.sum(np.log(np.diag(L))) + 0.5 * len(X) * np.log(2 * np.pi)


def optimize_params(ranges, kernel, Ngrid):
    opt_params = opt.brute(lambda params: negLogLikelihood(params, kernel), ranges, Ns=Ngrid, finish=None)
    noise_var = opt_params[0]
    eta = opt_params[1:]
    return noise_var, eta


# B) posterior of f* given y, eq. 66 in the notes (with K(S) instead of (S))
def conditional(X, y, noise_var, eta, kernel):
    K = kernel(X, X, eta) + noise_var * np.eye(len(X))
    K_s = kernel(X_predict, X, eta)
    K_ss = kernel(X_predict, X_predict, eta)
    L = np.linalg.cholesky(K)
    mustar = K_s @ scipy.linalg.cho_solve((L, True), y)
    Sigmastar = K_ss - K_s @ scipy.linalg.cho_solve((L, True), K_s.T)
    return mustar, Sigmastar


kernel = gaussian_kernel

# fixed parameters for the Gaussian kernel (same gamma as in the prior exercise)
noise_var = 0.01
eta = np.array([10.0])

prediction_mean_gp, Sigma_gp = conditional(X, y, noise_var, eta, kernel)
var_gp = np.diag(Sigma_gp)  # We only need the diagonal term of the covariance matrix for the plots.

# plotting code for your convenience
plt.figure(dpi=400, figsize=(6, 3))
plt.plot(X + 1958, y_raw, color='blue', label='training data')
plt.plot(X_predict + 1958, y_predict, color='red', label='test data')
yout_m = prediction_mean_gp * y_std + y_mean
yout_v = var_gp * y_std**2
plt.plot(X_predict + 1958, yout_m, color='black', label='gp prediction')
plt.plot(X_predict + 1958, yout_m + 1.96 * yout_v**0.5, color='grey', label='GP uncertainty')
plt.plot(X_predict + 1958, yout_m - 1.96 * yout_v**0.5, color='grey')
plt.xlabel("year")
plt.ylabel("co2(ppm)")
plt.legend()
plt.tight_layout()
plt.savefig(FIG + "gp_mauna_loa.png")
plt.show()