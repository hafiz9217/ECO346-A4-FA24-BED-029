# ECO346 Assignment 4, FA24-BED-029. Run from the repository root.
# pip install geopandas matplotlib mapclassify
import os
import geopandas as gpd, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mapclassify as mc
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
os.makedirs("figures", exist_ok=True)
B = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
N, MIN_N, CRS = 29, 50, 32642
SRC = "Source: PSLM 2019-20. Projection: UTM zone 42N (EPSG:32642)."
COLS = ["#ffffb2", "#fecc5c", "#fd8d3c", "#f03b20", "#bd0026"]
GRAY = "#bdbdbd"

hh = pd.read_csv(B + "pslm_hh_subset.csv", usecols=["psu", "dist_code", "hhweight", "fies_raw"])
codes = pd.read_csv(B + "geo/pslm2019_district_codes.csv")
gmap = gpd.read_file(B + "geo/pak_districts_pslm2019.gpkg").to_crs(CRS)
k = (N - 1) % 126 + 1
focus = codes.iloc[k - 1]

# Q1: weighted shares and the join
ok = hh.dropna(subset=["fies_raw"]).copy()
ok["w"] = ok.hhweight
ok["wy"] = ok.w * (ok.fies_raw >= 4)
s = ok.groupby("dist_code")[["w", "wy"]].sum()
d = pd.DataFrame({"share": 100 * s.wy / s.w, "n": hh.groupby("dist_code").size(),
                  "n_valid": ok.groupby("dist_code").size()})
m = gmap.merge(d, left_on="dist_code", right_index=True, how="left")
print("Map units with value", m.share.notna().sum(), "of", len(m), "| n<50:", (d.n < MIN_N).sum())
v = m.dropna(subset=["share"]).copy()

# Q2: two classifications
qt, fj = mc.Quantiles(v.share, k=5), mc.FisherJenks(v.share, k=5)
v["quantile_class"], v["fj_class"] = qt.yb + 1, fj.yb + 1
print("min", v.share.min(), "quantile", qt.bins.round(2), "fisher-jenks", fj.bins.round(2))
ns = m[m.share.isna()]
def base(ax):
    ns.plot(ax=ax, color=GRAY, edgecolor="white", linewidth=.4); ax.set_axis_off()
def classed(ax, col, c, name):
    base(ax)
    v.plot(ax=ax, color=[COLS[i - 1] for i in v[col]], edgecolor="#666666", linewidth=.3)
    p = v[v.n < MIN_N].representative_point()
    ax.scatter(p.x, p.y, s=16, c="black", edgecolors="white", linewidths=.5, zorder=5)
    b = [v.share.min(), *c.bins]
    h = [Patch(fc=COLS[i], ec="#666666", label=f"{b[i]:.1f} to {b[i+1]:.1f}%") for i in range(5)]
    h += [Patch(fc=GRAY, label="Not surveyed"), Line2D([], [], marker="o", ls="", c="black", ms=5, label="Fewer than 50 households")]
    ax.legend(handles=h, title="Food-insecure households (%)", loc="lower right", fontsize=8, title_fontsize=8, frameon=False)
    ax.set_title(name)
fig, ax = plt.subplots(1, 2, figsize=(16, 8))
classed(ax[0], "quantile_class", qt, "Quantile breaks"); classed(ax[1], "fj_class", fj, "Fisher-Jenks breaks")
fig.suptitle("Food-insecure households (%), districts of Pakistan, PSLM 2019-20")
fig.text(.5, .03, SRC, ha="center", fontsize=8)
fig.savefig("figures/q2_two_classifications.svg", bbox_inches="tight")

# Q3: provinces, shares computed from households
prov = gmap.dropna(subset=["dist_code"])[["dist_code", "pslm_prov"]]
o = ok.merge(prov, on="dist_code", how="left")
ps = o.groupby("pslm_prov")[["w", "wy"]].sum(); ps = 100 * ps.wy / ps.w
print("Provincial shares (1 KP, 2 Punjab, 3 Sindh, 4 Balochistan)", ps.round(1).to_dict())
pv = v.dissolve("pslm_prov")[["geometry"]]; pv["share"] = ps
fig, ax = plt.subplots(1, 2, figsize=(16, 8)); top = v.share.max()
for a, g, t in zip(ax, (pv, v), ("Provinces (Islamabad with Punjab)", "Districts")):
    base(a); g.plot("share", ax=a, cmap="YlOrRd", vmin=0, vmax=top, edgecolor="#666666", linewidth=.3); a.set_title(t)
    a.legend(handles=[Patch(fc=GRAY, label="Not surveyed")], loc="lower right", frameon=False)
sm = plt.cm.ScalarMappable(cmap="YlOrRd", norm=plt.Normalize(0, top))
fig.colorbar(sm, ax=ax, orientation="horizontal", shrink=.4, pad=.03, label="Food-insecure households (%)")
fig.suptitle("Food-insecure households (%), provinces and districts, PSLM 2019-20")
fig.text(.5, .03, SRC, ha="center", fontsize=8)
fig.savefig("figures/q3_province_district.svg", bbox_inches="tight")

# Q4: focus district; standard error from between-PSU variation
def se(g):
    p = g.wy.sum() / g.w.sum()
    e = (g.wy - p * g.w).groupby(g.psu).sum(); n = len(e)
    return 100 * np.sqrt(n / (n - 1) * (e ** 2).sum()) / g.w.sum() if n > 1 else np.nan
v["se"] = v.dist_code.map(pd.Series({c: se(g) for c, g in ok.groupby("dist_code")}))
f = v[v.dist_code == focus.dist_code]
print("k", k, f.drop(columns="geometry").T.to_string())

# Q5: redesign, districts ranked with uncertainty
r = v.sort_values("share").reset_index(drop=True)
fig, ax = plt.subplots(figsize=(9, 20))
for i, x in r.iterrows():
    c = "#1f5fbf" if x.dist_code == focus.dist_code else ("#d95f02" if x.n < MIN_N else "#444444")
    ax.plot([max(0, x.share - 1.96 * x.se), min(100, x.share + 1.96 * x.se)], [i, i], c=c, lw=1.2, alpha=.6)
    ax.plot(x.share, i, "o", c=c, ms=4, mfc="white" if x.n < MIN_N else c)
ax.set_yticks(range(len(r)), [f"{a} (n={b:.0f})" for a, b in zip(r.district, r.n)], fontsize=6.5)
ax.set_ylim(-1, len(r)); ax.grid(axis="x", alpha=.3); ax.set_xlabel("Food-insecure households (%), with 95% interval")
ax.legend(handles=[Line2D([], [], marker="o", c="#444444", label="50 or more households"),
    Line2D([], [], marker="o", mfc="white", c="#d95f02", label="Fewer than 50 households"),
    Line2D([], [], marker="o", c="#1f5fbf", label=f"Focus district: {f.district.iloc[0]}")], loc="lower right")
ax.set_title("Food-insecure households by district, PSLM 2019-20\nSource: PSLM 2019-20; intervals from variation between PSUs", fontsize=10)
fig.savefig("figures/q5_redesign.svg", bbox_inches="tight")
v.drop(columns="geometry").round(2).to_csv("figures/district_results.csv", index=False)
