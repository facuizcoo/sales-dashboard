# %% [markdown]
# # 01 · Limpieza y preparación de datos
# **Dataset:** SuperStoreOrders.csv
# **Filas:** 51.290  |  **Mercados:** Global (Africa, APAC, EU, LATAM, US)
#
# Pipeline:
# 1. Carga y diagnóstico inicial
# 2. Tipos de datos y fechas
# 3. Valores nulos y duplicados
# 4. Columnas derivadas (features)
# 5. Export del dataset limpio

# %%
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings("ignore")

pd.set_option("display.max_columns", None)
pd.set_option("display.float_format", "{:,.2f}".format)

# %%
# ------------------------------------------------------------
# 1. CARGA DE DATOS
# ------------------------------------------------------------
# Guardá el archivo en: data/raw/SuperStoreOrders.csv

df = pd.read_csv("data/raw/SuperStoreOrders.csv", encoding="utf-8-sig")

print(f"Filas: {df.shape[0]:,}  |  Columnas: {df.shape[1]}")
print(f"Columnas: {list(df.columns)}")
df.head(3)

# %%
# ------------------------------------------------------------
# 2. DIAGNÓSTICO INICIAL
# ------------------------------------------------------------
diagnostico = pd.DataFrame({
    "dtype":     df.dtypes,
    "nulos":     df.isnull().sum(),
    "pct_nulos": (df.isnull().sum() / len(df) * 100).round(2),
    "únicos":    df.nunique(),
    "ejemplo":   df.iloc[0],
})
print(diagnostico.to_string())

# %%
# ------------------------------------------------------------
# 3. CORRECCIÓN DE TIPOS DE DATOS
# ------------------------------------------------------------

# Sales viene como string (puede tener comas o espacios)
df["sales"] = df["sales"].astype(str).str.replace(",", "").str.strip()
df["sales"] = pd.to_numeric(df["sales"], errors="coerce")

# Fechas — el dataset tiene formato mixto (M/D/YYYY y DD-MM-YYYY)
df["order_date"] = pd.to_datetime(df["order_date"], dayfirst=True, format="mixed")
df["ship_date"]  = pd.to_datetime(df["ship_date"],  dayfirst=True, format="mixed")

print("Tipos corregidos:")
print(df[["sales", "order_date", "ship_date"]].dtypes)
print(f"\nSales — min: ${df['sales'].min():,.2f}  max: ${df['sales'].max():,.2f}")

# %%
# ------------------------------------------------------------
# 4. VALORES NULOS
# ------------------------------------------------------------
nulos = df.isnull().sum()
print("Nulos por columna:")
print(nulos[nulos > 0] if nulos.sum() > 0 else "  → Sin nulos ✓")

# Verificar columnas numéricas clave
assert df[["sales", "profit", "quantity", "discount"]].isnull().sum().sum() == 0
print("Sin nulos en columnas numéricas clave ✓")

# %%
# ------------------------------------------------------------
# 5. DUPLICADOS
# ------------------------------------------------------------
dupes_exactos = df.duplicated().sum()
print(f"Filas exactamente duplicadas: {dupes_exactos}")
if dupes_exactos > 0:
    df = df.drop_duplicates()
    print(f"  → eliminados. Quedan {len(df):,} filas.")
else:
    print("  → Sin duplicados exactos ✓")

# %%
# ------------------------------------------------------------
# 6. COLUMNAS DERIVADAS (FEATURE ENGINEERING)
# ------------------------------------------------------------

# Tiempo de envío
df["shipping_days"] = (df["ship_date"] - df["order_date"]).dt.days

# Temporalidad (el dataset ya trae 'year', agregamos mes y trimestre)
df["order_month"]     = df["order_date"].dt.month
df["order_quarter"]   = df["order_date"].dt.quarter
df["order_yearmonth"] = df["order_date"].dt.to_period("M").astype(str)

# Margen de ganancia
df["profit_margin"] = np.where(
    df["sales"] != 0,
    (df["profit"] / df["sales"] * 100).round(2),
    0
)

# Revenue por unidad
df["revenue_per_unit"] = (df["sales"] / df["quantity"]).round(2)

# Clasificación del descuento
df["discount_tier"] = pd.cut(
    df["discount"],
    bins=[-0.01, 0, 0.10, 0.20, 0.50, 1.01],
    labels=["Sin descuento", "Bajo (1-10%)", "Medio (11-20%)", "Alto (21-50%)", "Muy alto (>50%)"]
)

# Costo de envío como % del profit (¿el shipping se come las ganancias?)
df["shipping_to_sales_pct"] = (df["shipping_cost"] / df["sales"] * 100).round(2)

# Flag de pedido con pérdida
df["is_loss"] = df["profit"] < 0

print("Columnas derivadas creadas ✓")
nuevas = ["shipping_days", "order_month", "order_quarter",
          "profit_margin", "revenue_per_unit", "discount_tier", "is_loss"]
print(df[nuevas].head(3).to_string())

# %%
# ------------------------------------------------------------
# 7. VALIDACIONES FINALES
# ------------------------------------------------------------
print("VALIDACIONES")
print(f"  Filas finales:          {len(df):,}")
print(f"  Nulos totales:          {df.isnull().sum().sum()}")
print(f"  Rango de fechas:        {df['order_date'].min().date()} → {df['order_date'].max().date()}")
print(f"  Años disponibles:       {sorted(df['year'].unique())}")
print(f"  Mercados:               {sorted(df['market'].unique())}")
print(f"  Países únicos:          {df['country'].nunique()}")
print(f"  Shipping days (rango):  {df['shipping_days'].min()} → {df['shipping_days'].max()} días")
print(f"  Filas con pérdida:      {df['is_loss'].sum():,} ({df['is_loss'].mean()*100:.1f}%)")

# %%
# ------------------------------------------------------------
# 8. EXPORT
# ------------------------------------------------------------
import os
os.makedirs("data/processed", exist_ok=True)

df.to_csv("data/processed/superstore_clean.csv", index=False)

# Parquet requiere: pip install pyarrow
# df.to_parquet("data/processed/superstore_clean.parquet", index=False)

print("✓ Dataset limpio exportado:")
print("  → data/processed/superstore_clean.csv")
print(f"\nShape final: {df.shape}")
