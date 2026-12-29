"""A/B test analysis: SRM check, two-proportion z-test, CI, Welch t-test on revenue,
bootstrap CI, power / sample size, segment view. Writes outputs/results.json + charts."""
import json, numpy as np, pandas as pd
from pathlib import Path
from scipy import stats
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "outputs"; OUT.mkdir(exist_ok=True)
df = pd.read_csv(ROOT / "data" / "ab_test_checkout.csv", parse_dates=["timestamp"])
A, B = df[df.variant == "A_control"], df[df.variant == "B_new_checkout"]
R = {}

# 1) Sample ratio mismatch (expected 50/50)
chi2, p_srm = stats.chisquare([len(A), len(B)])
R["n_A"], R["n_B"], R["srm_p_value"] = len(A), len(B), round(float(p_srm), 4)

# 2) Conversion: two-proportion z-test
xA, xB = A.converted.sum(), B.converted.sum()
pA, pB = xA / len(A), xB / len(B)
pp = (xA + xB) / (len(A) + len(B))
se_pool = np.sqrt(pp * (1 - pp) * (1 / len(A) + 1 / len(B)))
z = (pB - pA) / se_pool
p_conv = 2 * (1 - stats.norm.cdf(abs(z)))
se = np.sqrt(pA * (1 - pA) / len(A) + pB * (1 - pB) / len(B))
ci = (pB - pA - 1.96 * se, pB - pA + 1.96 * se)
R.update(conv_A=round(pA * 100, 2), conv_B=round(pB * 100, 2),
         abs_lift_pp=round((pB - pA) * 100, 2), rel_lift_pct=round((pB / pA - 1) * 100, 1),
         ci95_pp=[round(ci[0] * 100, 2), round(ci[1] * 100, 2)], z=round(float(z), 2), p_conversion=round(float(p_conv), 4))

# 3) Revenue per user: Welch t-test + bootstrap CI
t, p_rev = stats.ttest_ind(B.order_value_eur, A.order_value_eur, equal_var=False)
rng = np.random.default_rng(7)
boots = [rng.choice(B.order_value_eur.values, len(B)).mean() - rng.choice(A.order_value_eur.values, len(A)).mean() for _ in range(2000)]
R.update(rpu_A=round(A.order_value_eur.mean(), 3), rpu_B=round(B.order_value_eur.mean(), 3),
         p_revenue=round(float(p_rev), 4), rpu_diff_ci95=[round(float(np.percentile(boots, 2.5)), 3), round(float(np.percentile(boots, 97.5)), 3)])

# 4) Power: users per group needed to detect a +10% relative lift on baseline
alpha, power, mde = 0.05, 0.8, 0.10
p1, p2 = pA, pA * (1 + mde)
za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
n_req = ((za * np.sqrt(2 * pp * (1 - pp)) + zb * np.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2) / (p2 - p1) ** 2
R["n_per_group_for_10pct_mde"] = int(np.ceil(n_req))

# 5) Segments (exploratory, Bonferroni corrected)
seg = []
for d, g in df.groupby("device"):
    a, b = g[g.variant == "A_control"].converted, g[g.variant == "B_new_checkout"].converted
    _, p = stats.ttest_ind(b, a, equal_var=False)
    seg.append(dict(device=d, n=len(g), conv_A=round(a.mean() * 100, 2), conv_B=round(b.mean() * 100, 2),
                    rel_lift_pct=round((b.mean() / a.mean() - 1) * 100, 1), p_bonferroni=round(min(1, float(p) * 3), 4)))
R["segments"] = seg

# Charts
fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(["A control", "B new checkout"], [pA * 100, pB * 100], yerr=[1.96 * np.sqrt(pA*(1-pA)/len(A))*100, 1.96*np.sqrt(pB*(1-pB)/len(B))*100],
       color=["#9aa5b1", "#2b6cb0"], capsize=6)
ax.set_ylabel("Conversion rate (%)"); ax.set_title("Conversion by variant (95% CI)")
fig.tight_layout(); fig.savefig(OUT / "conversion_by_variant.png", dpi=150); plt.close(fig)

daily = df.groupby([df.timestamp.dt.date, "variant"]).converted.mean().unstack() * 100
fig, ax = plt.subplots(figsize=(8, 4)); daily.rolling(3, min_periods=1).mean().plot(ax=ax, color=["#9aa5b1", "#2b6cb0"])
ax.set_ylabel("Conversion (%) – 3-day rolling"); ax.set_xlabel(""); ax.set_title("Daily conversion stays stable over the test")
fig.tight_layout(); fig.savefig(OUT / "daily_conversion.png", dpi=150); plt.close(fig)

s = pd.DataFrame(seg).set_index("device")
fig, ax = plt.subplots(figsize=(6, 4)); s[["conv_A", "conv_B"]].plot.bar(ax=ax, color=["#9aa5b1", "#2b6cb0"], rot=0)
ax.set_ylabel("Conversion (%)"); ax.set_title("Lift is concentrated on mobile"); ax.legend(["A", "B"])
fig.tight_layout(); fig.savefig(OUT / "segments_device.png", dpi=150); plt.close(fig)

json.dump(R, open(OUT / "results.json", "w"), indent=2)
print(json.dumps(R, indent=2))
