"""Compara Curvas de Phillips em 12 meses e em frequencia trimestral.

Alinhamento: expectativa defasada; cambio contemporaneo; inflacao trimestral
calculada pelo indice; administrados trimestrais compostos a partir do SGS 4449.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

from estimate_phillips import coefficient_table, diagnostic_table, fit_table


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quarterly-data", type=Path,
                        default=Path("data/raw/phillips_quarterly.csv"))
    parser.add_argument("--monitored-data", type=Path,
                        default=Path("data/raw/monitored_monthly_sgs4449.csv"))
    parser.add_argument("--output", type=Path,
                        default=Path("outputs/robustness_timing_frequency"))
    return parser.parse_args()


def monitored_quarterly(path: Path) -> pd.DataFrame:
    monthly = pd.read_csv(path, parse_dates=["date"])
    monthly["quarter"] = monthly["date"].dt.to_period("Q")
    counts = monthly.groupby("quarter")["monitored_inflation_mom"].count()
    incomplete = counts[counts != 3]
    if not incomplete.empty:
        raise ValueError(f"Trimestres incompletos na SGS 4449: {list(incomplete.index)}")
    return (
        monthly.groupby("quarter")["monitored_inflation_mom"]
        .apply(lambda x: 100 * (np.prod(1 + x / 100) - 1))
        .rename("monitored_inflation_qoq")
        .reset_index()
    )


def prepare_data(quarterly_path: Path, monitored_path: Path) -> pd.DataFrame:
    df = pd.read_csv(quarterly_path)
    df["quarter"] = pd.PeriodIndex(df["quarter"], freq="Q")
    df = df.sort_values("quarter").reset_index(drop=True)

    # Taxas trimestrais nao sobrepostas.
    df["inflation_qoq"] = 100 * df["ipca_index"].pct_change()
    df["inflation_qoq_lag1"] = df["inflation_qoq"].shift(1)
    df["fx_depreciation_qoq"] = 100 * df["exchange_rate"].pct_change()

    # Informacao conhecida ao final do trimestre anterior.
    df["expected_ipca_12m_lag1"] = df["expected_ipca_12m"].shift(1)
    df["expected_ipca_qoq_lag1"] = 100 * (
        (1 + df["expected_ipca_12m_lag1"] / 100) ** (1 / 4) - 1
    )
    return df.merge(monitored_quarterly(monitored_path), on="quarter", how="left")


SPECS = {
    "yoy_produto_alinhado": {
        "dependent": "inflation_yoy",
        "regressors": ["inflation_lag1", "expected_ipca_12m_lag1", "output_gap",
                       "fx_depreciation_yoy", "monitored_inflation_yoy"],
        "hac_lags": 4, "frequency": "acumulada_12_meses",
    },
    "yoy_desemprego_alinhado": {
        "dependent": "inflation_yoy",
        "regressors": ["inflation_lag1", "expected_ipca_12m_lag1", "unemployment_gap",
                       "fx_depreciation_yoy", "monitored_inflation_yoy"],
        "hac_lags": 4, "frequency": "acumulada_12_meses",
    },
    "qoq_produto_alinhado": {
        "dependent": "inflation_qoq",
        "regressors": ["inflation_qoq_lag1", "expected_ipca_qoq_lag1", "output_gap",
                       "fx_depreciation_qoq", "monitored_inflation_qoq"],
        "hac_lags": 1, "frequency": "trimestral",
    },
    "qoq_desemprego_alinhado": {
        "dependent": "inflation_qoq",
        "regressors": ["inflation_qoq_lag1", "expected_ipca_qoq_lag1", "unemployment_gap",
                       "fx_depreciation_qoq", "monitored_inflation_qoq"],
        "hac_lags": 1, "frequency": "trimestral",
    },
}


def estimate(df: pd.DataFrame):
    fitted, robust, sample_rows = {}, {}, []
    for name, spec in SPECS.items():
        columns = [spec["dependent"], *spec["regressors"]]
        sample = df[["quarter", *columns]].dropna()
        x = sm.add_constant(sample[spec["regressors"]], has_constant="add")
        fitted[name] = sm.OLS(sample[spec["dependent"]], x).fit()
        robust[name] = fitted[name].get_robustcov_results(
            cov_type="HAC", maxlags=spec["hac_lags"], use_correction=True)
        sample_rows.append({"model": name, "frequency": spec["frequency"],
                            "first_quarter": str(sample["quarter"].iloc[0]),
                            "last_quarter": str(sample["quarter"].iloc[-1]),
                            "n": len(sample), "hac_lags": spec["hac_lags"]})
    return fitted, robust, pd.DataFrame(sample_rows)


def main() -> None:
    args = parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    df = prepare_data(args.quarterly_data, args.monitored_data)
    fitted, robust, samples = estimate(df)

    coefficients = coefficient_table(fitted, robust)
    coefficients["frequency"] = coefficients["model"].map(
        {name: spec["frequency"] for name, spec in SPECS.items()})
    coefficients.to_csv(args.output / "coeficientes_comparacao.csv", index=False)
    fit_table(fitted).to_csv(args.output / "ajuste_comparacao.csv", index=False)
    diagnostic_table(fitted).to_csv(args.output / "diagnosticos_comparacao.csv", index=False)
    samples.to_csv(args.output / "amostras_e_alinhamento.csv", index=False)

    transformed = df[["quarter", "inflation_qoq", "inflation_qoq_lag1",
                      "expected_ipca_12m_lag1", "expected_ipca_qoq_lag1",
                      "fx_depreciation_qoq", "monitored_inflation_qoq"]].copy()
    transformed["quarter"] = transformed["quarter"].astype(str)
    transformed.to_csv(args.output / "series_trimestrais_construidas.csv", index=False)
    for name, result in robust.items():
        (args.output / f"resumo_{name}.txt").write_text(
            result.summary().as_text(), encoding="utf-8")
    print(f"Comparacao concluida; resultados em {args.output.resolve()}")


if __name__ == "__main__":
    main()
