import requests
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime

# This program was made just to practice my skills in python
# Claude was used during making this program

# Fetch data from CoinGecko
def fetch_coin(coin, days=30):
    print(f"  Fetching {coin} data...")
    url = f"https://api.coingecko.com/api/v3/coins/{coin}/market_chart"
    params = {"vs_currency": "usd", "days": days, "interval": "daily"}
    r = requests.get(url, params=params, timeout=10)
    r.raise_for_status()
    prices = r.json()["prices"]
    df = pd.DataFrame(prices, columns=["timestamp", "price"])
    df["date"] = pd.to_datetime(df["timestamp"], unit="ms")
    return df

print("\nFetching live crypto prices from CoinGecko...\n")
try:
    btc = fetch_coin("bitcoin", days=30)
    eth = fetch_coin("ethereum", days=30)
    sol = fetch_coin("solana", days=30)
except Exception as e:
    print(f" Network error: {e}")
    print("   Make sure you're connected to the internet.")
    exit(1)

print("\nData loaded! Opening chart...\n")

# Print quick stats
for name, df in [("Bitcoin", btc), ("Ethereum", eth), ("Solana", sol)]:
    change = ((df["price"].iloc[-1] - df["price"].iloc[0]) / df["price"].iloc[0]) * 100
    sign = "+" if change > 0 else ""
    if change > 0:
        print(f"  {name:<10}  ${df['price'].iloc[-1]:>10,.2f}   30d: \033[92m{sign}{change:.1f}%\033[0m")
    else:
        print(f"  {name:<10}  ${df['price'].iloc[-1]:>10,.2f}   30d: \033[31m{sign}{change:.1f}%\033[0m")

print()

# Plot with cool colors
BG = "#0d0d1a"
plt.style.use("dark_background")
fig, axes = plt.subplots(3, 1, figsize=(12, 8), sharex=True)
fig.patch.set_facecolor(BG)
fig.suptitle(" CRYPTO PRICES  ·  LAST 30 DAYS  ·  USD",
             fontsize=14, fontweight="bold", color="white", y=0.98)

configs = [
    (btc, "Bitcoin  (BTC)",  "#F7931A", axes[0]),
    (eth, "Ethereum (ETH)",  "#627EEA", axes[1]),
    (sol, "Solana   (SOL)",  "#9945FF", axes[2]),
]

for df, label, color, ax in configs:
    ax.set_facecolor(BG)
    ax.plot(df["date"], df["price"], color=color, lw=2)
    ax.fill_between(df["date"], df["price"], df["price"].min(),
                    color=color, alpha=0.12)

    # Mark high/low
    hi_idx = df["price"].idxmax()
    lo_idx = df["price"].idxmin()
    ax.scatter(df["date"][hi_idx], df["price"][hi_idx], color="lime",   s=60, zorder=5)
    ax.scatter(df["date"][lo_idx], df["price"][lo_idx], color="#FF2D78", s=60, zorder=5)

    ax.set_ylabel(label, color=color, fontsize=9)
    ax.yaxis.set_major_formatter(
        plt.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.grid(axis="x", color="#1a1a3e", linewidth=0.5)
    ax.grid(axis="y", color="#1a1a3e", linewidth=0.5)
    for spine in ax.spines.values():
        spine.set_edgecolor("#1a1a3e")

axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
axes[-1].xaxis.set_major_locator(mdates.WeekdayLocator(interval=1))
plt.xticks(rotation=20)

fig.text(0.01, 0.01, "● high   ● low   |   data: CoinGecko",
         fontsize=7, color="#555577")

plt.tight_layout()
plt.show()
# EOF