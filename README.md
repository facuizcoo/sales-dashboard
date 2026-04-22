# Sales Dashboard · Storytelling con datos de Superstore

Análisis exploratorio y dashboard de ventas construido como proyecto de portfolio.

## Problema de negocio

Una empresa retail quiere entender qué está impulsando sus ganancias — y qué las está destruyendo.
A partir de datos transaccionales, identificamos 3 insights accionables que cualquier gerente
de ventas podría implementar esta semana.

## Insights principales

| # | Hallazgo | Impacto |
|---|----------|---------|
| 1 | Furniture genera el 32% del revenue pero solo el 2.5% del margen — los descuentos destruyen el profit | Revisar política de descuentos en muebles |
| 2 | Q4 supera a Q1 en ~80% de ventas — la estacionalidad es predecible | Planificar promociones preventivas en enero |
| 3 | Corporate tiene un ticket 2x mayor que Consumer — pero recibe más descuentos | Optimizar pricing por segmento |

## Estructura del repositorio

```
sales-dashboard/
├── data/
│   ├── raw/                   # Dataset original (no versionado)
│   └── processed/             # Dataset limpio (generado por el pipeline)
├── outputs/
│   └── charts/                # Gráficos exportados para el dashboard
├── 01_cleaning.py             # Pipeline de limpieza y feature engineering
├── 02_eda_insights.py         # Análisis exploratorio e insights
├── requirements.txt
└── README.md
```

## Stack tecnológico

- **Python 3.10+** — pandas, numpy, matplotlib, seaborn
- **Power BI Desktop** — dashboard interactivo (archivo .pbix en `/dashboard`)
- **Dataset:** [Sample - Superstore](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) (Kaggle)

## Cómo reproducir el análisis

```bash
# 1. Clonar el repositorio
git clone https://github.com/facuizcoo/sales-dashboard.git
cd sales-dashboard

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Descargar el dataset desde Kaggle y guardarlo en:
#    data/raw/superstore.csv

# 4. Correr el pipeline
python 01_cleaning.py       # genera data/processed/superstore_clean.parquet
python 02_eda_insights.py   # genera outputs/charts/*.png
```

## Resultados

![Revenue vs Profit por categoría](outputs/charts/01_revenue_vs_profit_categoria.png)
![Tendencia temporal](outputs/charts/02_tendencia_temporal.png)
![Descuento vs Margen](outputs/charts/03_descuento_vs_margen.png)

---

**Autor:** Facundo Izco
**LinkedIn:** (https://www.linkedin.com/in/facundo-izco-147115251/) 
**Dataset:** Kaggle — Sample Superstore (público)
