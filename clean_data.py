# -*- coding: utf-8 -*-
"""
clean_data.py
Pipeline de limpieza para el dataset de Adjudicaciones del Estado 2016
(Dirección Nacional de Contrataciones Públicas - DNCP, Paraguay)

Cada paso documenta el problema encontrado y la decisión tomada,
siguiendo buenas prácticas de Data Wrangling.
"""

import pandas as pd
import numpy as np

pd.set_option('display.max_columns', None)

RAW_PATH = "data/adjudicaciones_2016_raw.csv"
CLEAN_PATH = "output/adjudicaciones_2016_clean.csv"
REPORT_PATH = "output/reporte_calidad.txt"

# Tipo de cambio promedio referencial Gs./USD para el año 2016
# (usado únicamente para poder comparar montos en una sola unidad)
TASA_CAMBIO_2016 = 5700

log = []


def registrar(mensaje):
    print(mensaje)
    log.append(mensaje)


def cargar_datos():
    df = pd.read_csv(RAW_PATH)
    registrar(f"Dataset cargado: {df.shape[0]} filas, {df.shape[1]} columnas")
    return df


def limpiar_texto(df):
    """Normaliza espacios y mayúsculas en columnas de texto clave."""
    columnas_texto = ["convocante", "categoria", "tipo_procedimiento", "estado"]
    for col in columnas_texto:
        antes = df[col].nunique()
        df[col] = df[col].astype(str).str.strip()
        despues = df[col].nunique()
        if antes != despues:
            registrar(f"'{col}': se normalizaron espacios, {antes} -> {despues} valores únicos")
    return df


def normalizar_moneda(df):
    """
    Problema: los montos vienen en dos monedas distintas (Guaraníes y Dólares),
    lo que hace que sumar o comparar 'monto_total_adjudicado' directamente
    sea incorrecto.
    Decisión: crear una columna nueva 'monto_gs' con todo convertido a
    Guaraníes usando una tasa de cambio de referencia, dejando el monto
    y la moneda originales intactos para trazabilidad.
    """
    df["monto_gs"] = np.where(
        df["moneda"] == "Dólares",
        df["monto_total_adjudicado"] * TASA_CAMBIO_2016,
        df["monto_total_adjudicado"]
    )
    n_usd = (df["moneda"] == "Dólares").sum()
    registrar(f"Moneda normalizada: {n_usd} montos en USD convertidos a Gs. "
              f"(tasa referencial {TASA_CAMBIO_2016})")
    return df


def manejar_montos_cero(df):
    """
    Problema: 38 registros con monto_total_adjudicado = 0.
    Investigación: corresponden a contratos 'Por Total' sin monto fijo
    definido (comportamiento documentado del sistema DNCP, no un error
    de carga). Decisión: no se eliminan ni se imputan; se marcan con una
    columna booleana para que el análisis pueda excluirlos o no según
    el caso, sin perder el registro.
    """
    df["monto_sin_definir"] = df["monto_total_adjudicado"] <= 0
    n = df["monto_sin_definir"].sum()
    registrar(f"Montos sin definir (<=0): {n} registros marcados en 'monto_sin_definir' (no eliminados)")
    return df


def marcar_outliers(df):
    """
    Detección de outliers en monto_gs usando el método de rango
    intercuartílico (IQR). Se marcan, no se eliminan: en contrataciones
    públicas un monto extremo suele ser una obra grande legítima, no un
    error, así que la decisión de excluirlos queda para quien analice
    los datos.
    """
    q1 = df["monto_gs"].quantile(0.25)
    q3 = df["monto_gs"].quantile(0.75)
    iqr = q3 - q1
    limite_superior = q3 + 3 * iqr  # 3x IQR: criterio conservador para outliers extremos
    df["outlier_monto"] = df["monto_gs"] > limite_superior
    n = df["outlier_monto"].sum()
    registrar(f"Outliers de monto detectados (>3×IQR): {n} registros marcados en 'outlier_monto'")
    return df


def procesar_fechas(df):
    """Convierte fecha_publicacion a datetime y deriva columnas útiles para análisis."""
    df["fecha_publicacion"] = pd.to_datetime(df["fecha_publicacion"], errors="coerce")
    no_parseables = df["fecha_publicacion"].isna().sum()
    if no_parseables:
        registrar(f"Fechas no parseables: {no_parseables} (quedaron como NaT)")
    df["anio"] = df["fecha_publicacion"].dt.year
    df["mes"] = df["fecha_publicacion"].dt.month
    df["trimestre"] = df["fecha_publicacion"].dt.quarter
    registrar("Fechas parseadas y columnas 'anio', 'mes', 'trimestre' derivadas")
    return df


def manejar_nulos_con_significado(df):
    """
    Problema: 'organismo_financiador' viene vacío en ~97% de las filas.
    Investigación: no es un dato faltante por error de carga, sino que
    significa que la contratación fue financiada con fondos nacionales
    (sin organismo financiador externo como el Banco Mundial o el BID).
    Decisión: imputar con una etiqueta explícita en vez de dejar NaN,
    para que quede claro que es un valor con significado, no un vacío.
    """
    n_nulos = df["organismo_financiador"].isna().sum()
    df["organismo_financiador"] = df["organismo_financiador"].fillna("Fondos Nacionales")
    registrar(f"'organismo_financiador': {n_nulos} nulos imputados como 'Fondos Nacionales'")

    # observaciones y restricciones: nulos genuinos, se dejan como ausencia
    # de información pero se agrega una bandera legible
    for col in ["observaciones", "restricciones"]:
        df[f"tiene_{col}"] = df[col].notna()
    registrar("'observaciones' y 'restricciones': nulos conservados, "
              "se agregaron banderas 'tiene_observaciones' / 'tiene_restricciones'")
    return df


def validar_duplicados(df):
    dup_exactos = df.duplicated().sum()
    dup_id = df.duplicated(subset=["id"]).sum()
    registrar(f"Validación de duplicados: {dup_exactos} filas exactas duplicadas, "
              f"{dup_id} 'id' duplicados")
    return df


def resumen_final(df):
    registrar("\n--- Resumen final ---")
    registrar(f"Filas: {df.shape[0]} | Columnas: {df.shape[1]}")
    registrar(f"Monto total adjudicado (Gs., normalizado): {df['monto_gs'].sum():,.0f}")
    registrar(f"Instituciones (convocante) únicas: {df['convocante'].nunique()}")
    registrar(f"Categorías únicas: {df['categoria'].nunique()}")
    registrar(f"Rango de fechas: {df['fecha_publicacion'].min().date()} a "
              f"{df['fecha_publicacion'].max().date()}")


def main():
    df = cargar_datos()
    df = limpiar_texto(df)
    df = normalizar_moneda(df)
    df = manejar_montos_cero(df)
    df = marcar_outliers(df)
    df = procesar_fechas(df)
    df = manejar_nulos_con_significado(df)
    df = validar_duplicados(df)
    resumen_final(df)

    df.to_csv(CLEAN_PATH, index=False)
    registrar(f"\nDataset limpio guardado en {CLEAN_PATH}")

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(log))
    registrar(f"Reporte de calidad guardado en {REPORT_PATH}")


if __name__ == "__main__":
    main()
