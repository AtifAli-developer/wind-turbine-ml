# Wind Turbine SCADA Data Analysis and Machine Learning

![Python](https://img.shields.io/badge/Python-3.12-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-green)
![Tests](https://img.shields.io/badge/tests-pytest-brightgreen)

End-to-end analysis of two years of 10-minute SCADA data from six 2 MW wind turbines at the Kelmarsh wind farm (UK):
data cleaning, physics-based exploration, power prediction, stop classification, anomaly detection and
lost-energy estimation.

**The question:** how well does each turbine perform, when and why does it lose energy, and how much?

**Full report:** [report/report.pdf](report/report.pdf) (13 pages: methods, results, discussion and limitations)

---

## Key results

| Topic | Result |
|-------|--------|
| **Power prediction** | Tuned XGBoost predicts turbine power with an RMSE of **54.8 kW (2.7 % of rated power, R² = 0.993)**, 11 % better than the classical binned power curve |
| **Hidden underperformance** | Turbine 4 produced about **2 % less than the fleet model in all 24 months** (≈ 75 MWh per year), although its availability was 99.5 % |
| **Lost energy** | **954 MWh** lost to stops in 2019–2020 (0.7 % and 2.0 % of production), within about **10 % of the operator's own values** |
| **Invisible fault** | The most expensive stop of the farm (pitch backup batteries, 6 days, **204 MWh**) was logged as *Technical Standby* and found only from the measured data |
| **Stop detection** | Random Forest detects stops **without using power as an input** (F1 = 0.73, average precision = 0.84); 96 % of its "false alarms" were real stops missing from the event-log label |

---

## Figures

**All six turbines share the same power curve**

![Power curves of all turbines](figures/power_curves_all_turbines.png)

**Tree-based models follow the S-shaped power curve; linear and polynomial models do not**

![Model comparison](figures/model_comparison_curves.png)

**Turbine 4 produces less than the fleet model in every month**

![Monthly power residual per turbine](figures/monthly_residual.png)

**Turbines 3 and 4 stand out in the lost-energy analysis for 2020**

![Lost energy per turbine and year](figures/lost_energy.png)

---

## Data

| Property | Value |
|----------|-------|
| Wind farm | Kelmarsh, United Kingdom (operator: Cubico) |
| Turbines | 6 × Senvion MM92, 2,050 kW rated power, 92 m rotor diameter |
| Hub height | 78.5 m (turbines 1, 2, 4, 5) and 68.5 m (turbines 3, 6) |
| Period | 1 January 2019 – 31 December 2020 |
| Resolution | 10-minute averages (mean, minimum, maximum, standard deviation per signal) |
| Size | 631,584 records, plus 116,841 status events |
| Source | [Kelmarsh wind farm data on Zenodo](https://zenodo.org/records/16807551), licence CC-BY-4.0 |

The raw data are **not included** in this repository (size and licence). See [How to run](#how-to-run).

---

## Project workflow

| Phase | Notebook | What was done | Main finding |
|-------|----------|---------------|--------------|
| 0 | `00_setup_check` | Environment and repository setup | Reproducible conda environment |
| 1 | `01_physics_basics` | Power in the wind, Betz limit, ideal power curve | Theoretical basis for all later checks |
| 2 | `02_load_and_sql` | Loading 12 CSV files, Parquet storage, SQL queries (DuckDB) | 67,225 MWh produced, capacity factor 31.2 % |
| 3 | `03_cleaning` | Missing values, stop flags from the event log and from rules, air-density normalisation (IEC 61400-12-1), outliers | 97.1 % of records in normal operation |
| 4 | `04_eda_statistics` | Weibull fit, wind rose, seasonal patterns, power curves, power coefficient, hypothesis tests | Lower hub height → ≈ 6 % less wind and ≈ 13 % less power |
| 5 | `05_regression_power` | Power prediction: baselines, linear, polynomial, Random Forest, XGBoost with time-series cross-validation | RMSE 2.7 % of rated power |
| 6 | `06_classification` | Stop detection without power as input, threshold choice on validation data, error analysis | Event-log labels are incomplete |
| 7 | `07_unsupervised_lost_energy` | k-means, Isolation Forest, power residual, gearbox normal behaviour model, lost energy | 954 MWh lost; turbine 4 underperforms |

---

## Results in more detail

### Exploration and statistics

- Wind speed follows a **Weibull distribution** with shape k = 2.33 and scale c = 7.06 m/s; prevailing wind from the south-west.
- February is the windiest month; the daily wind peak is around midday.
- The maximum **power coefficient** C<sub>p</sub> is 0.50–0.52 at 7.25–7.75 m/s, below the Betz limit of 0.593.
- Turbines 3 and 6 (68.5 m hub height) receive 0.37 m/s less wind on 87.8 % of days (Wilcoxon test, p < 10⁻⁹⁰).

### Power prediction (test year 2020, trained on 2019)

| Model | RMSE (kW) | RMSE (% of rated) | R² |
|-------|----------:|------------------:|---:|
| XGBoost (tuned) | 54.8 | 2.7 % | 0.993 |
| Random Forest | 55.0 | 2.7 % | 0.993 |
| Binned power curve | 61.5 | 3.0 % | 0.992 |
| Operator's reference curve | 79.1 | 3.9 % | 0.986 |
| Polynomial, degree 7 | 80.5 | 3.9 % | 0.986 |
| Linear regression | 202.8 | 9.9 % | 0.909 |

Inputs are weather data only (air-density-normalised wind speed, turbulence intensity, air density, wind direction, time of day).
The errors are largest on the steep part of the power curve (8–10 m/s), so anomaly thresholds were made wind-speed dependent.

### Stop classification (test year 2020)

| Model | Precision | Recall | F1 |
|-------|----------:|-------:|---:|
| Always "normal" (baseline) | 0.000 | 0.000 | 0.000 |
| Logistic regression | 0.197 | 0.980 | 0.328 |
| Random Forest (threshold chosen on validation data) | 0.643 | 0.834 | 0.726 |

The baseline reaches 99.1 % accuracy while finding no stop at all, which shows why accuracy is misleading for rare events.
Missed stops occur mainly below cut-in wind speed, where a stopped and an idling turbine look identical.

### Anomalies and lost energy

| Year | Produced (MWh) | Lost to stops (MWh) | Lost share | Operator's value (MWh) |
|------|---------------:|--------------------:|-----------:|-----------------------:|
| 2019 | 30,882 | 210 | 0.7 % | 231 |
| 2020 | 36,366 | 744 | 2.0 % | 848 |

- **Turbine 3, autumn 2020:** a frequency converter fault (51 h) and a pitch-battery fault (146 h) cost 240 MWh. The longer stop was
  classified as *Technical Standby*: none of its records carried an abnormal event-log label, while the rule-based stop check found 95 % of them.
- **Turbine 4:** below the fleet model in all 24 months (−1.98 % in 2019, −1.77 % in 2020), a permanent deficit of about 75 MWh per year.
- **Gearbox normal behaviour model:** no overheating alarm on any turbine in 2020; short deviations were farm-wide weather effects.
- **Clustering:** k-means found the physical operating regions (standstill, partial load, rated power) without labels, but could not separate faults from normal standstill.

---

## Repository structure

```text
wind-turbine-ml/
├── notebooks/          # Analysis notebooks 00–07, run in order
├── src/
│   ├── load_data.py    # Reading SCADA and status files
│   ├── cleaning.py     # Stop flags, frozen sensors, air-density normalisation
│   └── models.py       # Feature engineering for the power models
├── tests/
│   └── test_project.py # pytest tests for the src functions
├── figures/            # All figures and result tables
├── docs/
│   └── background.md   # Wind turbine physics and dataset description
├── report/             # Written report
├── data/               # Raw and processed data (not in Git)
├── models/             # Trained models (not in Git)
├── requirements.txt
├── pytest.ini
└── LICENSE
```

---

## How to run

**1. Clone the repository and create the environment**

```bash
git clone https://github.com/AtifAli-developer/wind-turbine-ml.git
cd wind-turbine-ml
conda create -n windml python=3.12
conda activate windml
pip install -r requirements.txt
```

**2. Download the data**

From the [Zenodo record](https://zenodo.org/records/16807551), download the 2019 and 2020 SCADA and status files and the static
turbine information. Unzip them so that the folder looks like this:

```text
data/raw/2019/   # SCADA and status CSV files for 2019
data/raw/2020/   # SCADA and status CSV files for 2020
data/raw/Kelmarsh_WT_static.csv
```

**3. Run the tests**

```bash
pytest -v
```

**4. Run the notebooks in order (01 → 07).** Notebooks 02 and 03 create the processed data used by all later notebooks.
Notebooks 05–07 take about 4–7 minutes each; close other notebook kernels before running notebook 07, which needs about 1 GB of free memory.

---

## Methods and tools

| Area | Tools and methods |
|------|-------------------|
| Data handling | Python, pandas, NumPy, Parquet (pyarrow), SQL (DuckDB) |
| Statistics | SciPy: Weibull fit, Q-Q plot, Spearman correlation, Wilcoxon and Mann–Whitney tests |
| Machine learning | scikit-learn: linear and polynomial regression, Random Forest, logistic regression, k-means, Isolation Forest; XGBoost |
| Validation | Time-based train/test split, TimeSeriesSplit cross-validation, GridSearchCV, precision–recall analysis, permutation importance |
| Visualisation | Matplotlib, Seaborn, windrose |
| Engineering | Git and GitHub, reusable modules in `src/`, pytest |

---

## Limitations

- Wind speed is measured by the **nacelle anemometer behind the rotor**. A miscalibrated anemometer can make a healthy turbine look weak,
  so turbine 4's deficit cannot be fully proven from SCADA data alone.
- **10-minute averages** hide short events.
- The **event log is incomplete** as a fault label; some real stops carry no abnormal category.
- Only **two years** of data from **one wind farm**.
- Monetary values use an **assumed electricity price** of £50/MWh.

## Next steps

- Quantify **wake losses** by wind direction using the turbine positions.
- Compare turbine 4's wind speed with its neighbours to separate a **sensor error** from real underperformance.
- Test the fault detection on a labelled benchmark such as **CARE to Compare**.
- Build a small **dashboard** for operators.

---

## Data source and licence

- **Data:** Kelmarsh wind farm SCADA data, published by Cubico on Zenodo under the Creative Commons Attribution 4.0 licence (CC-BY-4.0).
  Please cite the dataset as requested on its [Zenodo page](https://zenodo.org/records/16807551).
- **Code:** MIT licence, see [LICENSE](LICENSE).

## Author

**Atif Ali**
MSc Physics student (focus: High Energy Density), TU Darmstadt · M.Phil in High Energy Physics, University of the Punjab
GitHub: [AtifAli-developer](https://github.com/AtifAli-developer)
