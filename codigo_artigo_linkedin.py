"""Codigo de reproducao do artigo sobre a Curva de Phillips no Brasil.

Modelo central:
    IPCA_12m = constante + inflacao defasada + expectativa defasada
               + hiato do produto + cambio + precos administrados
               + Brent + inflacao dos EUA + commodities agricolas + erro

Dados brasileiros: IBGE e Banco Central do Brasil.
Choques externos: World Bank Pink Sheet e CPI-U/BLS via FRED.
Periodo da estimacao: 2012T2 a 2026T1.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.diagnostic import (
    acorr_breusch_godfrey,
    het_breuschpagan,
    linear_reset,
)
from statsmodels.stats.stattools import durbin_watson, jarque_bera


DATA = Path("data/raw")
OUTPUT = Path("outputs/codigo_artigo_linkedin")
OUTPUT.mkdir(parents=True, exist_ok=True)

REGRESSORS = [
    "inflation_lag1",
    "expected_ipca_12m_lag1",
    "output_gap",
    "fx_depreciation_yoy",
    "monitored_inflation_yoy",
    "brent_yoy",
    "us_inflation_yoy",
    "agriculture_index_yoy",
]


def load_world_bank(path: Path) -> pd.DataFrame:
    """Le Brent e indice agricola da Pink Sheet mensal."""
    prices = pd.read_excel(path, sheet_name="Monthly Prices", header=4)
    brent = prices[[prices.columns[0], "Crude oil, Brent"]].copy()
    brent.columns = ["month", "brent_usd_bbl"]

    indices = pd.read_excel(path, sheet_name="Monthly Indices", header=None)
    agriculture = indices.iloc[9:, [0, 4]].copy()
    agriculture.columns = ["month", "agriculture_index"]

    monthly = brent.merge(agriculture, on="month", how="inner")
    monthly["date"] = pd.to_datetime(
        monthly["month"].astype(str).str.replace("M", "-"), format="%Y-%m"
    )
    monthly["brent_usd_bbl"] = pd.to_numeric(
        monthly["brent_usd_bbl"], errors="coerce"
    )
    monthly["agriculture_index"] = pd.to_numeric(
        monthly["agriculture_index"], errors="coerce"
    )
    return monthly.dropna()


def build_external_controls() -> pd.DataFrame:
    """Converte as series externas mensais em variacoes trimestrais de 12 meses."""
    commodities = load_world_bank(DATA / "world_bank_pink_sheet_monthly.xlsx")
    commodities["quarter"] = commodities["date"].dt.to_period("Q")
    commodity_q = commodities.groupby("quarter")[[
        "brent_usd_bbl", "agriculture_index"
    ]].mean()

    us = pd.read_csv(DATA / "us_cpi_cpiaucsl.csv", parse_dates=["observation_date"])
    us["CPIAUCSL"] = pd.to_numeric(us["CPIAUCSL"], errors="coerce")
    us["quarter"] = us["observation_date"].dt.to_period("Q")
    us_q = us.groupby("quarter")["CPIAUCSL"].mean().rename("us_cpi_index")

    external = commodity_q.join(us_q, how="inner").sort_index()
    external["brent_yoy"] = 100 * external["brent_usd_bbl"].pct_change(4)
    external["agriculture_index_yoy"] = (
        100 * external["agriculture_index"].pct_change(4)
    )
    external["us_inflation_yoy"] = 100 * external["us_cpi_index"].pct_change(4)
    return external.reset_index()


def build_model_sample() -> pd.DataFrame:
    """Combina a base brasileira com os controles externos."""
    brazil = pd.read_csv(DATA / "phillips_quarterly.csv")
    brazil["quarter"] = pd.PeriodIndex(brazil["quarter"], freq="Q")
    brazil = brazil.sort_values("quarter").reset_index(drop=True)

    # A expectativa usada em t e aquela observada no trimestre anterior.
    brazil["expected_ipca_12m_lag1"] = brazil["expected_ipca_12m"].shift(1)
    sample = brazil.merge(build_external_controls(), on="quarter", how="left")
    return sample.dropna(subset=["inflation_yoy", *REGRESSORS]).copy()


def estimate(sample: pd.DataFrame):
    """Estima MQO e calcula erros HAC/Newey-West com quatro defasagens."""
    x = sm.add_constant(sample[REGRESSORS], has_constant="add")
    ols = sm.OLS(sample["inflation_yoy"], x).fit()
    hac = ols.get_robustcov_results(
        cov_type="HAC", maxlags=4, use_correction=True
    )
    return ols, hac


def coefficient_table(ols, hac) -> pd.DataFrame:
    ci = np.asarray(hac.conf_int())
    return pd.DataFrame({
        "variable": ols.params.index,
        "coefficient": hac.params,
        "std_error_hac": hac.bse,
        "t_hac": hac.tvalues,
        "p_value_hac": hac.pvalues,
        "ci_95_low": ci[:, 0],
        "ci_95_high": ci[:, 1],
    })


def diagnostic_table(ols) -> pd.DataFrame:
    bg_lm, bg_p, _, _ = acorr_breusch_godfrey(ols, nlags=4)
    bp_lm, bp_p, _, _ = het_breuschpagan(ols.resid, ols.model.exog)
    jb, jb_p, _, _ = jarque_bera(ols.resid)
    reset = linear_reset(ols, power=2, use_f=True)
    return pd.DataFrame([{
        "n": int(ols.nobs),
        "r_squared": ols.rsquared,
        "adjusted_r_squared": ols.rsquared_adj,
        "aic": ols.aic,
        "bic": ols.bic,
        "durbin_watson": durbin_watson(ols.resid),
        "breusch_godfrey_p": bg_p,
        "breusch_pagan_p": bp_p,
        "jarque_bera_p": jb_p,
        "reset_p": float(reset.pvalue),
    }])


def save_plots(sample: pd.DataFrame, ols, hac) -> None:
    labels = sample["quarter"].astype(str).reset_index(drop=True)
    positions = np.arange(len(sample))

    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(positions, sample["inflation_yoy"], label="IPCA observado",
            color="black", linewidth=1.8)
    ax.plot(positions, ols.fittedvalues, label="IPCA ajustado",
            color="#e76f51", linewidth=1.5)
    ax.set_xticks(positions[::4], labels.iloc[::4], rotation=45, ha="right")
    ax.set_ylabel("Inflacao em 12 meses (%)")
    ax.set_title("Curva de Phillips: inflacao observada e ajustada")
    ax.legend(frameon=False)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(OUTPUT / "inflacao_observada_ajustada.png", dpi=180)
    plt.close(fig)

    names = list(ols.params.index)[1:]
    estimates = np.asarray(hac.params)[1:]
    intervals = np.asarray(hac.conf_int())[1:]
    errors = np.vstack([estimates - intervals[:, 0], intervals[:, 1] - estimates])

    fig, ax = plt.subplots(figsize=(9, 5.8))
    y = np.arange(len(names))
    ax.errorbar(estimates, y, xerr=errors, fmt="o", capsize=4, color="#264653")
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_yticks(y, names)
    ax.invert_yaxis()
    ax.set_xlabel("Coeficiente estimado")
    ax.set_title("Coeficientes e intervalos HAC de 95%")
    ax.grid(axis="x", alpha=0.2)
    fig.tight_layout()
    fig.savefig(OUTPUT / "coeficientes_hac.png", dpi=180)
    plt.close(fig)


def main() -> None:
    sample = build_model_sample()
    ols, hac = estimate(sample)

    coefficient_table(ols, hac).to_csv(
        OUTPUT / "coeficientes_hac.csv", index=False
    )
    diagnostic_table(ols).to_csv(OUTPUT / "diagnosticos.csv", index=False)
    (OUTPUT / "resumo_modelo.txt").write_text(
        hac.summary().as_text(), encoding="utf-8"
    )
    save_plots(sample, ols, hac)

    print(hac.summary())
    print(f"\nArquivos gravados em: {OUTPUT.resolve()}")


if __name__ == "__main__":
    main()
