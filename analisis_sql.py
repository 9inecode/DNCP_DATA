# -*- coding: utf-8 -*-
"""
analisis_sql.py
Carga el dataset limpio en una base SQLite y ejecuta consultas SQL
de análisis sobre adjudicaciones públicas 2016 (DNCP Paraguay).
"""

import pandas as pd
import sqlite3

CLEAN_PATH = "output/adjudicaciones_2016_clean.csv"
DB_PATH = "output/dncp_2016.db"


def cargar_a_sqlite():
    df = pd.read_csv(CLEAN_PATH, parse_dates=["fecha_publicacion"])
    conn = sqlite3.connect(DB_PATH)
    df.to_sql("adjudicaciones", conn, if_exists="replace", index=False)
    print(f"{len(df)} filas cargadas en la tabla 'adjudicaciones' ({DB_PATH})")
    return conn


def ejecutar_consultas(conn):
    consultas = {
        "Monto total adjudicado por categoría (top 10)": """
            SELECT categoria,
                   COUNT(*) AS cantidad_adjudicaciones,
                   ROUND(SUM(monto_gs)) AS monto_total_gs
            FROM adjudicaciones
            WHERE monto_sin_definir = 0
            GROUP BY categoria
            ORDER BY monto_total_gs DESC
            LIMIT 10;
        """,
        "Top 10 instituciones (convocante) por monto adjudicado": """
            SELECT convocante,
                   COUNT(*) AS cantidad,
                   ROUND(SUM(monto_gs)) AS monto_total_gs
            FROM adjudicaciones
            WHERE monto_sin_definir = 0
            GROUP BY convocante
            ORDER BY monto_total_gs DESC
            LIMIT 10;
        """,
        "Adjudicaciones y monto total por mes": """
            SELECT mes,
                   COUNT(*) AS cantidad,
                   ROUND(SUM(monto_gs)) AS monto_total_gs
            FROM adjudicaciones
            WHERE monto_sin_definir = 0
            GROUP BY mes
            ORDER BY mes;
        """,
        "Distribución por tipo de procedimiento": """
            SELECT tipo_procedimiento,
                   COUNT(*) AS cantidad,
                   ROUND(AVG(monto_gs)) AS monto_promedio_gs
            FROM adjudicaciones
            WHERE monto_sin_definir = 0
            GROUP BY tipo_procedimiento
            ORDER BY cantidad DESC
            LIMIT 10;
        """,
        "Adjudicaciones marcadas como outlier por categoría": """
            SELECT categoria,
                   COUNT(*) AS cantidad_outliers,
                   ROUND(SUM(monto_gs)) AS monto_total_gs
            FROM adjudicaciones
            WHERE outlier_monto = 1
            GROUP BY categoria
            ORDER BY cantidad_outliers DESC
            LIMIT 10;
        """,
    }

    resultados = {}
    for titulo, sql in consultas.items():
        print(f"\n=== {titulo} ===")
        resultado = pd.read_sql_query(sql, conn)
        print(resultado.to_string(index=False))
        resultados[titulo] = resultado

    return resultados


if __name__ == "__main__":
    conn = cargar_a_sqlite()
    resultados = ejecutar_consultas(conn)
    conn.close()
