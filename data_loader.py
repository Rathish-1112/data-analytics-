import pandas as pd
import numpy as np

# ── Country master list ─────────────────────────────────────────────────────
# Columns: name, iso3, region, base_twh (2000), annual_growth,
#          pop_2000_M, gdp_2000_B,
#          mix_2000 (coal, oil_gas, nuclear, hydro, wind_solar),
#          mix_shift_total (change over 2000-2024, sums to 0)
PROFILES = [
    # Asia
    ("China","CHN","Asia",1300,0.085,1262,1215,   0.68,0.19,0.01,0.11,0.01,  -0.15,-0.03,0.02,0.02,0.14),
    ("India","IND","Asia",400,0.065,1016,478,      0.62,0.20,0.02,0.14,0.02,  -0.05,-0.02,0.01,0.01,0.05),
    ("Japan","JPN","Asia",1000,-0.005,127,4888,    0.25,0.30,0.30,0.10,0.05,   0.05, 0.02,-0.25,0.02,0.16),
    ("South Korea","KOR","Asia",350,0.028,47,562,  0.35,0.35,0.20,0.02,0.08,  -0.02,-0.03,0.05,0.00,0.00),
    ("Indonesia","IDN","Asia",100,0.055,211,165,   0.50,0.35,0.00,0.13,0.02,   0.02,-0.05,0.01,0.00,0.02),
    ("Thailand","THA","Asia",90,0.040,63,122,      0.25,0.65,0.00,0.08,0.02,   0.10,-0.12,0.00,0.00,0.02),
    ("Malaysia","MYS","Asia",70,0.050,24,93,       0.10,0.75,0.00,0.14,0.01,   0.10,-0.15,0.00,0.00,0.05),
    ("Vietnam","VNM","Asia",35,0.090,79,31,        0.20,0.30,0.00,0.45,0.05,   0.20,-0.05,0.00,-0.10,-0.05),
    ("Pakistan","PAK","Asia",55,0.055,140,74,      0.05,0.45,0.01,0.38,0.11,   0.15,-0.05,0.02,-0.08,-0.04),
    ("Bangladesh","BGD","Asia",18,0.080,130,47,    0.02,0.85,0.00,0.10,0.03,   0.03,-0.10,0.00,0.00,0.07),
    ("Philippines","PHL","Asia",40,0.038,77,81,    0.30,0.45,0.00,0.18,0.07,   0.05,-0.05,0.00,-0.03,0.03),
    ("Singapore","SGP","Asia",30,0.030,4,95,       0.00,0.95,0.00,0.00,0.05,   0.00,-0.10,0.00,0.00,0.10),
    ("Kazakhstan","KAZ","Asia",75,0.020,15,19,     0.70,0.20,0.00,0.09,0.01,  -0.05, 0.02,0.01,-0.01,0.03),
    # North America
    ("United States","USA","North America",3800,0.005,282,10500, 0.38,0.30,0.20,0.08,0.04, -0.15,0.00,-0.02,0.01,0.16),
    ("Canada","CAN","North America",600,0.012,31,739,            0.15,0.25,0.15,0.42,0.03,  -0.05,0.01,0.00,0.00,0.04),
    ("Mexico","MEX","North America",200,0.028,100,688,           0.10,0.75,0.04,0.09,0.02,   0.05,-0.15,0.01,-0.01,0.10),
    # South America
    ("Brazil","BRA","South America",350,0.030,175,644,           0.02,0.25,0.02,0.68,0.03,   0.05,0.02,0.01,-0.15,0.07),
    ("Argentina","ARG","South America",95,0.020,37,284,          0.02,0.60,0.07,0.28,0.03,   0.03,0.02,0.01,-0.08,0.02),
    ("Colombia","COL","South America",45,0.030,40,100,           0.02,0.30,0.00,0.66,0.02,   0.03,0.08,0.00,-0.15,0.04),
    ("Chile","CHL","South America",40,0.030,15,76,               0.20,0.45,0.00,0.32,0.03,  -0.05,0.02,0.00,-0.10,0.13),
    # Europe
    ("Germany","DEU","Europe",570,-0.005,82,1949,  0.42,0.30,0.15,0.05,0.08,  -0.20,0.01,-0.10,0.02,0.27),
    ("France","FRA","Europe",480,0.000,59,1348,    0.05,0.20,0.68,0.15,0.02,   0.02,0.05,-0.18,-0.01,0.12),
    ("United Kingdom","GBR","Europe",380,-0.008,59,1650, 0.33,0.45,0.22,0.02,0.08, -0.28,-0.02,-0.10,0.02,0.38),
    ("Italy","ITA","Europe",300,0.005,57,1115,     0.10,0.60,0.00,0.18,0.12,   0.00,-0.12,0.00,0.02,0.10),
    ("Spain","ESP","Europe",240,0.008,40,601,      0.32,0.35,0.20,0.12,0.11,  -0.20,-0.02,-0.05,0.02,0.25),
    ("Poland","POL","Europe",155,0.010,38,172,     0.62,0.25,0.00,0.03,0.10,  -0.15,0.00,0.02,0.01,0.12),
    ("Netherlands","NLD","Europe",120,0.005,16,411,0.30,0.50,0.04,0.00,0.16,  -0.05,-0.05,0.01,0.01,0.08),
    ("Belgium","BEL","Europe",95,0.002,10,236,     0.15,0.40,0.38,0.02,0.05,  -0.05,0.05,-0.18,0.01,0.17),
    ("Sweden","SWE","Europe",150,0.003,9,239,      0.02,0.15,0.40,0.45,0.08,   0.01,0.02,-0.05,-0.05,0.07),
    ("Norway","NOR","Europe",125,0.008,4,168,      0.00,0.05,0.00,0.95,0.00,   0.00,0.01,0.00,-0.02,0.01),
    ("Austria","AUT","Europe",65,0.010,8,193,      0.08,0.45,0.00,0.42,0.05,  -0.02,0.00,0.00,-0.05,0.07),
    ("Switzerland","CHE","Europe",65,0.005,7,273,  0.01,0.12,0.40,0.55,0.02,   0.01,0.02,-0.05,-0.02,0.04),
    ("Turkey","TUR","Europe",120,0.045,64,266,     0.30,0.42,0.00,0.24,0.04,   0.05,-0.05,0.01,-0.05,0.04),
    ("Ukraine","UKR","Europe",200,-0.010,49,31,    0.40,0.30,0.25,0.05,0.00,  -0.10,0.05,-0.05,0.00,0.10),
    ("Romania","ROU","Europe",60,0.015,22,37,      0.30,0.35,0.15,0.18,0.02,  -0.10,0.00,-0.02,0.02,0.10),
    ("Czech Republic","CZE","Europe",70,0.005,10,57,0.50,0.20,0.15,0.03,0.12, -0.15,0.00,0.05,0.01,0.09),
    ("Denmark","DNK","Europe",40,-0.005,5,164,     0.45,0.30,0.00,0.01,0.24,  -0.30,-0.10,0.00,0.00,0.40),
    ("Finland","FIN","Europe",85,0.005,5,121,      0.20,0.30,0.25,0.22,0.03,  -0.08,0.00,0.02,-0.02,0.08),
    ("Greece","GRC","Europe",55,0.010,11,128,      0.45,0.42,0.00,0.10,0.03,  -0.15,-0.05,0.00,0.02,0.18),
    ("Portugal","PRT","Europe",50,0.010,10,118,    0.30,0.50,0.00,0.18,0.02,  -0.15,-0.15,0.00,0.02,0.28),
    # Middle East / Africa
    ("Saudi Arabia","SAU","Middle East",180,0.042,21,188,  0.00,0.90,0.00,0.00,0.10,  0.00,-0.15,0.00,0.00,0.15),
    ("Iran","IRN","Middle East",150,0.035,64,104,          0.02,0.88,0.00,0.08,0.02,   0.02,-0.08,0.02,-0.02,0.06),
    ("UAE","ARE","Middle East",50,0.055,3,104,             0.00,0.95,0.00,0.00,0.05,   0.00,-0.15,0.01,0.00,0.14),
    ("Iraq","IRQ","Middle East",25,0.060,23,19,            0.00,0.92,0.00,0.05,0.03,   0.00,-0.05,0.00,-0.01,0.06),
    ("Israel","ISR","Middle East",45,0.025,6,131,          0.60,0.30,0.00,0.00,0.10,  -0.30,-0.10,0.00,0.00,0.40),
    ("South Africa","ZAF","Africa",215,0.018,44,133,       0.68,0.25,0.05,0.01,0.01,  -0.08,-0.02,0.02,0.01,0.07),
    ("Egypt","EGY","Africa",80,0.040,68,100,               0.02,0.88,0.00,0.08,0.02,   0.03,-0.12,0.00,0.02,0.07),
    ("Nigeria","NGA","Africa",20,0.045,114,43,             0.00,0.80,0.00,0.18,0.02,   0.00,-0.10,0.00,0.02,0.08),
    ("Algeria","DZA","Africa",35,0.030,31,55,              0.00,0.96,0.00,0.01,0.03,   0.00,-0.10,0.00,0.00,0.10),
    ("Morocco","MAR","Africa",22,0.045,29,38,              0.40,0.45,0.00,0.10,0.05,  -0.10,-0.10,0.00,0.02,0.18),
    # Oceania
    ("Australia","AUS","Oceania",220,0.020,19,415,         0.55,0.22,0.00,0.08,0.15,  -0.20,-0.02,0.00,0.02,0.20),
    ("New Zealand","NZL","Oceania",40,0.015,4,53,          0.06,0.25,0.00,0.60,0.09,  -0.02,0.02,0.00,-0.05,0.05),
    # Russia
    ("Russia","RUS","Europe",900,0.010,147,259,            0.18,0.48,0.18,0.16,0.00,  -0.02,0.02,-0.02,0.00,0.02),
]

