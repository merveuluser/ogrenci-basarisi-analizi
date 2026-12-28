"""Öğrenci başarısı analizi: yeniden kullanılabilir fonksiyonlar.

Notebook (analiz/ogrenci_basarisi_analiz.ipynb), final betiği (src/final_analiz.py)
ve PyTest testleri (tests/) bu modülü kullanır.

Veri: Cortez, P. (2008). Student Performance [Dataset]. UCI Machine Learning
Repository. https://doi.org/10.24432/C5TG7T (CC BY 4.0)
"""
from __future__ import annotations

import io
import os
import urllib.request
import zipfile

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.model_selection import (GridSearchCV, KFold, StratifiedKFold,
                                     cross_validate)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

RASTGELE = 42
GECME_NOTU = 10                      # Portekiz sisteminde geçme notu 10/20
UCI_URL = "https://archive.ics.uci.edu/static/public/320/student+performance.zip"
BEKLENEN_SUTUN_SAYISI = 33
HIPOTEZLER = [("H1", "studytime", "+"), ("H2", "failures", "-"), ("H3", "absences", "-")]


# Veri
def _zipten_csv_cikar(zip_bytes: bytes, hedef: dict) -> None:
    """UCI zip dosyası iç içe zip içerebilir; tüm CSV'leri `hedef` sözlüğüne yazar."""
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        for ad in z.namelist():
            if ad.endswith(".zip"):
                _zipten_csv_cikar(z.read(ad), hedef)
            elif ad.endswith(".csv"):
                hedef[os.path.basename(ad)] = z.read(ad)


def veri_yukle(klasor: str = "veri") -> tuple[pd.DataFrame, pd.DataFrame]:
    """Matematik ve Portekizce verilerini döndürür.

    `klasor` içinde student-mat.csv ve student-por.csv varsa onları okur,
    yoksa UCI deposundan indirir.
    """
    mat_yol = os.path.join(klasor, "student-mat.csv")
    por_yol = os.path.join(klasor, "student-por.csv")
    if os.path.exists(mat_yol) and os.path.exists(por_yol):
        return pd.read_csv(mat_yol, sep=";"), pd.read_csv(por_yol, sep=";")
    zb = urllib.request.urlopen(UCI_URL, timeout=60).read()
    csvler: dict = {}
    _zipten_csv_cikar(zb, csvler)
    return (pd.read_csv(io.BytesIO(csvler["student-mat.csv"]), sep=";"),
            pd.read_csv(io.BytesIO(csvler["student-por.csv"]), sep=";"))


def veri_dogrula(veri: pd.DataFrame) -> None:
    """Veri setinin beklenen yapıda olduğunu denetler; sorun varsa ValueError verir."""
    if veri.shape[1] != BEKLENEN_SUTUN_SAYISI:
        raise ValueError(f"{BEKLENEN_SUTUN_SAYISI} sütun bekleniyordu, {veri.shape[1]} bulundu")
    for s in ("G1", "G2", "G3", "studytime", "failures", "absences"):
        if s not in veri.columns:
            raise ValueError(f"Eksik sütun: {s}")
    if veri.isna().any().any():
        raise ValueError("Veride eksik değer var")
    if not veri["G3"].between(0, 20).all():
        raise ValueError("G3 notları 0-20 aralığında olmalı")


def gecti_etiketi(g3) -> pd.Series:
    """G3 ≥ 10 ise 1 (geçti), değilse 0 (kaldı)."""
    g3 = pd.Series(g3)
    if not g3.between(0, 20).all():
        raise ValueError("G3 notları 0-20 aralığında olmalı")
    return (g3 >= GECME_NOTU).astype(int)


# Hipotezler
def hipotez_karari(rho: float, p: float, beklenen_yon: str, alfa: float = 0.05) -> str:
    """Spearman sonucuna göre H1 kararını verir."""
    if beklenen_yon not in ("+", "-"):
        raise ValueError("beklenen_yon '+' veya '-' olmalı")
    yon_dogru = rho > 0 if beklenen_yon == "+" else rho < 0
    return "DESTEKLENDİ" if (p < alfa and yon_dogru) else "DESTEKLENMEDİ"


def hipotez_tablosu(veri: pd.DataFrame, ders_adi: str = "") -> pd.DataFrame:
    """H1-H3 için Spearman ρ, p ve kararı tablo olarak döndürür."""
    satirlar = []
    for h, d, yon in HIPOTEZLER:
        rho, p = stats.spearmanr(veri[d], veri["G3"])
        satirlar.append({"Ders": ders_adi, "Hipotez": h, "Değişken": d,
                         "rho": round(float(rho), 3), "p": float(p),
                         "Karar": hipotez_karari(rho, p, yon)})
    return pd.DataFrame(satirlar)


# Modelleme
def ozellik_hedef(veri: pd.DataFrame, notlar_dahil: bool, hedef: str = "gecti"):
    """Özellik matrisi X ve hedef y'yi döndürür. hedef: 'gecti' (sınıflandırma) veya 'G3' (regresyon)."""
    X = veri.drop(columns=["G3"] + ([] if notlar_dahil else ["G1", "G2"]))
    y = gecti_etiketi(veri["G3"]) if hedef == "gecti" else veri["G3"].astype(float)
    return X, y


