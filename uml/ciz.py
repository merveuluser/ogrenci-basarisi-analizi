"""UML diyagramlarını Graphviz ile üretir:  python uml/ciz.py  (graphviz kurulu olmalı)"""
import os
import subprocess

K = os.path.dirname(os.path.abspath(__file__))
F = 'fontname="DejaVu Sans"'


def yaz(ad, dot, motor="dot"):
    for uz, ek in (("png", ["-Gdpi=170"]), ("svg", [])):
        subprocess.run([motor, f"-T{uz}", *ek, "-o", os.path.join(K, f"{ad}.{uz}")],
                       input=dot.encode(), check=True, cwd=K)


def aktor_ciz(yol):
    """Çöp adam simgesi (kullanım durumu diyagramı için)."""
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (240, 380), (255, 255, 255, 0))
    c = ImageDraw.Draw(im)
    c.ellipse((75, 10, 165, 100), outline="black", width=9)
    for a in ((120, 100, 120, 240), (30, 145, 210, 145), (120, 240, 45, 370), (120, 240, 195, 370)):
        c.line(a, fill="black", width=9)
    im.save(yol)


AKTOR = os.path.join(K, "aktor.png")
aktor_ciz(AKTOR)


def aktor(i, ad):
    return (f'{i} [shape=none, label=<<table border="0" cellborder="0"><tr><td fixedsize="true" width="38" height="60">'
            f'<img src="aktor.png" scale="true"/></td></tr><tr><td>{ad}</td></tr></table>>];')


# Use case
def uc(i, t):
    return f'{i} [label="{t}", shape=ellipse, style=filled, fillcolor="#EAF1FB", color="#4C72B0", width=2.7, height=0.62];'


durumlar = [("u1", "Veri setini yükle ve doğrula"), ("u2", "Hipotez testlerini çalıştır"),
            ("u3", "İki dersi karşılaştır"), ("u4", "Sınıflandırma modeli\\neğit ve değerlendir"),
            ("u5", "G3 notunu sayısal\\ntahmin et (regresyon)"), ("u6", "Grafik ve sonuç\\ntablosu üret"),
            ("u7", "Birim ve sistem\\ntestlerini çalıştır"), ("u8", "Kodu ve sonuçları\\nsürümle")]
sag = [("v1", "Çapraz doğrulama uygula"), ("v2", "Sınıf ağırlığı ve\\nhiperparametre ayarla"),
       ("v3", "Bulguları ve\\nmakaleyi incele")]
dot = f'''digraph G {{ rankdir=LR; nodesep=0.2; ranksep=1.0; node [{F}, fontsize=12]; edge [{F}, fontsize=10, arrowhead=none];
{aktor("a1", "Araştırmacı<br/>(öğrenci)")} {aktor("a2", "Eğitimci /<br/>Danışman")}
s1 [shape=box, label="«sistem»\\nUCI ML Repository"]; s2 [shape=box, label="«sistem»\\nGitHub"]; s3 [shape=box, label="«sistem»\\nPyTest"];
subgraph cluster_s {{ label="Öğrenci Başarısı Analiz Sistemi (Python / Google Colab)"; {F}; style=rounded; color=gray40;
{"".join(uc(*d) for d in durumlar)} {"".join(uc(*d) for d in sag)} }}
{"".join(f"a1 -> {d[0]};" for d in durumlar)}
u1 -> s1; u8 -> s2; u7 -> s3; v3 -> a2;
u4 -> v1 [style=dashed, arrowhead=vee, label="«include»"]; u5 -> v1 [style=dashed, arrowhead=vee, label="«include»"];
v2 -> u4 [style=dashed, arrowhead=vee, label="«extend»", constraint=false];
u6 -> v3 [style=invis]; u4 -> v2 [style=invis]; }}'''
yaz("use_case_diyagrami", dot)


# Sınıf
def sinif(i, ad, oz, me, st=""):
    s = f"«{st}»\\n" if st else ""
    return (f'{i} [label="{{{s}{ad}|{"".join(o + chr(92) + "l" for o in oz)}|'
            f'{"".join(m + chr(92) + "l" for m in me)}}}"];')


