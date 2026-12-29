<h1 align="center">A/B Test Analysis – New Checkout</h1>
<p align="center"><b>Hypothesis testing · Confidence intervals · Power analysis · Bootstrap</b></p>
<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" />
  <img src="https://img.shields.io/badge/SciPy-8CAAE6?style=for-the-badge&logo=scipy&logoColor=white" />
  <img src="https://img.shields.io/badge/Statistics-2b6cb0?style=for-the-badge" />
</p>

Did a new checkout page increase conversion? This project runs a complete, honest A/B test evaluation:
sample-ratio check, hypothesis tests, confidence intervals, revenue impact, power analysis and segment view.

> [!NOTE]
> **Data:** synthetic dataset (24,000 users, 3 weeks) generated with `src/generate_data.py` (fixed seed, reproducible). Not real company data.

## ❓ Business question
Should the online shop roll out the new checkout (variant B) to all users?

## 📊 Results

| Metric | A – control | B – new checkout | Result |
|---|---|---|---|
| Users | 11,932 | 12,068 | SRM check p = 0.38 → split is fine ✅ |
| Conversion rate | 3.63% | 4.16% | **+0.53 pp (+14.6%)**, p = 0.0336 ✅ |
| 95% CI of the lift | | | 0.04 to 1.02 pp |
| Revenue per user | €2.56 | €2.84 | p = 0.1463 → **not significant** ⚠️ |
| Bootstrap 95% CI (revenue/user) | | | €-0.091 to €0.678 |

**Segments (exploratory, Bonferroni-corrected):**

| Device | Conv. A | Conv. B | Rel. lift | p (corrected) |
|---|---|---|---|---|
| Mobile | 3.25% | 4.06% | +24.9% | 0.0257 |
| Desktop | 4.45% | 4.34% | -2.3% | 1 |
| Tablet | 3.3% | 4.25% | +28.9% | 0.9209 |

![Conversion by variant](outputs/conversion_by_variant.png)
![Segments](outputs/segments_device.png)
![Daily conversion](outputs/daily_conversion.png)

## 💡 Recommendation
- ✅ **Roll out B on mobile**: the conversion lift is significant and the effect is concentrated there.
- ⚠️ **Revenue impact is not proven yet**: the CI includes zero. Keep measuring revenue after rollout.
- 🔁 **Desktop: no effect** – keep A or retest with a design change.
- 📏 **Power:** detecting a +10% relative lift reliably needs ~44,346 users per group. This test had ~12,000, so smaller effects can be missed – plan the next test longer.

## 🔬 Methods
1. **Sample ratio mismatch (SRM)** – chi-square test on group sizes
2. **Two-proportion z-test** + 95% confidence interval for conversion
3. **Welch t-test** and **bootstrap (2,000 resamples)** for revenue per user
4. **Power analysis** – required sample size for a given minimum detectable effect
5. **Segment analysis** with **Bonferroni correction** to avoid false positives

## 🧰 Skills demonstrated
- Experiment design & sample ratio check
- Two-proportion z-test, Welch t-test, bootstrap
- Power analysis / minimum detectable effect
- Multiple-testing correction (Bonferroni)
- Turning statistics into a business decision

## ▶️ Run it
```bash
pip install -r requirements.txt
python src/generate_data.py
python src/analysis.py      # writes outputs/results.json and charts
```

## Structure
```
data/ab_test_checkout.csv   synthetic dataset
src/generate_data.py        data generator
src/analysis.py             full analysis
outputs/                    charts + results.json
```

**Tools:** Python · pandas · NumPy · SciPy · Matplotlib

---

<p align="center">Built by <b>Abdelhamid Moltazim</b> · Data & Business Analyst, Vienna<br/><a href="https://moltazimdata.com">moltazimdata.com</a> · <a href="https://www.linkedin.com/in/abdelhamid-moltazim">LinkedIn</a> · <a href="https://github.com/Moltazim-Data">GitHub</a></p>
