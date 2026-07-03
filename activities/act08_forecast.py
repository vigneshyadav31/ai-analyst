"""
Activity 08 - Forecast the future (airline passengers: strong trend + seasonality)
A store owner wants next periods' demand to order stock. Forecast ahead, evaluate on a
held-out tail, and separate trend from seasonality.
Key time-series discipline: the test set must be the LATEST dates - you never shuffle time.
Boss mode: a series with a strong seasonal spike - does the model catch it? (it does)
"""
import os
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.seasonal import seasonal_decompose

warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(__file__))
CHARTS = os.path.join(ROOT, "charts")
df = pd.read_csv(os.path.join(ROOT, "data", "airline_passengers.csv"))
df.columns = ["month", "passengers"]
df["month"] = pd.to_datetime(df["month"])
s = df.set_index("month")["passengers"].asfreq("MS")
print(f"Series: {len(s)} monthly points, {s.index.min():%Y-%m} to {s.index.max():%Y-%m}\n")

# ---- WHY no shuffle: hold out the LAST 24 months, train on everything before ----
H = 24
train, test = s.iloc[:-H], s.iloc[-H:]
print("Train/test split is BY TIME, never shuffled:")
print(f"  train = {train.index.min():%Y-%m} .. {train.index.max():%Y-%m}  ({len(train)} mo)")
print(f"  test  = {test.index.min():%Y-%m} .. {test.index.max():%Y-%m}  ({len(test)} mo, the future)")
print("  Shuffling would let the model 'see' later months while predicting earlier ones -")
print("  that leaks the future into training and the score becomes a lie.\n")

# Holt-Winters: multiplicative trend+season (amplitude grows with level here)
model = ExponentialSmoothing(train, trend="add", seasonal="mul", seasonal_periods=12).fit()
fc_test = model.forecast(H)
rmse = np.sqrt(np.mean((test - fc_test) ** 2))
mape = np.mean(np.abs((test - fc_test) / test)) * 100
print(f"Held-out accuracy (24 mo): RMSE = {rmse:.1f} passengers,  MAPE = {mape:.1f}%\n")

# ---- refit on ALL data, forecast next 30 months for the stock order ----
final = ExponentialSmoothing(s, trend="add", seasonal="mul", seasonal_periods=12).fit()
future = final.forecast(30)
print(f"30-month forecast ahead: {future.index.min():%Y-%m} .. {future.index.max():%Y-%m}")
print(f"  peak month predicted: {future.idxmax():%Y-%m} ({future.max():.0f}),  "
      f"low: {future.idxmin():%Y-%m} ({future.min():.0f})\n")

# ---- trend vs seasonality, separated ----
dec = seasonal_decompose(s, model="multiplicative", period=12)
peak_m = dec.seasonal.groupby(dec.seasonal.index.month).mean().idxmax()
low_m = dec.seasonal.groupby(dec.seasonal.index.month).mean().idxmin()
months = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
print(f"Trend vs seasonality: a clear upward TREND (travel grew ~3x over the decade), with a "
      f"repeating SEASONAL spike every {months[peak_m]} (summer) and a dip in {months[low_m]}.")

# ============ chart 1: forecast ============
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(train.index, train, color="#34495e", label="train")
ax.plot(test.index, test, color="#27ae60", label="actual (held-out)")
ax.plot(fc_test.index, fc_test, color="#e74c3c", ls="--", label="forecast on held-out")
ax.plot(future.index, future, color="#e67e22", ls="--", label="30-mo forecast ahead")
ax.set_title("Airline passengers - forecast & held-out check", fontweight="bold")
ax.set_ylabel("Passengers (000s)"); ax.legend(fontsize=8)
plt.tight_layout(); plt.savefig(os.path.join(CHARTS, "act08_forecast.png"), dpi=110); plt.close()

# ============ chart 2: decomposition ============
fig = dec.plot(); fig.set_size_inches(9, 7)
fig.suptitle("Trend vs seasonality, separated", fontweight="bold", y=1.01)
plt.tight_layout(); plt.savefig(os.path.join(CHARTS, "act08_decomposition.png"), dpi=110, bbox_inches="tight"); plt.close()

print("\nSHIP THIS: 30-month forecast chart + held-out error (RMSE "
      f"{rmse:.0f}, MAPE {mape:.1f}%) + the trend-vs-seasonality split. Done.")
