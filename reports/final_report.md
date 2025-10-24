# ⚡ Avangrid Hackathon 2025 — PPA Valuation Report

**Generated:** 2025-10-23 23:56  
**Notebook Pipeline:** 03 → 04 → 05  

---

## 1️⃣ Problem Definition
Corporate renewable PPAs expose projects to market volatility between **hub and busbar prices**.  
Goal: create a robust *basis model* and simulate stochastic **busbar-level price paths (2026–2030)** to evaluate:
- Generation-weighted **Unit-Contingent CfD** at the busbar
- **Hub CfD (baseload)** hedge performance
- **Energy-only revenue** under expected forward curves

---

## 2️⃣ Dataset Summary
| Source | Description |
|---------|-------------|
| `HackathonDataset.xlsx` | Historical + forward data for ERCOT, MISO, CAISO |
| Sheets | `ERCOT`, `MISO`, `CAISO` |
| Periods | Jan-2022 to Dec-2024 historical + forward months (2026–2030) |
| Metrics | Gen (MWh), RT/DA Busbar, RT/DA Hub, Peak/Off-Peak forward prices |

---

## 3️⃣ Approach Overview
**Pipeline:**
1. Load and clean each sheet (handle inconsistent column names)
2. Compute `RT_basis = RT Busbar − RT Hub` and `DA_basis = DA Busbar − DA Hub`
3. Winsorize extreme outliers (0.1%–99.9%)
4. Aggregate to monthly mean and std
5. Roll 36-month averages → smooth basis model
6. Merge with 2026–2030 forward curves
7. Simulate hourly busbar paths with Gaussian noise
8. Align generation shapes (HE 7–22) and evaluate PPA cashflows

---

## 4️⃣ Key Implementation Highlights
**Data Cleaning**
- Auto-normalized mixed headers (`Busbar` vs `RT Busbar`, etc.)
- Rebuilt clean `clean_hist()` parser with regex numeric handling
- Generated robust `year_shape` grid (16 trading hours × 12 months × 5 years)

**Simulation**
- 200 Monte Carlo runs (`busbar_sims`, `hub_sims`)
- Hourly granularity → 960 time steps
- Generated ~3.33 GWh total simulated MWh over 5 years

---

## 5️⃣ Results Summary

### 💰 Aggregate 5-Year Cashflow Metrics

| Metric | P10 | P50 | P90 | Mean |
|:--|--:|--:|--:|--:|
| UC Busbar CfD (strike $40/MWh) | -29.78M | -28.67M | -27.71M | -28.70M |
| Hub CfD (strike $55/MWh) | 0.47M | 0.50M | 0.54M | 0.50M |
| Energy-only Revenue | 160.86M | 161.83M | 162.93M | 161.86M |

---

### 📆 Annual Expected Cashflows (2026–2030)

| Year | UC Busbar CfD | Hub CfD | Energy Revenue |
|:----:|---------------:|--------:|----------------:|
2026 -6.885494 0.118768 33.515894
2027 -6.812166 0.132668 33.442566
2028 -6.789267 0.139939 33.419667
2029 -4.209948 0.062382 30.840348
2030 -4.006357 0.048777 30.636757

---

### 📈 Charts
- Basis Rolling Means (ERCOT/MISO/CAISO)
- Forward vs Adjusted Busbar Prices
- Hourly Busbar Simulation (ERCOT/MISO/CAISO)
- PPA Cashflow Distributions
- Annual Cashflow Trend

*(All visuals generated via notebook cells)*

---

## 6️⃣ Insights & Corrections Log
| Issue | Diagnosis | Fix |
|--------|------------|-----|
| Missing column names across sheets | Mixed “Busbar”/“Hub” headers | Added auto-rename block in clean_hist() |
| Shape mismatch in basis aggregation | NaN `RT_basis` for CAISO/MISO | Added conditional fill + column guards |
| ValueError: mismatched array lengths | generation years not inclusive of 2030 | Updated `range(start_y, end_y + 1)` |
| Broadcasting errors in CfD calc | hour range mismatch (24 vs 16) | Trimmed `year_shape` to trading hours only |
| Minor NA in shares | normalized and re-summed to 1.0 | ✅ fixed |

---

## 7️⃣ Key Takeaways
- **Busbar strike ($40/MWh)** is underpriced → project pays offtaker (~−$28M mean)
- **Hub strike ($55/MWh)** approximately fair
- **Energy-only revenue** stable near $162M over 5 years
- **Basis risk** causes ~±5% spread between hub & busbar realized returns
- **Fair busbar strike ≈ $49–50/MWh**

---

## 8️⃣ Recommendations
- Adjust Busbar strike upward to reach breakeven expected cashflow.
- Maintain Hub strike at $55/MWh.
- Extend basis volatility modeling with heavy-tailed distribution for stress scenarios.

---

_This report is automatically generated from live notebook runs in Google Colab._  
_All code and figures are stored under `/Avangrid_Hackathon/notebooks/`._
