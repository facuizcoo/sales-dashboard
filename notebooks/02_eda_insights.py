# %% [markdown]
# # 02 · Análisis Exploratorio e Insights
# **Dataset:** SuperStoreOrders limpio (output de 01_cleaning.py)
# **Objetivo:** Encontrar los 3 insights clave para el dashboard y el post de LinkedIn.
#
# Análisis:
# 1. KPIs generales del negocio
# 2. Análisis de margen por categoría (insight #1)
# 3. Estacionalidad y tendencia temporal (insight #2)
# 4. Segmentos de cliente y descuentos (insight #3)
# 5. Bonus: análisis por mercado global y productos top

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
warnings.filterwarnings("ignore")

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor":   "white",
    "axes.spines.top":  False,
    "axes.spines.right":False,
    "axes.grid":        True,
    "grid.alpha":       0.3,
    "grid.linestyle":   "--",
    "font.size":        11,
})

BLUE   = "#378ADD"
TEAL   = "#1D9E75"
AMBER  = "#BA7517"
CORAL  = "#D85A30"
PURPLE = "#534AB7"
GRAY   = "#888780"

import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import os
os.makedirs("outputs/charts", exist_ok=True)

# %%
df = pd.read_csv("data/processed/superstore_clean.csv", parse_dates=["order_date","ship_date"])
print(f"Dataset cargado: {df.shape[0]:,} filas · {df.shape[1]} columnas")
print(f"Años: {sorted(df['year'].unique())}")
print(f"Mercados: {sorted(df['market'].unique())}")

# %%
# ============================================================
# 1. KPIs GENERALES
# ============================================================
total_revenue   = df["sales"].sum()
total_profit    = df["profit"].sum()
total_orders    = df["order_id"].nunique()
avg_margin      = total_profit / total_revenue * 100
total_countries = df["country"].nunique()
pct_loss        = df["is_loss"].mean() * 100

print("=" * 48)
print("KPIs GENERALES")
print("=" * 48)
print(f"  Revenue total:        ${total_revenue:>13,.0f}")
print(f"  Profit total:         ${total_profit:>13,.0f}")
print(f"  Margen global:         {avg_margin:>12.1f}%")
print(f"  Órdenes únicas:        {total_orders:>12,}")
print(f"  Países:                {total_countries:>12,}")
print(f"  Filas con pérdida:     {pct_loss:>11.1f}%")

# %%
# ============================================================
# INSIGHT #1: MARGEN POR CATEGORÍA
# ============================================================
cat = df.groupby("category").agg(
    revenue      = ("sales",    "sum"),
    profit       = ("profit",   "sum"),
    avg_discount = ("discount", "mean"),
    n_orders     = ("order_id", "nunique"),
).reset_index()

cat["pct_revenue"] = cat["revenue"] / cat["revenue"].sum() * 100
cat["pct_profit"]  = cat["profit"]  / cat["profit"].sum()  * 100
cat["margin"]      = cat["profit"]  / cat["revenue"]       * 100

print("\nINSIGHT #1 — Margen por categoría:")
print(cat[["category","pct_revenue","pct_profit","margin","avg_discount"]]
      .rename(columns={"pct_revenue":"% Revenue","pct_profit":"% Profit",
                        "margin":"Margen %","avg_discount":"Desc. Prom."})
      .to_string(index=False, float_format="{:.2f}".format))

# %%
fig, ax = plt.subplots(figsize=(8, 4.5))

x = np.arange(len(cat))
w = 0.35
b1 = ax.bar(x - w/2, cat["pct_revenue"], w, color=BLUE,  label="% Revenue", alpha=.9)
b2 = ax.bar(x + w/2, cat["pct_profit"],  w, color=TEAL,  label="% Profit",  alpha=.9)

ax.set_xticks(x)
ax.set_xticklabels(cat["category"])
ax.set_ylabel("Participación (%)")
ax.set_title("Revenue vs. Profit por categoría", fontweight="bold", pad=12)
ax.legend(frameon=False)
ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))

for bar in b1:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + .4,
            f"{bar.get_height():.1f}%", ha="center", fontsize=9, color=BLUE)
for bar in b2:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + .4,
            f"{bar.get_height():.1f}%", ha="center", fontsize=9, color=TEAL)

plt.tight_layout()
plt.savefig("outputs/charts/01_revenue_vs_profit_categoria.png", dpi=150, bbox_inches="tight")
plt.show()
print("✓ outputs/charts/01_revenue_vs_profit_categoria.png")