def on_isleme(X: pd.DataFrame) -> ColumnTransformer:
    """Kategorik değişkenlere one-hot, sayısallara standartlaştırma uygular."""
    kat = [c for c in X.columns if not pd.api.types.is_numeric_dtype(X[c])]
    say = [c for c in X.columns if c not in kat]
    return ColumnTransformer([("kat", OneHotEncoder(handle_unknown="ignore"), kat),
                              ("say", StandardScaler(), say)])


def siniflandiricilar(dengeli: bool = False) -> dict:
    """Karşılaştırılan sınıflandırma modelleri. dengeli=True ise sınıf ağırlığı kullanılır."""
    cw = "balanced" if dengeli else None
    return {
        "Çoğunluk sınıfı (temel)": DummyClassifier(strategy="most_frequent"),
        "Lojistik regresyon": LogisticRegression(max_iter=2000, class_weight=cw),
        "Karar ağacı (derinlik 4)": DecisionTreeClassifier(max_depth=4, class_weight=cw,
                                                          random_state=RASTGELE),
        "Rastgele orman": RandomForestClassifier(n_estimators=300, class_weight=cw,
                                                 random_state=RASTGELE, n_jobs=-1),
    }


def _ort(s):
    return f"{np.mean(s):.3f} ± {np.std(s):.3f}"


def siniflandirma_degerlendir(veri, ders_adi, dengeli=False, k=10) -> pd.DataFrame:
    """Senaryo A (G1, G2 dahil) ve B (hariç) için k katlı tabakalı çapraz doğrulama."""
    cv = StratifiedKFold(n_splits=k, shuffle=True, random_state=RASTGELE)
    olcutler = {"Doğruluk": "accuracy", "Dengeli doğruluk": "balanced_accuracy",
                "Makro F1": "f1_macro"}
    satirlar = []
    for senaryo, dahil in [("A: G1, G2 dahil", True), ("B: G1, G2 hariç", False)]:
        X, y = ozellik_hedef(veri, dahil)
        for ad, model in siniflandiricilar(dengeli).items():
            boru = Pipeline([("on", on_isleme(X)), ("model", model)])
            s = cross_validate(boru, X, y, cv=cv, scoring=list(olcutler.values()))
            satir = {"Ders": ders_adi, "Senaryo": senaryo, "Model": ad,
                     "Sınıf ağırlığı": "dengeli" if dengeli else "yok"}
            for etiket, anahtar in olcutler.items():
                satir[etiket] = _ort(s[f"test_{anahtar}"])
            satirlar.append(satir)
    return pd.DataFrame(satirlar)


def ayarli_orman_degerlendir(veri, ders_adi, k_dis=10, k_ic=5) -> dict:
    """Senaryo B için iç içe çapraz doğrulamayla hiperparametre ayarlı rastgele orman."""
    X, y = ozellik_hedef(veri, notlar_dahil=False)
    boru = Pipeline([("on", on_isleme(X)),
                     ("model", RandomForestClassifier(n_estimators=200, class_weight="balanced",
                                                      random_state=RASTGELE, n_jobs=-1))])
    izgara = {"model__max_depth": [3, 6, None], "model__min_samples_leaf": [1, 5]}
    ic = StratifiedKFold(n_splits=k_ic, shuffle=True, random_state=RASTGELE)
    dis = StratifiedKFold(n_splits=k_dis, shuffle=True, random_state=RASTGELE)
    ara = GridSearchCV(boru, izgara, cv=ic, scoring="balanced_accuracy")
    s = cross_validate(ara, X, y, cv=dis, scoring=["accuracy", "balanced_accuracy", "f1_macro"])
    return {"Ders": ders_adi, "Senaryo": "B: G1, G2 hariç",
            "Model": "Rastgele orman (ayarlı, dengeli)", "Sınıf ağırlığı": "dengeli",
            "Doğruluk": _ort(s["test_accuracy"]),
            "Dengeli doğruluk": _ort(s["test_balanced_accuracy"]),
            "Makro F1": _ort(s["test_f1_macro"])}


def regresyon_degerlendir(veri, ders_adi, k=10) -> pd.DataFrame:
    """G3'ün sayısal tahmini: ortalama (temel), Ridge ve rastgele orman regresyonu."""
    cv = KFold(n_splits=k, shuffle=True, random_state=RASTGELE)
    modeller = {"Ortalama (temel)": DummyRegressor(),
                "Ridge regresyon": Ridge(alpha=1.0),
                "Rastgele orman": RandomForestRegressor(n_estimators=300, random_state=RASTGELE,
                                                        n_jobs=-1)}
    satirlar = []
    for senaryo, dahil in [("A: G1, G2 dahil", True), ("B: G1, G2 hariç", False)]:
        X, y = ozellik_hedef(veri, dahil, hedef="G3")
        for ad, model in modeller.items():
            boru = Pipeline([("on", on_isleme(X)), ("model", model)])
            s = cross_validate(boru, X, y, cv=cv,
                               scoring=["neg_mean_absolute_error", "neg_root_mean_squared_error", "r2"])
            satirlar.append({"Ders": ders_adi, "Senaryo": senaryo, "Model": ad,
                             "MAE": _ort(-s["test_neg_mean_absolute_error"]),
                             "RMSE": _ort(-s["test_neg_root_mean_squared_error"]),
                             "R²": _ort(s["test_r2"])})
    return pd.DataFrame(satirlar)
