import yfinance as yf
from pypfopt import EfficientFrontier, risk_models, expected_returns

# (Apple, Google, Tesla, Gold ETF)
tickers = ["AAPL", "GOOGL", "TSLA", "GLD"]
data = yf.download(tickers, start="2022-01-01", end="2024-01-01")['Adj Close']

mu = expected_returns.mean_historical_return(data)
S = risk_models.sample_cov(data)

ef = EfficientFrontier(mu, S)
weights = ef.max_sharpe() #  Sharpe Ratio
cleaned_weights = ef.clean_weights()

print(f"Оптимальні ваги портфеля: {cleaned_weights}")
ef.portfolio_performance(verbose=True)