# %%
# ============================================================
# INSIGHT #2: ESTACIONALIDAD Y TENDENCIA
# ============================================================
monthly = df.groupby("order_yearmonth").agg(
    revenue = ("sales",  "sum"),
    profit  = ("profit", "sum"),
).reset_index()

yearly = df.groupby("year").agg(
    revenue = ("sales",  "sum"),
    profit  = ("profit", "sum"),
).reset_index()
yearly["yoy_growth"] = yearly["revenue"].pct_change() * 100

quarterly = df.groupby(["year","order_quarter"]).agg(
    revenue = ("sales", "sum"),
).reset_index()
quarterly["label"] = quarterly["year"].astype(str) + "-Q" + quarterly["order_quarter"].astype(str)

print("\nINSIGHT #2 — Crecimiento anual:")
print(yearly.to_string(index=False, float_format="{:.1f}".format))

# %%
fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))

# Revenue mensual
ax = axes[0]
ax.plot(monthly["order_yearmonth"], monthly["revenue"],
        color=BLUE, linewidth=1.8, marker="o", markersize=2.5)
ax.set_title("Revenue mensual", fontweight="bold")
ax.set_ylabel("Ventas (USD)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}k"))
ticks = list(range(0, len(monthly), 6))
ax.set_xticks(ticks)
ax.set_xticklabels([monthly["order_yearmonth"].iloc[i] for i in ticks], rotation=30, ha="right")

# Revenue por trimestre (todos los años)
ax2 = axes[1]
colors_q = [AMBER if "Q4" in l else BLUE for l in quarterly["label"]]
ax2.bar(quarterly["label"], quarterly["revenue"], color=colors_q, alpha=.85)
ax2.set_title("Revenue por trimestre", fontweight="bold")
ax2.set_ylabel("Ventas (USD)")
ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}k"))
ax2.tick_params(axis="x", rotation=45)

plt.tight_layout()
plt.savefig("outputs/charts/02_tendencia_temporal.png", dpi=150, bbox_inches="tight")
plt.show()
print("✓ outputs/charts/02_tendencia_temporal.png")

# %%
# ============================================================
# INSIGHT #3: DESCUENTO VS MARGEN POR SUB-CATEGORÍA
# ============================================================
subcat = df.groupby("sub_category").agg(
    revenue      = ("sales",         "sum"),
    avg_discount = ("discount",      "mean"),
    margin       = ("profit_margin", "mean"),
    n_rows       = ("sales",         "count"),
).reset_index()

print("\nINSIGHT #3 — Descuento vs margen por sub-categoría:")
print(subcat.sort_values("margin").to_string(index=False, float_format="{:.2f}".format))

# %%
fig, ax = plt.subplots(figsize=(9, 5.5))

ax.scatter(
    subcat["avg_discount"] * 100,
    subcat["margin"],
    s=subcat["revenue"] / 800,
    alpha=0.7, color=PURPLE,
    edgecolors="white", linewidth=0.5
)
ax.axhline(0, color=CORAL, linestyle="--", linewidth=1, alpha=0.8, label="Break-even")

for _, row in subcat.iterrows():
    if row["margin"] < 2 or row["margin"] > 28 or row["avg_discount"] > 0.28:
        ax.annotate(
            row["sub_category"],
            xy=(row["avg_discount"]*100, row["margin"]),
            xytext=(5, 3), textcoords="offset points",
            fontsize=8.5, color=GRAY
        )

ax.set_xlabel("Descuento promedio (%)")
ax.set_ylabel("Margen de ganancia (%)")
ax.set_title("Descuento vs. Margen por sub-categoría\n(tamaño = revenue)", fontweight="bold")
ax.legend(frameon=False)
ax.xaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))

plt.tight_layout()
plt.savefig("outputs/charts/03_descuento_vs_margen.png", dpi=150, bbox_inches="tight")
plt.show()
print("✓ outputs/charts/03_descuento_vs_margen.png")

# %%
# ============================================================
# BONUS: ANÁLISIS POR MERCADO GLOBAL
# (ventaja de este dataset vs el Superstore clásico)
# ============================================================
market = df.groupby("market").agg(
    revenue = ("sales",         "sum"),
    profit  = ("profit",        "sum"),
    margin  = ("profit_margin", "mean"),
    countries = ("country",     "nunique"),
).reset_index().sort_values("revenue", ascending=False)

market["pct_revenue"] = market["revenue"] / market["revenue"].sum() * 100

print("\nBONUS — Revenue y margen por mercado global:")
print(market.to_string(index=False, float_format="{:.2f}".format))

# %%
fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))

market_sorted = market.sort_values("revenue", ascending=True)

ax = axes[0]
bars = ax.barh(market_sorted["market"], market_sorted["revenue"],
               color=BLUE, alpha=.85)
