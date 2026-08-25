# -*- coding: utf-8 -*-
"""
visualizar.py
Genera gráficos de análisis a partir de los datos limpios de
adjudicaciones DNCP 2016.
"""

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

CLEAN_PATH = "output/adjudicaciones_2016_clean.csv"
OUT_DIR = "output"

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "font.size": 10,
})


def formato_billones(x, _):
    return f"{x/1e9:,.0f} mil M"


def cargar():
    df = pd.read_csv(CLEAN_PATH, parse_dates=["fecha_publicacion"])
    return df[~df["monto_sin_definir"]]  # excluir montos sin definir para los montos


def grafico_por_categoria(df):
    top = (
        df.groupby("categoria")["monto_gs"].sum()
        .sort_values(ascending=False).head(8)
        .sort_values()
    )
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(top.index.str.slice(0, 45), top.values / 1e9, color="#c0392b")
    ax.set_xlabel("Monto adjudicado (miles de millones de Gs.)")
    ax.set_title("Monto total adjudicado por categoría — Top 8 (2016)")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/grafico_categorias.png", dpi=130)
    plt.close()
    print("Guardado: grafico_categorias.png")


def grafico_por_mes(df):
    por_mes = df.groupby("mes").agg(cantidad=("id", "count"), monto=("monto_gs", "sum"))
    meses = ["Ene","Feb","Mar","Abr","May","Jun","Jul","Ago","Sep","Oct","Nov","Dic"]

    fig, ax1 = plt.subplots(figsize=(10, 5))
    ax1.bar(meses, por_mes["cantidad"], color="#2980b9", alpha=0.8, label="Cantidad")
    ax1.set_ylabel("Cantidad de adjudicaciones", color="#2980b9")
    ax1.tick_params(axis='y', labelcolor="#2980b9")

    ax2 = ax1.twinx()
    ax2.plot(meses, por_mes["monto"] / 1e9, color="#c0392b", marker="o", linewidth=2, label="Monto")
    ax2.set_ylabel("Monto total (miles de millones Gs.)", color="#c0392b")
    ax2.tick_params(axis='y', labelcolor="#c0392b")

    plt.title("Adjudicaciones por mes: cantidad vs. monto total (2016)")
    fig.tight_layout()
    plt.savefig(f"{OUT_DIR}/grafico_mensual.png", dpi=130)
    plt.close()
    print("Guardado: grafico_mensual.png")


def grafico_top_instituciones(df):
    top = (
        df.groupby("convocante")["monto_gs"].sum()
        .sort_values(ascending=False).head(10)
        .sort_values()
    )
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(top.index.str.split(" / ").str[0].str.slice(0, 40), top.values / 1e9, color="#27ae60")
    ax.set_xlabel("Monto adjudicado (miles de millones de Gs.)")
    ax.set_title("Top 10 instituciones por monto adjudicado (2016)")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/grafico_instituciones.png", dpi=130)
    plt.close()
    print("Guardado: grafico_instituciones.png")


def grafico_antes_despues_moneda(df_raw):
    """Muestra el efecto de normalizar la moneda: comparación de conteo por moneda original."""
    fig, ax = plt.subplots(figsize=(6, 5))
    conteo = df_raw["moneda"].value_counts()
    ax.bar(conteo.index, conteo.values, color=["#2980b9", "#e67e22"])
    ax.set_title("Registros por moneda original\n(antes de normalizar a Guaraníes)")
    ax.set_ylabel("Cantidad de registros")
    for i, v in enumerate(conteo.values):
        ax.text(i, v + 50, str(v), ha="center")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/grafico_monedas.png", dpi=130)
    plt.close()
    print("Guardado: grafico_monedas.png")


if __name__ == "__main__":
    df = cargar()
    df_raw = pd.read_csv(CLEAN_PATH)
    grafico_por_categoria(df)
    grafico_por_mes(df)
    grafico_top_instituciones(df)
    grafico_antes_despues_moneda(df_raw)