dot = f'''digraph G {{ rankdir=TB; nodesep=0.35; ranksep=0.6; node [shape=record, style=filled, fillcolor="#FFFDF0", color="#7A6A2F", {F}, fontsize=11]; edge [{F}, fontsize=10];
{sinif("m", "ogrenci_analiz", ["+ RASTGELE: int = 42", "+ GECME_NOTU: int = 10", "+ HIPOTEZLER: list"],
       ["+ veri_yukle(klasor): tuple", "+ veri_dogrula(veri)", "+ gecti_etiketi(g3): Series", "+ hipotez_karari(rho, p, yon): str",
        "+ hipotez_tablosu(veri): DataFrame", "+ ozellik_hedef(veri, notlar_dahil): (X, y)", "+ on_isleme(X): ColumnTransformer",
        "+ siniflandiricilar(dengeli): dict", "+ siniflandirma_degerlendir(...): DataFrame", "+ ayarli_orman_degerlendir(...): dict",
        "+ regresyon_degerlendir(...): DataFrame"], "module")}
{sinif("f", "final_analiz", ["+ mat, por: DataFrame"], ["+ sonuclar/*.csv yazar", "+ sekiller/05-07 çizer"], "script")}
{sinif("n", "ogrenci_basarisi_analiz.ipynb", [], ["+ vize ve final analizleri"], "notebook")}
{sinif("t", "test_ogrenci_analiz", ["+ veriler: fixture"], ["+ test_ts1 … test_ts8()"], "pytest")}
{sinif("d", "DataFrame", ["+ 33 sütun"], [], "pandas")}
{sinif("p", "Pipeline", ["+ steps: list"], ["+ fit(X, y)", "+ predict(X)"], "sklearn")}
{sinif("c", "ColumnTransformer", ["+ OneHotEncoder", "+ StandardScaler"], ["+ fit_transform(X)"], "sklearn")}
{sinif("e", "BaseEstimator", [], ["+ fit(X, y)", "+ predict(X)"], "sklearn")}
{sinif("k", "Sınıflandırıcılar", ["DummyClassifier", "LogisticRegression", "DecisionTreeClassifier", "RandomForestClassifier"], [])}
{sinif("r", "Regresyon modelleri", ["DummyRegressor", "Ridge", "RandomForestRegressor"], [])}
f -> m [style=dashed, arrowhead=vee, label="«import»"]; n -> m [style=dashed, arrowhead=vee, label="«import»"]; t -> m [style=dashed, arrowhead=vee, label="«test eder»"];
m -> d [style=dashed, arrowhead=vee, label="«üretir»"]; m -> p [style=dashed, arrowhead=vee, label="«oluşturur»"];
p -> c [dir=back, arrowtail=diamond, label="ön işleme"]; p -> e [dir=back, arrowtail=diamond, label="model"];
e -> k [dir=back, arrowtail=empty]; e -> r [dir=back, arrowtail=empty]; }}'''
yaz("sinif_diyagrami", dot)


# Aktivite
def ak(i, t):
    return f'{i} [label="{t}", shape=box, style="rounded,filled", fillcolor="#EAF1FB", color="#4C72B0"];'


dot = f'''digraph G {{ rankdir=TB; nodesep=0.25; ranksep=0.28; node [{F}, fontsize=11]; edge [{F}, fontsize=10, arrowhead=vee];
b [shape=circle, style=filled, fillcolor=black, label="", width=0.22]; son [shape=doublecircle, style=filled, fillcolor=black, label="", width=0.16];
q1 [shape=diamond, style=filled, fillcolor="#FFF3D6", label="veri/ klasöründe\\nCSV var mı?"];
{ak("o", "Yerel CSV dosyalarını oku")} {ak("i", "UCI deposundan zip indir")}
q2 [shape=diamond, style=filled, fillcolor="#FFF3D6", label="Veri yapısı\\ngeçerli mi?"]; {ak("h", "ValueError ver ve dur")}
{ak("g", "Hedefi oluştur: geçti = (G3 ≥ 10)")} {ak("s", "H1-H3: Spearman testleri (iki ders)\\nve G3 = 0 sağlamlık kontrolü")}
f1 [shape=box, style=filled, fillcolor=black, label="", height=0.05, width=6]; f2 [shape=box, style=filled, fillcolor=black, label="", height=0.05, width=6];
{ak("k1", "Sınıflandırma (A ve B)\\n10 katlı çapraz doğrulama")} {ak("k2", "Sınıf ağırlığı ve\\nızgara araması (B)")} {ak("k3", "G3 regresyonu\\n(MAE, RMSE, R²)")}
{ak("y", "Tabloları ve şekilleri kaydet")} {ak("t", "PyTest senaryolarını çalıştır (TS1-TS8)")}
q3 [shape=diamond, style=filled, fillcolor="#FFF3D6", label="Tüm testler\\ngeçti mi?"]; {ak("d", "Hatayı düzelt")} {ak("m", "Bulguları makaleye işle,\\nGitHub'a gönder")}
b -> q1; q1 -> o [label="evet"]; q1 -> i [label="hayır"]; o -> q2; i -> q2; q2 -> h [label="hayır"]; q2 -> g [label="evet"]; son2 [shape=doublecircle, style=filled, fillcolor=black, label="", width=0.16]; h -> son2; g -> s -> f1;
f1 -> k1; f1 -> k2; f1 -> k3; k1 -> f2; k2 -> f2; k3 -> f2; f2 -> y -> t -> q3; q3 -> d [label="hayır"]; q3 -> m [label="evet"]; d -> t [constraint=false, style=dashed]; m -> son; }}'''
yaz("aktivite_diyagrami", dot)