ax.set_title("Revenue por mercado", fontweight="bold")
ax.set_xlabel("Ventas (USD)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1e6:.1f}M"))
for bar in bars:
    ax.text(bar.get_width() + 50000, bar.get_y() + bar.get_height()/2,
            f"${bar.get_width()/1e6:.1f}M", va="center", fontsize=9)

ax2 = axes[1]
colors_m = [TEAL if v > 0 else CORAL for v in market_sorted["margin"]]
bars2 = ax2.barh(market_sorted["market"], market_sorted["margin"],
                 color=colors_m, alpha=.85)
ax2.axvline(0, color=GRAY, linewidth=0.8)
ax2.set_title("Margen promedio por mercado", fontweight="bold")
ax2.set_xlabel("Margen (%)")
ax2.xaxis.set_major_formatter(mticker.FormatStrFormatter("%.1f%%"))
for bar in bars2:
    ax2.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
             f"{bar.get_width():.1f}%", va="center", fontsize=9)

plt.tight_layout()
plt.savefig("outputs/charts/04_mercados_globales.png", dpi=150, bbox_inches="tight")
plt.show()
print("✓ outputs/charts/04_mercados_globales.png")

# %%
# ============================================================
# TOP 10 PRODUCTOS — GANADORES Y PERDEDORES
# ============================================================
products = df.groupby(["product_name","category"]).agg(
    profit  = ("profit", "sum"),
    revenue = ("sales",  "sum"),
).reset_index().sort_values("profit")

losers  = products.head(10)
winners = products.tail(10).sort_values("profit", ascending=False)

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

ax = axes[0]
names_l = [n[:30]+"…" if len(n) > 30 else n for n in losers["product_name"]]
ax.barh(names_l, losers["profit"], color=CORAL, alpha=.85)
ax.set_title("Top 10 productos con pérdidas", fontweight="bold")
ax.set_xlabel("Profit (USD)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
ax.invert_yaxis()

ax2 = axes[1]
names_w = [n[:30]+"…" if len(n) > 30 else n for n in winners["product_name"]]
ax2.barh(names_w, winners["profit"], color=TEAL, alpha=.85)
ax2.set_title("Top 10 productos más rentables", fontweight="bold")
ax2.set_xlabel("Profit (USD)")
ax2.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
ax2.invert_yaxis()

plt.tight_layout()
plt.savefig("outputs/charts/05_top_productos.png", dpi=150, bbox_inches="tight")
plt.show()
print("✓ outputs/charts/05_top_productos.png")

# %%
# ============================================================
# RESUMEN EJECUTIVO — números para el post de LinkedIn
# ============================================================
furn = cat[cat["category"] == "Furniture"].iloc[0]
best_market  = market.sort_values("margin", ascending=False).iloc[0]
worst_market = market.sort_values("margin").iloc[0]

q4_avg = quarterly[quarterly["order_quarter"] == 4]["revenue"].mean()
q1_avg = quarterly[quarterly["order_quarter"] == 1]["revenue"].mean()

seg = df.groupby("segment").agg(avg_ticket=("sales","mean")).reset_index()
corp_ticket = seg.loc[seg["segment"]=="Corporate","avg_ticket"].values[0]
cons_ticket = seg.loc[seg["segment"]=="Consumer","avg_ticket"].values[0]

print("\n" + "=" * 55)
print("RESUMEN EJECUTIVO — INSIGHTS PARA LINKEDIN")
print("=" * 55)
print(f"""
INSIGHT #1 — El problema del margen oculto:
  · Furniture genera el {furn['pct_revenue']:.0f}% del revenue
    pero solo el {furn['pct_profit']:.1f}% del profit.
  · Margen de Furniture:    {furn['margin']:.1f}%
  · Descuento promedio:     {furn['avg_discount']*100:.1f}%

INSIGHT #2 — Estacionalidad:
  · Q4 supera a Q1 en promedio un {(q4_avg/q1_avg - 1)*100:.0f}%.
  · Oportunidad: campañas preventivas en Q1.

INSIGHT #3 — Segmentos:
  · Ticket promedio Corporate: ${corp_ticket:,.0f}
  · Ticket promedio Consumer:  ${cons_ticket:,.0f}
  · Ratio: {corp_ticket/cons_ticket:.1f}x mayor en Corporate.

BONUS — Mercados globales:
  · Mejor margen:  {best_market['market']} ({best_market['margin']:.1f}%)
  · Peor margen:   {worst_market['market']} ({worst_market['margin']:.1f}%)
""")
print("Gráficos guardados en: outputs/charts/")
