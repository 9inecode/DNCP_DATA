# Análisis y Limpieza de Datos: Adjudicaciones Públicas de Paraguay (2016)

Proyecto de portafolio enfocado en **Data Wrangling, calidad de datos, SQL y
visualización**, usando datos abiertos reales de la **Dirección Nacional de
Contrataciones Públicas (DNCP)** del Paraguay — el organismo que regula todas
las compras del Estado.

Fuente de datos: [Portal de Datos Abiertos DNCP](https://www.contrataciones.gov.py/datos/)
— dataset "Adjudicaciones del Estado 2016" (10,881 registros, licencia CC BY 4.0).

## Objetivo

Tomar un dataset gubernamental real —con los problemas de calidad típicos de
datos de producción— y aplicar un proceso completo de limpieza, análisis SQL
y visualización, documentando cada decisión tomada.

## Stack utilizado

- **Python** (pandas, numpy) — limpieza y transformación
- **SQLite + SQL** — modelado y consultas de agregación
- **Matplotlib** — visualización

## Problemas de calidad encontrados y decisiones tomadas

| Problema | Hallazgo | Decisión |
|---|---|---|
| Monedas mixtas | 36 registros en USD, el resto en Guaraníes — montos no comparables directamente | Se creó `monto_gs`, convirtiendo USD a Gs. con tasa de referencia 2016, sin alterar los datos originales |
| Texto inconsistente | `tipo_procedimiento` tenía 29 valores únicos por espacios en blanco sobrantes, en realidad eran 28 | Se normalizó con `.str.strip()` en todas las columnas de texto clave |
| Montos en cero | 38 registros con `monto_total_adjudicado = 0` | Se investigó: corresponden a contratos "Por Total" sin monto fijo (comportamiento válido del sistema). Se marcaron con una bandera `monto_sin_definir` en vez de eliminarlos |
| Outliers extremos | Monto máximo de 1 billón Gs. frente a una mediana de 98 millones | Se marcaron (no eliminaron) usando el método IQR, ya que en compras públicas un monto extremo suele ser una obra legítima grande, no un error |
| Nulos con significado | `organismo_financiador` vacío en el 97% de los casos | No es un dato faltante: significa "sin financiamiento externo". Se imputó explícitamente como `"Fondos Nacionales"` |
| Nulos genuinos | `observaciones` y `restricciones` con nulos reales | Se conservaron como ausencia de información, agregando banderas booleanas (`tiene_observaciones`) para facilitar el filtrado |
| Duplicados | Se verificó por fila completa y por `id` | 0 duplicados encontrados — se documenta igual como paso de validación estándar |

## Estructura del proyecto

```
dncp-project/
├── data/
│   └── adjudicaciones_2016_raw.csv       # dataset original sin modificar
├── src/
│   ├── clean_data.py                     # pipeline de limpieza
│   ├── analisis_sql.py                   # carga a SQLite + consultas SQL
│   └── visualizar.py                     # generación de gráficos
└── output/
    ├── adjudicaciones_2016_clean.csv     # dataset limpio
    ├── reporte_calidad.txt               # log de cada decisión tomada
    ├── dncp_2016.db                      # base SQLite
    └── grafico_*.png                     # visualizaciones
```

## Cómo ejecutarlo

```bash
python3 src/clean_data.py       # limpia data/adjudicaciones_2016_raw.csv
python3 src/analisis_sql.py     # carga a SQLite y corre las consultas
python3 src/visualizar.py       # genera los gráficos en output/
```

## Hallazgos principales del análisis

- **Diciembre concentra la mayor actividad**: 2,243 adjudicaciones (el 20% del
  año) y Gs. 3.5 billones adjudicados en un solo mes — un patrón común de
  "cierre de presupuesto" de fin de año en el sector público.
- **Construcción/Infraestructura** es la categoría con mayor monto total
  adjudicado (Gs. 4.2 billones), seguida de Combustibles y Lubricantes.
- El **Ministerio de Obras Públicas y Comunicaciones** es la institución que
  más adjudicó en monto total, seguida de Petróleos Paraguayos (PETROPAR).
- **Contratación Directa** es, por lejos, el procedimiento más usado en
  cantidad (6,776 de 10,881), aunque con el monto promedio más bajo — la
  Licitación Pública Internacional es la menos frecuente pero de mayor
  monto promedio por adjudicación.

## Próximos pasos posibles

- Cruzar con datasets de "Convocatorias" y "Contratos" del mismo portal para
  seguir el ciclo completo de una compra pública
- Análisis de concentración de mercado por proveedor (si se incorpora el
  dataset de adjudicatarios)
- Dashboard interactivo (Streamlit / Plotly Dash)
