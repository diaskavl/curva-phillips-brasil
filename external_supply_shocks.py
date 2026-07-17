"""Modelo separado com choques externos de oferta sugeridos pelo orientador.

Controles adicionais: Brent, inflacao dos EUA e indice agricola do Banco Mundial.
As tres variaveis entram como variacoes acumuladas em 12 meses.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import matplotlib.pyplot as plt
from statsmodels.stats.outliers_influence import variance_inflation_factor

from estimate_phillips import coefficient_table, diagnostic_table, fit_table


COMMON = ["inflation_lag1", "expected_ipca_12m_lag1"]
EXTERNAL = ["brent_yoy", "us_inflation_yoy", "agriculture_index_yoy"]
DOMESTIC_CONTROLS = ["fx_depreciation_yoy", "monitored_inflation_yoy"]
SPECS = {
    "oferta_externa_produto": COMMON + ["output_gap"] + EXTERNAL,
    "oferta_externa_desemprego": COMMON + ["unemployment_gap"] + EXTERNAL,
    "oferta_completa_produto": COMMON + ["output_gap"] + DOMESTIC_CONTROLS + EXTERNAL,
    "oferta_completa_desemprego": COMMON + ["unemployment_gap"] + DOMESTIC_CONTROLS + EXTERNAL,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quarterly-data", type=Path,
                        default=Path("data/raw/phillips_quarterly.csv"))
    parser.add_argument("--pink-sheet", type=Path,
                        default=Path("data/raw/world_bank_pink_sheet_monthly.xlsx"))
    parser.add_argument("--us-cpi", type=Path,
                        default=Path("data/raw/us_cpi_cpiaucsl.csv"))
    parser.add_argument("--output", type=Path,
                        default=Path("outputs/external_supply_shocks"))
    return parser.parse_args()


def world_bank_monthly(path: Path) -> pd.DataFrame:
    prices = pd.read_excel(path, sheet_name="Monthly Prices", header=4)
    brent = prices[[prices.columns[0], "Crude oil, Brent"]].copy()
    brent.columns = ["month", "brent_usd_bbl"]

    indices = pd.read_excel(path, sheet_name="Monthly Indices", header=None)
    agriculture = indices.iloc[9:, [0, 4]].copy()
    agriculture.columns = ["month", "agriculture_index"]

    monthly = brent.merge(agriculture, on="month", how="inner")
    monthly["date"] = pd.to_datetime(
        monthly["month"].astype(str).str.replace("M", "-"), format="%Y-%m")
    for column in ["brent_usd_bbl", "agriculture_index"]:
        monthly[column] = pd.to_numeric(monthly[column], errors="coerce")
    return monthly[["date", "brent_usd_bbl", "agriculture_index"]].dropna()


def external_quarterly(pink_sheet: Path, us_cpi_path: Path) -> pd.DataFrame:
    commodities = world_bank_monthly(pink_sheet)
    commodities["quarter"] = commodities["date"].dt.to_period("Q")
    commodity_q = commodities.groupby("quarter")[["brent_usd_bbl", "agriculture_index"]].mean()

    us = pd.read_csv(us_cpi_path, parse_dates=["observation_date"])
    us["CPIAUCSL"] = pd.to_numeric(us["CPIAUCSL"], errors="coerce")
    us["quarter"] = us["observation_date"].dt.to_period("Q")
    us_q = us.groupby("quarter")["CPIAUCSL"].mean().rename("us_cpi_index")

    external = commodity_q.join(us_q, how="inner").sort_index()
    external["brent_yoy"] = 100 * external["brent_usd_bbl"].pct_change(4)
    external["agriculture_index_yoy"] = 100 * external["agriculture_index"].pct_change(4)
    external["us_inflation_yoy"] = 100 * external["us_cpi_index"].pct_change(4)
    return external.reset_index()


def prepare_data(quarterly_path: Path, pink_sheet: Path, us_cpi: Path) -> pd.DataFrame:
    df = pd.read_csv(quarterly_path)
    df["quarter"] = pd.PeriodIndex(df["quarter"], freq="Q")
    df = df.sort_values("quarter").reset_index(drop=True)
    df["expected_ipca_12m_lag1"] = df["expected_ipca_12m"].shift(1)
    return df.merge(external_quarterly(pink_sheet, us_cpi), on="quarter", how="left")


def fit_all(df: pd.DataFrame):
    fitted, robust, samples = {}, {}, []
    for name, regressors in SPECS.items():
        columns = ["inflation_yoy", *regressors]
        sample = df[["quarter", *columns]].dropna()
        x = sm.add_constant(sample[regressors], has_constant="add")
        fitted[name] = sm.OLS(sample["inflation_yoy"], x).fit()
        robust[name] = fitted[name].get_robustcov_results(
            cov_type="HAC", maxlags=4, use_correction=True)
        samples.append({"model": name, "first_quarter": str(sample.quarter.iloc[0]),
                        "last_quarter": str(sample.quarter.iloc[-1]), "n": len(sample)})
    return fitted, robust, pd.DataFrame(samples)


def vif_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for name in ["oferta_completa_produto", "oferta_completa_desemprego"]:
        sample = df[SPECS[name]].dropna()
        x = sm.add_constant(sample, has_constant="add")
        for i, variable in enumerate(x.columns):
            if variable != "const":
                rows.append({"model": name, "variable": variable,
                             "vif": variance_inflation_factor(x.to_numpy(), i)})
    return pd.DataFrame(rows)


def style_time_axis(ax, labels: pd.Series) -> None:
    positions = np.arange(len(labels))
    step = 4
    ax.set_xticks(positions[::step])
    ax.set_xticklabels(labels.iloc[::step], rotation=45, ha="right")
    ax.grid(alpha=0.2)


def save_plots(df: pd.DataFrame, fitted, robust, output: Path) -> None:
    plot_dir = output / "graficos"
    plot_dir.mkdir(parents=True, exist_ok=True)
    sample = df.dropna(subset=["inflation_yoy", *SPECS["oferta_completa_produto"]]).copy()
    labels = sample["quarter"].astype(str).reset_index(drop=True)
    x = np.arange(len(sample))

    # Choques externos em variacao acumulada em 12 meses.
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(x, sample["brent_yoy"], label="Brent", linewidth=1.4)
    ax.plot(x, sample["agriculture_index_yoy"], label="Commodities agrícolas", linewidth=1.6)
    ax.plot(x, sample["us_inflation_yoy"], label="Inflação dos EUA", linewidth=1.4)
    ax.axhline(0, color="black", linewidth=0.7)
    ax.set_title("Choques externos de oferta — variação em 12 meses")
    ax.set_ylabel("%")
    ax.legend(frameon=False, ncol=3)
    style_time_axis(ax, labels)
    fig.tight_layout()
    fig.savefig(plot_dir / "01_choques_externos_12m.png", dpi=180)
    plt.close(fig)

    # Versao padronizada para comparar series com volatilidades muito diferentes.
    fig, ax = plt.subplots(figsize=(11, 5.5))
    standardized = sample[["brent_yoy", "agriculture_index_yoy", "us_inflation_yoy"]].apply(
        lambda series: (series - series.mean()) / series.std()
    )
    ax.plot(x, standardized["brent_yoy"], label="Brent", linewidth=1.4)
    ax.plot(x, standardized["agriculture_index_yoy"], label="Commodities agrícolas", linewidth=1.6)
    ax.plot(x, standardized["us_inflation_yoy"], label="Inflação dos EUA", linewidth=1.4)
    ax.axhline(0, color="black", linewidth=0.7)
    ax.set_title("Choques externos padronizados")
    ax.set_ylabel("Desvios-padrão em relação à média")
    ax.legend(frameon=False, ncol=3)
    style_time_axis(ax, labels)
    fig.tight_layout()
    fig.savefig(plot_dir / "01b_choques_externos_padronizados.png", dpi=180)
    plt.close(fig)

    # Comparacao temporal entre inflacao brasileira e indice agricola.
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(x, sample["inflation_yoy"], label="IPCA Brasil", color="black", linewidth=1.8)
    ax.plot(x, sample["agriculture_index_yoy"], label="Índice agrícola", color="#2a9d8f", linewidth=1.5)
    ax.axhline(0, color="grey", linewidth=0.7)
    ax.set_title("Inflação brasileira e preços agrícolas internacionais")
    ax.set_ylabel("Variação em 12 meses (%)")
    ax.legend(frameon=False)
    style_time_axis(ax, labels)
    fig.tight_layout()
    fig.savefig(plot_dir / "02_ipca_e_indice_agricola.png", dpi=180)
    plt.close(fig)

    # Valores observados e ajustados pelo modelo completo com hiato do produto.
    model_name = "oferta_completa_produto"
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(x, sample["inflation_yoy"], label="Observada", color="black", linewidth=1.8)
    ax.plot(x, fitted[model_name].fittedvalues.to_numpy(), label="Ajustada", color="#e76f51", linewidth=1.5)
    ax.set_title("IPCA observado e ajustado — modelo completo com produto")
    ax.set_ylabel("Inflação em 12 meses (%)")
    ax.legend(frameon=False)
    style_time_axis(ax, labels)
    fig.tight_layout()
    fig.savefig(plot_dir / "03_ipca_observado_ajustado.png", dpi=180)
    plt.close(fig)

    # Coeficientes e intervalos de confianca HAC do modelo completo.
    model = fitted[model_name]
    hac = robust[model_name]
    names = list(model.params.index)[1:]
    estimates = np.asarray(hac.params)[1:]
    intervals = np.asarray(hac.conf_int())[1:]
    errors = np.vstack([estimates - intervals[:, 0], intervals[:, 1] - estimates])
    readable = {
        "inflation_lag1": "Inflação defasada",
        "expected_ipca_12m_lag1": "Expectativa defasada",
        "output_gap": "Hiato do produto",
        "fx_depreciation_yoy": "Câmbio",
        "monitored_inflation_yoy": "Administrados",
        "brent_yoy": "Brent",
        "us_inflation_yoy": "Inflação EUA",
        "agriculture_index_yoy": "Índice agrícola",
    }
    fig, ax = plt.subplots(figsize=(9, 5.8))
    y = np.arange(len(names))
    ax.errorbar(estimates, y, xerr=errors, fmt="o", color="#264653", capsize=4)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_yticks(y, [readable[n] for n in names])
    ax.invert_yaxis()
    ax.set_title("Coeficientes e intervalos de confiança HAC de 95%")
    ax.set_xlabel("Coeficiente estimado")
    ax.grid(axis="x", alpha=0.2)
    fig.tight_layout()
    fig.savefig(plot_dir / "04_coeficientes_hac.png", dpi=180)
    plt.close(fig)

    # Relacao parcial: remove dos dois eixos a influencia dos demais regressores.
    target = "agriculture_index_yoy"
    controls = [v for v in SPECS[model_name] if v != target]
    control_matrix = sm.add_constant(sample[controls], has_constant="add")
    y_resid = sm.OLS(sample["inflation_yoy"], control_matrix).fit().resid
    x_resid = sm.OLS(sample[target], control_matrix).fit().resid
    slope = sm.OLS(y_resid, sm.add_constant(x_resid)).fit()
    grid = np.linspace(x_resid.min(), x_resid.max(), 100)
    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    ax.scatter(x_resid, y_resid, alpha=0.7, color="#2a9d8f")
    ax.plot(grid, slope.params.iloc[0] + slope.params.iloc[1] * grid,
            color="#e76f51", linewidth=2)
    ax.axhline(0, color="grey", linewidth=0.6)
    ax.axvline(0, color="grey", linewidth=0.6)
    ax.set_title("Relação parcial entre índice agrícola e IPCA")
    ax.set_xlabel("Índice agrícola após controles")
    ax.set_ylabel("IPCA após controles")
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(plot_dir / "05_relacao_parcial_indice_agricola.png", dpi=180)
    plt.close(fig)


def main() -> None:
    args = parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    df = prepare_data(args.quarterly_data, args.pink_sheet, args.us_cpi)
    fitted, robust, samples = fit_all(df)

    coefficient_table(fitted, robust).to_csv(args.output / "coeficientes_choques_externos.csv", index=False)
    fit_table(fitted).to_csv(args.output / "ajuste_choques_externos.csv", index=False)
    diagnostic_table(fitted).to_csv(args.output / "diagnosticos_choques_externos.csv", index=False)
    vif_table(df).to_csv(args.output / "vif_choques_externos.csv", index=False)
    samples.to_csv(args.output / "amostras_choques_externos.csv", index=False)

    series = df[["quarter", "brent_usd_bbl", "brent_yoy", "us_cpi_index",
                 "us_inflation_yoy", "agriculture_index", "agriculture_index_yoy"]].copy()
    series["quarter"] = series["quarter"].astype(str)
    series.to_csv(args.output / "series_choques_externos.csv", index=False)
    for name, result in robust.items():
        (args.output / f"resumo_{name}.txt").write_text(
            result.summary().as_text(), encoding="utf-8")
    save_plots(df, fitted, robust, args.output)
    print(f"Modelos de oferta concluidos; resultados em {args.output.resolve()}")


if __name__ == "__main__":
    main()
