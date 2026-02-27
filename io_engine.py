"""
io_engine.py
Core Input-Output calculation engine.
Methodology: Statistics Canada, Table 36-10-0594-01, Type B Multipliers (2019)
"""

import pandas as pd
import numpy as np

IO_MULTIPLIERS = {
    "Construction": {
        "output_multiplier": 1.63, "gdp_multiplier": 0.71,
        "employment_multiplier": 9.2, "labour_income_multiplier": 0.44,
        "indirect_share": 0.28, "induced_share": 0.19,
    },
    "Manufacturing": {
        "output_multiplier": 1.84, "gdp_multiplier": 0.65,
        "employment_multiplier": 7.8, "labour_income_multiplier": 0.40,
        "indirect_share": 0.35, "induced_share": 0.17,
    },
    "Professional & Technical Services": {
        "output_multiplier": 1.58, "gdp_multiplier": 0.79,
        "employment_multiplier": 11.4, "labour_income_multiplier": 0.56,
        "indirect_share": 0.22, "induced_share": 0.21,
    },
    "Transportation & Warehousing": {
        "output_multiplier": 1.71, "gdp_multiplier": 0.68,
        "employment_multiplier": 8.9, "labour_income_multiplier": 0.46,
        "indirect_share": 0.30, "induced_share": 0.18,
    },
    "Mining, Oil & Gas": {
        "output_multiplier": 1.91, "gdp_multiplier": 0.58,
        "employment_multiplier": 5.1, "labour_income_multiplier": 0.33,
        "indirect_share": 0.42, "induced_share": 0.14,
    },
    "Finance & Insurance": {
        "output_multiplier": 1.55, "gdp_multiplier": 0.82,
        "employment_multiplier": 10.1, "labour_income_multiplier": 0.51,
        "indirect_share": 0.20, "induced_share": 0.22,
    },
    "Retail & Wholesale Trade": {
        "output_multiplier": 1.62, "gdp_multiplier": 0.74,
        "employment_multiplier": 13.2, "labour_income_multiplier": 0.43,
        "indirect_share": 0.24, "induced_share": 0.24,
    },
    "Health & Social Services": {
        "output_multiplier": 1.52, "gdp_multiplier": 0.76,
        "employment_multiplier": 15.8, "labour_income_multiplier": 0.58,
        "indirect_share": 0.19, "induced_share": 0.23,
    },
}

DOWNSTREAM = {
    "Construction": {
        "Manufacturing": 0.28, "Professional & Technical Services": 0.22,
        "Retail & Wholesale Trade": 0.18, "Transportation & Warehousing": 0.14,
        "Finance & Insurance": 0.10, "Health & Social Services": 0.08,
    },
    "Manufacturing": {
        "Mining, Oil & Gas": 0.25, "Transportation & Warehousing": 0.22,
        "Professional & Technical Services": 0.18, "Retail & Wholesale Trade": 0.15,
        "Finance & Insurance": 0.12, "Health & Social Services": 0.08,
    },
    "Professional & Technical Services": {
        "Finance & Insurance": 0.28, "Retail & Wholesale Trade": 0.22,
        "Health & Social Services": 0.20, "Transportation & Warehousing": 0.16,
        "Construction": 0.14,
    },
    "Transportation & Warehousing": {
        "Manufacturing": 0.24, "Retail & Wholesale Trade": 0.22,
        "Finance & Insurance": 0.20, "Professional & Technical Services": 0.18,
        "Health & Social Services": 0.16,
    },
    "Finance & Insurance": {
        "Professional & Technical Services": 0.30, "Retail & Wholesale Trade": 0.25,
        "Health & Social Services": 0.22, "Transportation & Warehousing": 0.23,
    },
    "Mining, Oil & Gas": {
        "Manufacturing": 0.30, "Transportation & Warehousing": 0.25,
        "Professional & Technical Services": 0.25, "Finance & Insurance": 0.20,
    },
    "Retail & Wholesale Trade": {
        "Transportation & Warehousing": 0.30, "Finance & Insurance": 0.25,
        "Professional & Technical Services": 0.25, "Health & Social Services": 0.20,
    },
    "Health & Social Services": {
        "Professional & Technical Services": 0.30, "Retail & Wholesale Trade": 0.28,
        "Finance & Insurance": 0.22, "Construction": 0.20,
    },
}

PRESET_PROJECTS = {
    "Ontario Transit Expansion — GO Rail Corridor": {
        "province": "Ontario",
        "default_investment": 750,
        "description": "GO Rail station expansion and service frequency improvements across the Greater Toronto Area.",
        "client": "Metrolinx / Province of Ontario",
        "expenditure_profile": {
            "Construction": 0.52,
            "Manufacturing": 0.18,
            "Professional & Technical Services": 0.14,
            "Transportation & Warehousing": 0.10,
            "Finance & Insurance": 0.06,
        },
    },
    "BC Affordable Housing Initiative": {
        "province": "British Columbia",
        "default_investment": 620,
        "description": "Construction of 2,400 affordable rental units across 8 Metro Vancouver municipalities.",
        "client": "BC Housing / Province of BC",
        "expenditure_profile": {
            "Construction": 0.65,
            "Professional & Technical Services": 0.15,
            "Finance & Insurance": 0.12,
            "Retail & Wholesale Trade": 0.08,
        },
    },
    "Alberta Wind Farm Cluster": {
        "province": "Alberta",
        "default_investment": 1200,
        "description": "500MW wind energy development replacing coal generation in central Alberta.",
        "client": "Alberta Energy / AUC",
        "expenditure_profile": {
            "Construction": 0.45,
            "Manufacturing": 0.28,
            "Professional & Technical Services": 0.12,
            "Transportation & Warehousing": 0.10,
            "Finance & Insurance": 0.05,
        },
    },
    "Quebec Digital Infrastructure Fund": {
        "province": "Quebec",
        "default_investment": 400,
        "description": "Province-wide broadband expansion and data centre development in rural Quebec.",
        "client": "Investissement Quebec",
        "expenditure_profile": {
            "Professional & Technical Services": 0.42,
            "Construction": 0.28,
            "Manufacturing": 0.16,
            "Finance & Insurance": 0.14,
        },
    },
}


