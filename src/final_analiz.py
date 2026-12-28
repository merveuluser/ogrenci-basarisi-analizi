"""Final aşaması analizleri: tüm sonuç tablolarını ve şekilleri üretir.

Çalıştırma (depo kök klasöründen):  python src/final_analiz.py
Çıktılar: sonuclar/*.csv, sekiller/05-07*.png
"""
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ogrenci_analiz as oa  # noqa: E402

os.makedirs("sonuclar", exist_ok=True)
os.makedirs("sekiller", exist_ok=True)

mat, por = oa.veri_yukle("veri")
oa.veri_dogrula(mat)
oa.veri_dogrula(por)

# 1) İki dersin hipotez karşılaştırması
hip = pd.concat([oa.hipotez_tablosu(mat, "Matematik"), oa.hipotez_tablosu(por, "Portekizce"),
                 oa.hipotez_tablosu(mat[mat.G3 > 0], "Matematik (G3>0)"),
                 oa.hipotez_tablosu(por[por.G3 > 0], "Portekizce (G3>0)")])
hip["p"] = hip["p"].map(lambda x: f"{x:.4f}" if x >= 1e-4 else "<0,0001")
hip.to_csv("sonuclar/hipotez_iki_ders.csv", index=False)
print(hip.to_string(index=False), "\n")

# 2) Sınıflandırma: sınıf ağırlığı olmadan / dengeli + ayarlı orman
sin = pd.concat([oa.siniflandirma_degerlendir(mat, "Matematik"),
                 oa.siniflandirma_degerlendir(por, "Portekizce"),
                 oa.siniflandirma_degerlendir(mat, "Matematik", dengeli=True),
                 oa.siniflandirma_degerlendir(por, "Portekizce", dengeli=True)])
ayarli = pd.DataFrame([oa.ayarli_orman_degerlendir(mat, "Matematik"),
                       oa.ayarli_orman_degerlendir(por, "Portekizce")])
sin = pd.concat([sin, ayarli], ignore_index=True)
sin.to_csv("sonuclar/siniflandirma_final.csv", index=False)
print(sin.to_string(index=False), "\n")

# 3) Regresyon: G3'ün sayısal tahmini
reg = pd.concat([oa.regresyon_degerlendir(mat, "Matematik"),
                 oa.regresyon_degerlendir(por, "Portekizce")])
reg.to_csv("sonuclar/regresyon_final.csv", index=False)
print(reg.to_string(index=False), "\n")

import sekil_ciz  # noqa: E402,F401  (05-07 numaralı şekilleri CSV dosyalarından çizer)
print("Tamamlandı.")
