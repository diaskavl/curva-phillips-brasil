"""Estimacoes iniciais da Curva de Phillips hibrida para o Brasil.

O script estima especificacoes alternativas por MQO e calcula erros-padrao
HAC/Newey-West. Os resultados sao associacoes condicionais, nao efeitos causais.
"""

from __future__ import annotations

import argparse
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
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.stats.stattools import durbin_watson, jarque_bera


DEPENDENT = "inflation_yoy"
COMMON = ["inflation_lag1", "expected_ipca_12m"]
CONTROLS = ["fx_depreciation_yoy", "monitored_inflation_yoy"]
MODEL_SPECS = {
    "produto_core": COMMON + ["output_gap"],
    "produto_ampliado": COMMON + ["output_gap"] + CONTROLS,
    "desemprego_core": COMMON + ["unemployment_gap"],
    "desemprego_ampliado": COMMON + ["unemployment_gap"] + CONTROLS,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data",
        type=Path,
        default=Path("data/raw/phillips_model_sample.csv"),
        help="CSV com a amostra de modelagem.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("outputs"),
        help="Diretorio dos resultados.",
    )
    parser.add_argument(
        "--hac-lags",
        type=int,
        default=4,
        help="Numero de defasagens no estimador HAC (padrao: 4).",
    )
    return parser.parse_args()


def load_and_validate(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    required = {"quarter", DEPENDENT, *(v for x in MODEL_SPECS.values() for v in x)}
    missing_columns = sorted(required.difference(df.columns))
    if missing_columns:
        raise ValueError(f"Colunas ausentes: {missing_columns}")
    if df["quarter"].duplicated().any():
        raise ValueError("Ha trimestres duplicados na base.")

    df["quarter"] = pd.PeriodIndex(df["quarter"], freq="Q")
    df = df.sort_values("quarter").reset_index(drop=True)
    expected = pd.period_range(df["quarter"].min(), df["quarter"].max(), freq="Q")
    if not df["quarter"].equals(pd.Series(expected, name="quarter")):
        raise ValueError("A serie possui lacunas na sequencia trimestral.")
    if df[list(required - {"quarter"})].isna().any().any():
        raise ValueError("A amostra de modelagem contem valores ausentes.")
    if not np.isfinite(df[list(required - {"quarter"})].to_numpy()).all():
        raise ValueError("A amostra contem valores numericos nao finitos.")
    return df


def fit_models(df: pd.DataFrame, hac_lags: int):
    fitted = {}
    robust = {}
    for name, regressors in MODEL_SPECS.items():
        x = sm.add_constant(df[regressors], has_constant="add")
        model = sm.OLS(df[DEPENDENT], x).fit()
        fitted[name] = model
        robust[name] = model.get_robustcov_results(
            cov_type="HAC", maxlags=hac_lags, use_correction=True
        )
    return fitted, robust


def coefficient_table(fitted, robust) -> pd.DataFrame:
    rows = []
    for model_name, model in fitted.items():
        hac = robust[model_name]
        for i, variable in enumerate(model.params.index):
            rows.append(
                {
                    "model": model_name,
                    "variable": variable,
                    "coefficient": model.params.iloc[i],
                    "std_error_hac": hac.bse[i],
                    "t_hac": hac.tvalues[i],
                    "p_value_hac": hac.pvalues[i],
                    "ci_95_low_hac": hac.conf_int()[i, 0],
                    "ci_95_high_hac": hac.conf_int()[i, 1],
                }
            )
    return pd.DataFrame(rows)


def fit_table(fitted) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "model": name,
                "n": int(model.nobs),
                "r_squared": model.rsquared,
                "adjusted_r_squared": model.rsquared_adj,
                "aic": model.aic,
                "bic": model.bic,
            }
            for name, model in fitted.items()
        ]
    )


def diagnostic_table(fitted) -> pd.DataFrame:
    rows = []
    for name, model in fitted.items():
        bg_lm, bg_p, _, _ = acorr_breusch_godfrey(model, nlags=4)
        bp_lm, bp_p, _, _ = het_breuschpagan(model.resid, model.model.exog)
        jb, jb_p, skew, kurtosis = jarque_bera(model.resid)
        reset = linear_reset(model, power=2, use_f=True)
        rows.append(
            {
                "model": name,
                "durbin_watson": durbin_watson(model.resid),
                "bg_lm_lag4": bg_lm,
                "bg_p_value": bg_p,
                "breusch_pagan_lm": bp_lm,
                "breusch_pagan_p_value": bp_p,
                "jarque_bera": jb,
                "jarque_bera_p_value": jb_p,
                "residual_skewness": skew,
                "residual_kurtosis": kurtosis,
                "reset_f": float(reset.fvalue),
                "reset_p_value": float(reset.pvalue),
            }
        )
    return pd.DataFrame(rows)


def vif_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for model_name in ("produto_ampliado", "desemprego_ampliado"):
        regressors = MODEL_SPECS[model_name]
        x = sm.add_constant(df[regressors], has_constant="add")
        for i, variable in enumerate(x.columns):
            if variable != "const":
                rows.append(
                    {
                        "model": model_name,
                        "variable": variable,
                        "vif": variance_inflation_factor(x.to_numpy(), i),
                    }
                )
    return pd.DataFrame(rows)


def save_plots(df: pd.DataFrame, fitted, output: Path) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
    x = df["quarter"].astype(str)
    for ax, name in zip(axes, ("produto_ampliado", "desemprego_ampliado")):
        ax.plot(x, df[DEPENDENT], label="Observada", color="black", linewidth=1.5)
        ax.plot(x, fitted[name].fittedvalues, label="Ajustada", linewidth=1.3)
        ax.axhline(0, color="grey", linewidth=0.5)
        ax.set_title(name.replace("_", " ").title())
        ax.set_ylabel("Inflacao em 12 meses (%)")
        ax.legend(frameon=False)
        ax.grid(alpha=0.2)
    axes[-1].tick_params(axis="x", rotation=90, labelsize=7)
    fig.tight_layout()
    fig.savefig(output / "inflacao_observada_ajustada.png", dpi=180)
    plt.close(fig)


def main() -> None:
    args = parse_args()
    if args.hac_lags < 0:
        raise ValueError("--hac-lags deve ser nao negativo.")
    args.output.mkdir(parents=True, exist_ok=True)
    df = load_and_validate(args.data)
    fitted, robust = fit_models(df, args.hac_lags)

    numeric = df.select_dtypes(include="number")
    numeric.describe().T.to_csv(args.output / "estatisticas_descritivas.csv")
    numeric.corr().to_csv(args.output / "correlacoes.csv")
    coefficient_table(fitted, robust).to_csv(
        args.output / "coeficientes_hac.csv", index=False
    )
    fit_table(fitted).to_csv(args.output / "ajuste_modelos.csv", index=False)
    diagnostic_table(fitted).to_csv(args.output / "diagnosticos.csv", index=False)
    vif_table(df).to_csv(args.output / "vif.csv", index=False)

    for name, result in robust.items():
        (args.output / f"resumo_{name}.txt").write_text(
            result.summary().as_text(), encoding="utf-8"
        )
    save_plots(df, fitted, args.output)
    print(f"Concluido: {len(df)} observacoes; resultados em {args.output.resolve()}")


if __name__ == "__main__":
    main()

