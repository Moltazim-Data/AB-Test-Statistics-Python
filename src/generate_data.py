"""Generate a synthetic e-commerce checkout A/B test dataset (fixed seed, reproducible)."""
import numpy as np, pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
N = 24_000
variant = rng.choice(["A_control", "B_new_checkout"], size=N, p=[0.5, 0.5])
device = rng.choice(["mobile", "desktop", "tablet"], size=N, p=[0.62, 0.31, 0.07])
country = rng.choice(["AT", "DE", "CH"], size=N, p=[0.55, 0.35, 0.10])
new_user = rng.random(N) < 0.45
base = {"mobile": 0.031, "desktop": 0.047, "tablet": 0.036}
p = np.array([base[d] for d in device]) * np.where(new_user, 0.85, 1.12)
lift = np.where(variant == "B_new_checkout", np.where(device == "mobile", 1.22, 1.04), 1.0)
converted = rng.random(N) < p * lift
order_value = np.where(converted, np.round(rng.gamma(4.2, 16.5, N), 2), 0.0)
start = pd.Timestamp("2026-10-05")
ts = start + pd.to_timedelta(rng.integers(0, 21 * 24 * 60, N), unit="m")
df = pd.DataFrame({"user_id": np.arange(100001, 100001 + N), "timestamp": ts, "variant": variant,
                   "device": device, "country": country, "new_user": new_user,
                   "converted": converted.astype(int), "order_value_eur": order_value})
Path(__file__).resolve().parents[1].joinpath("data").mkdir(exist_ok=True)
df.sort_values("timestamp").to_csv(Path(__file__).resolve().parents[1] / "data" / "ab_test_checkout.csv", index=False)
print("rows:", len(df))