COLS_PROFILE = [
    "country","iso","region","base_twh","growth","pop_2000","gdp_2000",
    "c0_coal","c0_og","c0_nuc","c0_hyd","c0_ws",
    "cs_coal","cs_og","cs_nuc","cs_hyd","cs_ws",
]
ENERGY_TYPES = ["Coal","Oil & Gas","Nuclear","Hydro","Wind & Solar"]
YEARS = list(range(2000, 2025))
SPAN = len(YEARS) - 1   # 24 years


def generate_dataset() -> pd.DataFrame:
    """Build a realistic synthetic energy dataset."""
    np.random.seed(42)
    rows = []
    for p in PROFILES:
        d = dict(zip(COLS_PROFILE, p))
        for yi, year in enumerate(YEARS):
            t = yi / SPAN   # 0 → 1
            total = d["base_twh"] * ((1 + d["growth"]) ** yi)
            # Energy mix interpolation
            mix = {
                "Coal":       d["c0_coal"] + t * d["cs_coal"],
                "Oil & Gas":  d["c0_og"]   + t * d["cs_og"],
                "Nuclear":    d["c0_nuc"]  + t * d["cs_nuc"],
                "Hydro":      d["c0_hyd"]  + t * d["cs_hyd"],
                "Wind & Solar": d["c0_ws"] + t * d["cs_ws"],
            }
            # Clamp negatives and renormalize
            mix = {k: max(0.0, v) for k, v in mix.items()}
            s = sum(mix.values())
            mix = {k: v / s for k, v in mix.items()}
            # Population & GDP interpolation
            pop  = d["pop_2000"] * ((1.01) ** yi) * np.random.uniform(0.98, 1.02)
            gdp  = d["gdp_2000"] * ((1.03) ** yi) * np.random.uniform(0.97, 1.03)
            for et in ENERGY_TYPES:
                noise = np.random.uniform(0.97, 1.03)
                twh = total * mix[et] * noise
                rows.append({
                    "country":         d["country"],
                    "iso_code":        d["iso"],
                    "region":          d["region"],
                    "year":            year,
                    "energy_type":     et,
                    "consumption_twh": round(twh, 2),
                    "population_m":    round(pop, 2),
                    "gdp_billion_usd": round(gdp, 2),
                })
    df = pd.DataFrame(rows)
    # Add per-capita (kWh per person; 1 TWh = 1e9 kWh)
    df["per_capita_kwh"] = (df["consumption_twh"] * 1e9 / (df["population_m"] * 1e6)).round(1)
    return df


try:
    import streamlit as st
    @st.cache_data
    def load_data() -> pd.DataFrame:
        return generate_dataset()
except ImportError:
    def load_data() -> pd.DataFrame:
        return generate_dataset()
