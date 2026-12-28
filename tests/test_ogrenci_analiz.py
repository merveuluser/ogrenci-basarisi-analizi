"""PyTest test senaryoları (TS1-TS8).

Çalıştırma:  pytest -v
Birim (beyaz kutu), kara kutu, entegrasyon ve sistem testlerini içerir.
"""
import os
import sys

import numpy as np
import pandas as pd
import pytest

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KOK, "src"))
import ogrenci_analiz as oa  # noqa: E402

VERI = os.path.join(KOK, "veri")
veri_var = pytest.mark.skipif(not os.path.exists(os.path.join(VERI, "student-mat.csv")),
                              reason="veri/ klasöründe CSV yok")


@pytest.fixture(scope="module")
def veriler():
    return oa.veri_yukle(VERI)


# TS1 (birim, kara kutu): sınır değer analizi (geçme notu 10)
@pytest.mark.parametrize("g3, beklenen", [(0, 0), (9, 0), (10, 1), (11, 1), (20, 1)])
def test_ts1_gecti_etiketi_sinir_degerleri(g3, beklenen):
    assert oa.gecti_etiketi([g3]).iloc[0] == beklenen


# TS2 (birim, kara kutu): geçersiz girdi (denklik sınıfı dışı) hata vermeli
@pytest.mark.parametrize("g3", [-1, 21])
def test_ts2_gecersiz_not_hata_verir(g3):
    with pytest.raises(ValueError):
        oa.gecti_etiketi([g3])


# TS3 (birim, beyaz kutu): hipotez karar fonksiyonunun tüm dalları
@pytest.mark.parametrize("rho, p, yon, beklenen", [
    (0.30, 0.001, "+", "DESTEKLENDİ"),     # anlamlı + doğru yön
    (-0.30, 0.001, "+", "DESTEKLENMEDİ"),  # anlamlı ama ters yön
    (0.30, 0.200, "+", "DESTEKLENMEDİ"),   # anlamlı değil
    (-0.36, 0.001, "-", "DESTEKLENDİ"),    # negatif beklenen
    (0.02, 0.730, "-", "DESTEKLENMEDİ"),
])
def test_ts3_hipotez_karari_dallari(rho, p, yon, beklenen):
    assert oa.hipotez_karari(rho, p, yon) == beklenen


def test_ts3b_hipotez_karari_gecersiz_yon():
    with pytest.raises(ValueError):
        oa.hipotez_karari(0.1, 0.01, "?")


# TS4 (birim): G1 ve G2 senaryo B'de özelliklerden çıkarılmalı (veri sızıntısı yok)
def test_ts4_senaryo_b_notlari_haric_tutar():
    df = pd.DataFrame({"sex": ["F", "M"], "studytime": [1, 2],
                       "G1": [10, 12], "G2": [11, 13], "G3": [9, 14]})
    X_a, _ = oa.ozellik_hedef(df, notlar_dahil=True)
    X_b, y_b = oa.ozellik_hedef(df, notlar_dahil=False)
    assert "G3" not in X_a.columns and {"G1", "G2"} <= set(X_a.columns)
    assert not {"G1", "G2", "G3"} & set(X_b.columns)
    assert list(y_b) == [0, 1]


# TS5 (entegrasyon): ön işleme kategorik ve sayısal sütunları doğru dönüştürmeli
def test_ts5_on_isleme_donusumu():
    df = pd.DataFrame({"sex": ["F", "M", "F"], "school": ["GP", "MS", "GP"],
                       "age": [15, 16, 17]})
    Z = oa.on_isleme(df).fit_transform(df)
    Z = Z.toarray() if hasattr(Z, "toarray") else Z
    assert Z.shape == (3, 5)                       # 2+2 one-hot + 1 sayısal
    assert np.isclose(Z[:, -1].mean(), 0.0)        # standartlaştırılmış


# TS6 (entegrasyon): veri yükleme + doğrulama
@veri_var
def test_ts6_veri_yukleme_ve_dogrulama(veriler):
    mat, por = veriler
    assert mat.shape == (395, 33) and por.shape == (649, 33)
    oa.veri_dogrula(mat)
    oa.veri_dogrula(por)
    bozuk = mat.drop(columns=["absences"])
    with pytest.raises(ValueError):
        oa.veri_dogrula(bozuk)


# TS7 (sistem): vize bulguları yeniden üretilebilmeli (regresyon testi)
@veri_var
def test_ts7_vize_bulgulari_yeniden_uretilir(veriler):
    mat, _ = veriler
    assert round(oa.gecti_etiketi(mat["G3"]).mean(), 3) == 0.671
    t = oa.hipotez_tablosu(mat).set_index("Hipotez")
    assert t.loc["H1", "Karar"] == "DESTEKLENDİ"
    assert t.loc["H2", "Karar"] == "DESTEKLENDİ" and t.loc["H2", "rho"] == pytest.approx(-0.361, abs=1e-3)
    assert t.loc["H3", "Karar"] == "DESTEKLENMEDİ"


# TS8 (sistem): uçtan uca modelleme; senaryo A modeli temel modeli geçmeli
@veri_var
def test_ts8_uctan_uca_model_temel_modeli_gecer(veriler):
    mat, _ = veriler
    sonuc = oa.siniflandirma_degerlendir(mat, "Matematik", k=5)
    acc = lambda s: float(s.split(" ± ")[0])
    a = sonuc[sonuc.Senaryo.str.startswith("A")].set_index("Model")["Doğruluk"].map(acc)
    assert a["Lojistik regresyon"] > a["Çoğunluk sınıfı (temel)"] + 0.15
    assert sonuc.shape[0] == 8
