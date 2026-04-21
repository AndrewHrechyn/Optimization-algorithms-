import numpy as np
from scipy.optimize import minimize

expected_returns = np.array([0.12, 0.18, 0.15]) # 12%, 18%, 15%
cov_matrix = np.array([
    [0.005, -0.002, 0.004],
    [-0.002, 0.008, -0.002],
    [0.004, -0.002, 0.007]
])

def portfolio_variance(weights, cov_matrix):
    return np.dot(weights.T, np.dot(cov_matrix, weights))

def portfolio_return(weights, expected_returns):
    return np.dot(weights, expected_returns)

num_assets = len(expected_returns)
args = (cov_matrix)
constraints = (
    {'type': 'eq', 'fun': lambda x: np.sum(x) - 1}, # Сума ваг = 1 (100% капіталу)
    {'type': 'eq', 'fun': lambda x: portfolio_return(x, expected_returns) - 0.15} # Цільовий прибуток 15%
)
bounds = tuple((0, 1) for _ in range(num_assets))

initial_weights = num_assets * [1. / num_assets]

result = minimize(portfolio_variance, initial_weights, args=args,
                  method='SLSQP', bounds=bounds, constraints=constraints)

print(f"Оптимальні ваги: {result.x}")