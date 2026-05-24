import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta

ASSETS = {
    "Tech":        ["AAPL", "MSFT", "GOOGL", "NVDA", "META"],
    "Crypto":      ["BTC-USD", "ETH-USD", "SOL-USD"],
    "Commodities": ["GC=F", "CL=F"],
    "Index":       ["^GSPC", "^DJI"],
}

ALL_TICKERS = [t for group in ASSETS.values() for t in group]

TICKER_SECTOR = {
    ticker: sector
    for sector, tickers in ASSETS.items()
    for ticker in tickers
}

def get_correlation_data():
    end = datetime.today()
    start = end - timedelta(days=180)

    raw = yf.download(
        tickers=ALL_TICKERS,
        start=start.strftime("%Y-%m-%d"),
        end=end.strftime("%Y-%m-%d"),
        auto_adjust=True,
        progress=False,
    )

    prices = raw["Close"]
    prices.ffill(inplace=True)
    prices.bfill(inplace=True)

    log_returns = prices.pct_change().dropna()
    corr_matrix = log_returns.corr(method="pearson").round(4)

    return {
        "tickers": list(corr_matrix.columns),
        "matrix":  corr_matrix.to_dict(),
        "sectors": {t: TICKER_SECTOR.get(t, "Other") for t in corr_matrix.columns},
    }

def get_graph_data():
    data = get_correlation_data()
    tickers = data["tickers"]
    matrix = data["matrix"]
    sectors = data["sectors"]

    nodes = [{"id": t, "sector": sectors[t]} for t in tickers]

    links = []
    for i in range(len(tickers)):
        for j in range(i + 1, len(tickers)):
            source = tickers[i]
            target = tickers[j]
            value = matrix[source][target]
            if abs(value) >= 0.3:
                links.append({
                    "source": source,
                    "target": target,
                    "value": value
                })

    return {"nodes": nodes, "links": links}


def calculate_shock(shocked_ticker, drop_percent):
    data = get_correlation_data()
    matrix = data["matrix"]
    tickers = data["tickers"]

    if shocked_ticker not in matrix:
        return {"error": f"{shocked_ticker} not found"}

    results = {}
    for ticker in tickers:
        if ticker == shocked_ticker:
            results[ticker] = round(-drop_percent, 2)
        else:
            correlation = matrix[shocked_ticker][ticker]
            ripple = round(-drop_percent * correlation, 2)
            results[ticker] = ripple

    return {
        "shocked_asset": shocked_ticker,
        "drop_percent": drop_percent,
        "ripple_effects": results
    }


def fetch_closing_prices(tickers=None, period_days=180):
    if tickers is None:
        tickers = ALL_TICKERS

    end = datetime.today()
    start = end - timedelta(days=period_days)

    try:
        raw = yf.download(
            tickers=tickers,
            start=start.strftime("%Y-%m-%d"),
            end=end.strftime("%Y-%m-%d"),
            auto_adjust=True,
            progress=False,
        )
    except Exception as exc:
        raise RuntimeError(f"Failed to fetch market data: {exc}")

    if raw.empty:
        raise RuntimeError("No data returned. Market may be closed or tickers invalid.")

    if isinstance(raw.columns, pd.MultiIndex):
        prices = raw["Close"]
    else:
        prices = raw[["Close"]].rename(columns={"Close": tickers[0]})

    prices.dropna(axis=1, how="all", inplace=True)
    prices.ffill(inplace=True)
    prices.bfill(inplace=True)

    if prices.empty:
        raise RuntimeError("Price data is empty after cleaning.")

    return prices