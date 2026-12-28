"""05-07 numaralı şekilleri sonuclar/*.csv dosyalarından çizer:  python src/sekil_ciz.py"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

GRI, MAVI, TURUNCU = "#B0B7C3", "#2F5D9B", "#D9822B"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False})


def ort(seri):
    return seri.str.split(" ± ").str[0].astype(float)


def etiketle(ax, basamak):
    for kap in ax.containers:
        ax.bar_label(kap, fmt=lambda v: f"{v:.{basamak}f}".replace(".", ","), fontsize=8.5, padding=2)


# Şekil 5: Senaryo B, sınıf ağırlığının etkisi
sin = pd.read_csv("sonuclar/siniflandirma_final.csv")
b = sin[sin["Senaryo"].str.startswith("B") & ~sin["Model"].str.contains("temel")].copy()
b["bd"] = ort(b["Dengeli doğruluk"])
kisa = {"Lojistik regresyon": "Lojistik\nregresyon", "Karar ağacı (derinlik 4)": "Karar\nağacı",
        "Rastgele orman": "Rastgele\norman"}
fig, axs = plt.subplots(1, 2, figsize=(9, 3.9), sharey=True)
for ax, ders in zip(axs, ["Matematik", "Portekizce"]):
    pv = b[(b["Ders"] == ders) & b["Model"].isin(kisa)].pivot(index="Model", columns="Sınıf ağırlığı", values="bd")
    pv = pv.loc[list(kisa), ["yok", "dengeli"]].rename(index=kisa)
    pv.plot.bar(ax=ax, rot=0, color=[GRI, MAVI], width=0.75, legend=False)
    etiketle(ax, 3)
    ax.axhline(0.5, color="black", ls="--", lw=1)
    ax.set(title=ders, xlabel="", ylabel="Dengeli doğruluk", ylim=(0, 0.9))
fig.legend(["Temel model (0,50)", "Ağırlıksız", "Dengeli ağırlık"], ncol=3, loc="lower center", frameon=False)
plt.tight_layout(rect=(0, 0.08, 1, 1))
plt.savefig("sekiller/05_sinif_agirligi.png", dpi=200)
plt.close()

# Şekil 6: regresyon RMSE
r = pd.read_csv("sonuclar/regresyon_final.csv")
r["rmse"] = ort(r["RMSE"])
r["Grup"] = r["Ders"] + "\nSenaryo " + r["Senaryo"].str[:1]
pv = r.pivot(index="Grup", columns="Model", values="rmse")[["Ortalama (temel)", "Ridge regresyon", "Rastgele orman"]]
ax = pv.plot.bar(figsize=(9, 4.2), rot=0, color=[GRI, TURUNCU, MAVI], width=0.8)
etiketle(ax, 2)
ax.set(ylabel="RMSE (0-20 not ölçeği)", xlabel="", ylim=(0, 5.6))
ax.legend(ncol=3, loc="upper center", frameon=False)
plt.tight_layout()
plt.savefig("sekiller/06_regresyon_rmse.png", dpi=200)
plt.close()

# Şekil 7: iki derste korelasyonlar
h = pd.read_csv("sonuclar/hipotez_iki_ders.csv")
h = h[h["Ders"].isin(["Matematik", "Portekizce"])]
pv = h.pivot(index="Değişken", columns="Ders", values="rho").loc[["studytime", "failures", "absences"]]
pv.index = ["Çalışma süresi (H1)", "Geçmiş başarısızlık (H2)", "Devamsızlık (H3)"]
ax = pv.plot.bar(figsize=(7.5, 3.8), rot=0, color=[MAVI, TURUNCU], width=0.7)
etiketle(ax, 3)
ax.axhline(0, color="black", lw=0.8)
ax.set(ylabel="Spearman ρ (G3 ile)", xlabel="", ylim=(-0.55, 0.4))
ax.legend(frameon=False)
plt.tight_layout()
plt.savefig("sekiller/07_iki_ders_hipotez.png", dpi=200)
plt.close()
