# Background: wind turbines and SCADA data

## 1. How a wind turbine works
A wind turbine converts the kinetic energy of wind into electrical energy. Wind causes the turbine blades to rotate, which turns a rotor connected to a generator. The generator converts this mechanical energy into electrical power. The amount of electricity generated depends on wind speed, blade rotation, and turbine efficiency. 
## 2. Power in the wind and the Betz limit
The Power in the wind depends on density of wind ($\rho$) in $\text{kg/m}^3$, Rotor swept area (A) in $\text{m}^2$ and speed of wind (v) in $m/s$.  

$$P_{\text{wind}} = \frac{1}{2} \rho A v^3$$

However, a turbine cannot extract all the available wind energy. According to the Betz limit, the maximum theoretical efficiency of a wind turbine is approximately 59.3%.
## 3. The power curve and turbine control
The power curve shows how a wind turbine's electrical power output changes with wind speed. The turbine controller aims to maximize energy production while protecting the machine from strong winds.

It has four operating regions:

- **Below cut-in:** No electricity is generated.
- **Below rated:** Power output increases with wind speed.
- **Rated region:** Power remains constant.
- **Above cut-out:** The turbine shuts down for safety.
## 4. What influences power (wind, density, turbulence, wakes)
Wind turbine power output depends on several factors. **Wind** speed is the most important because power increases with the cube of wind speed. **Air density** also affects power: denser air provides more energy. **Turbulence** causes fluctuations in wind speed, while **wake effects** occur when one turbine reduces wind speed and increases turbulence for turbines behind it.
## 5. SCADA data and status logs in the Kelmarsh dataset

### Dataset
- **Source:** Kelmarsh wind farm data, published by Cubico Sustainable Investments
  on Zenodo (https://zenodo.org/records/16807551) under the CC-BY-4.0 licence.
- **Wind farm:** Kelmarsh, Northamptonshire, England — 6 turbines of type Senvion MM92.
- **Years used:** 2019 (model training) and 2020 (model testing).

### Turbine details (from `Kelmarsh_WT_static.csv`)
All six turbines are Senvion MM92 with a rated power of 2,050 kW and a rotor
diameter of 92 m. They started commercial operation on 15 April 2016.

| Turbine    | Hub height (m) | Latitude  | Longitude | Ground elevation (m) |
|------------|----------------|-----------|-----------|----------------------|
| Kelmarsh 1 | 78.5 | 52.400604 | -0.947133 | 145.6 |
| Kelmarsh 2 | 78.5 | 52.402551 | -0.949527 | 156.6 |
| Kelmarsh 3 | 68.5 | 52.403834 | -0.944190 | 153.5 |
| Kelmarsh 4 | 78.5 | 52.398781 | -0.941150 | 146.3 |
| Kelmarsh 5 | 78.5 | 52.402308 | -0.940537 | 142.9 |
| Kelmarsh 6 | 68.5 | 52.400687 | -0.936093 | 135.0 |

Turbines 3 and 6 have a 10 m lower hub height than the others.

### What the SCADA data contain
The turbine sensors measure continuously, but the SCADA system stores only a summary
every 10 minutes. For each signal it saves the mean, minimum, maximum and standard
deviation over that interval. One row therefore describes one turbine during one
10-minute period, which gives 52,560 rows per turbine for a full year.

### Files
- `Turbine_Data_Kelmarsh_<n>_...csv` — one file per turbine and year with the
  10-minute values of all sensors (about 300 columns).
- `Status_Kelmarsh_<n>_...csv` — one file per turbine and year with a log of events
  such as stops, faults, maintenance and power limitations, each with a start time,
  an end time or duration, and a status message.

### Signals used in this project
| Column name in file | Unit | Meaning |
|---------------------|------|---------|
| `Date and time` | – | Timestamp of the 10-minute interval |
| `Wind speed (m/s)` | m/s | Mean wind speed measured on the nacelle |
| `Wind speed, Standard deviation (m/s)` | m/s | Gustiness; used for turbulence intensity |
| `Wind direction (°)` | ° | Direction the wind comes from (0° = north) |
| `Nacelle position (°)` | ° | Direction the turbine is facing |
| `Power (kW)` | kW | Mean electrical power produced |
| `Rotor speed (RPM)` | rpm | Rotation speed of the blades |
| `Blade angle (pitch position) A (°)` | ° | Pitch angle of blade A (~0° normal operation, ~90° stopped) |
| `Nacelle ambient temperature (°C)` | °C | Outside air temperature; used for air density |
| `Gear oil temperature (°C)` | °C | Gearbox health indicator |
| `Generator bearing front temperature (°C)` | °C | Generator health indicator |

### Columns kept for comparison only
Some columns are calculated by the operator's software, partly from power itself.
They are not used as model inputs (to avoid data leakage), but they are useful to
check my own results:
- `Density adjusted wind speed (m/s)` — compare with my own air-density correction
- `Potential power default PC (kW)` — expected power from the manufacturer's power curve
- `Lost Production to Downtime (kWh)` and `Lost Production to Curtailment (Total) (kWh)`
  — compare with my own lost-energy estimate
- `Wind speed Sensor 1 (m/s)` and `Wind speed Sensor 2 (m/s)` — two anemometers;
  a large difference may indicate a faulty sensor

### Notes
- Most of the ~300 columns are statistics (mean, min, max, standard deviation)
  of the same sensors, or values calculated by the operator's software.
- The data provider states that not all signals are available for the whole period,
  so missing values must be handled during cleaning (Phase 3).
- The pitch angle is recorded separately for blades A, B and C; normally they move
  together, so blade A is used. Comparing A, B and C is a simple data-quality check.
- The site lies about 135–157 m above sea level, so air pressure and air density are
  slightly lower than at sea level (about 99.5 kPa instead of 101.3 kPa).
## 6. Why a turbine can produce less than expected

A turbine produces less than its power curve predicts for four main reasons.
**Downtime:** the turbine is stopped by a fault or maintenance although the wind is strong enough.
**Curtailment:** power is limited on purpose, e.g. for the grid, noise, shadow, or bat and bird protection.
**Underperformance:** the turbine runs but less efficiently, e.g. due to a wrong pitch or yaw angle, dirty or eroded blades, or a component that is getting worse.
**Wind conditions:** wakes from other turbines, low air density and high turbulence reduce the available power.
Measurement errors, such as a faulty anemometer, can also make a turbine *look* worse than it is.
## 7. Open questions for the analysis

- At which wind speed do the Kelmarsh turbines really reach rated power (2,050 kW)?
  My ideal power curve (C_p = 0.45) reaches it at about 10–11 m/s. *(Phase 4–5)*
- Do Kelmarsh 3 and 6 (hub height 68.5 m) see lower wind speeds and produce
  less energy than the turbines at 78.5 m? *(Phase 4)*
- How much does air density (site elevation about 145 m, seasonal temperature)
  change the power at a given wind speed? *(Phase 3–4)*
- How much more energy do the turbines produce in winter than in summer? *(Phase 4)*
- How accurately can machine learning predict power from wind conditions,
  and is it better than the manufacturer's power curve? *(Phase 5)*
- Can the turbine's operating state (normal or stopped) be recognised from
  sensors other than power, such as pitch angle and rotor speed? *(Phase 6)*
- How much energy did each turbine lose to downtime and curtailment in 2020,
  and does my estimate agree with the operator's own lost-production values? *(Phase 7)*