def run_io_model(investment_m, expenditure_profile):
    multipliers = pd.DataFrame(IO_MULTIPLIERS).T
    results = []

    for sector, share in expenditure_profile.items():
        direct_spend = investment_m * share
        m = multipliers.loc[sector]

        total_output  = direct_spend * m["output_multiplier"]
        ripple_output = total_output - direct_spend
        indirect_out  = ripple_output * m["indirect_share"]
        induced_out   = ripple_output * m["induced_share"]

        total_gdp   = direct_spend * m["gdp_multiplier"]
        ripple_gdp  = total_gdp * (m["output_multiplier"] - 1) / m["output_multiplier"]
        direct_gdp  = total_gdp - ripple_gdp
        indirect_gdp = ripple_gdp * m["indirect_share"]
        induced_gdp  = ripple_gdp * m["induced_share"]

        total_jobs   = direct_spend * m["employment_multiplier"]
        direct_jobs  = total_jobs / m["output_multiplier"]
        indirect_jobs = (total_jobs - direct_jobs) * m["indirect_share"]
        induced_jobs  = (total_jobs - direct_jobs) * m["induced_share"]

        total_income = direct_spend * m["labour_income_multiplier"]

        results.append({
            "sector": sector,
            "direct_spend_m": round(direct_spend, 2),
            "direct_gdp_m": round(direct_gdp, 2),
            "indirect_gdp_m": round(indirect_gdp, 2),
            "induced_gdp_m": round(induced_gdp, 2),
            "total_gdp_m": round(total_gdp, 2),
            "total_output_m": round(total_output, 2),
            "direct_jobs": round(direct_jobs),
            "indirect_jobs": round(indirect_jobs),
            "induced_jobs": round(induced_jobs),
            "total_jobs": round(total_jobs),
            "total_labour_income_m": round(total_income, 2),
        })

    df = pd.DataFrame(results).set_index("sector")

    downstream_gdp = {}
    for source_sector in df.index:
        if source_sector not in DOWNSTREAM:
            continue
        ripple = df.loc[source_sector, "indirect_gdp_m"] + df.loc[source_sector, "induced_gdp_m"]
        for recv, absorb in DOWNSTREAM[source_sector].items():
            downstream_gdp[recv] = downstream_gdp.get(recv, 0) + ripple * absorb

    sector_gdp = {}
    for s in set(list(df.index) + list(downstream_gdp.keys())):
        sector_gdp[s] = (df.loc[s, "total_gdp_m"] if s in df.index else 0) + downstream_gdp.get(s, 0)
    sector_gdp_series = pd.Series(sector_gdp).sort_values(ascending=False)

    base_gdp_mult = df["total_gdp_m"].sum() / investment_m
    base_emp_mult = df["total_jobs"].sum()  / investment_m

    sensitivity = {}
    for label, (inv_adj, mult_adj) in {
        "Low Investment (−20%)": (-0.20,  0.00),
        "Base Case":             ( 0.00,  0.00),
        "High Investment (+20%)": (+0.20, 0.00),
        "Weak Multipliers (−15%)": (0.00, -0.15),
        "Strong Multipliers (+15%)": (0.00, +0.15),
        "Pessimistic":           (-0.20, -0.15),
        "Optimistic":            (+0.20, +0.15),
    }.items():
        inv  = investment_m * (1 + inv_adj)
        gdp  = inv * base_gdp_mult * (1 + mult_adj)
        jobs = inv * base_emp_mult * (1 + mult_adj)
        sensitivity[label] = {"gdp_m": round(gdp, 1), "jobs": round(jobs)}

    totals = {
        "investment_m": investment_m,
        "total_output_m": round(df["total_output_m"].sum(), 1),
        "total_gdp_m": round(df["total_gdp_m"].sum(), 1),
        "direct_gdp_m": round(df["direct_gdp_m"].sum(), 1),
        "indirect_gdp_m": round(df["indirect_gdp_m"].sum(), 1),
        "induced_gdp_m": round(df["induced_gdp_m"].sum(), 1),
        "total_jobs": int(df["total_jobs"].sum()),
        "direct_jobs": int(df["direct_jobs"].sum()),
        "indirect_jobs": int(df["indirect_jobs"].sum()),
        "induced_jobs": int(df["induced_jobs"].sum()),
        "total_labour_income_m": round(df["total_labour_income_m"].sum(), 1),
        "gdp_multiplier": round(df["total_gdp_m"].sum() / investment_m, 3),
        "output_multiplier": round(df["total_output_m"].sum() / investment_m, 3),
        "cost_per_job": round(investment_m / df["total_jobs"].sum() * 1e6),
    }

    return {"sector_df": df, "sector_gdp": sector_gdp_series, "totals": totals, "sensitivity": sensitivity}
