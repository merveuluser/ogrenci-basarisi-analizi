# Ortaöğretim öğrencilerinde akademik başarıyı etkileyen faktörler

Marmara Üniversitesi Bilgisayar Programcılığı (Uzaktan Öğretim) programında, 2026-2027 güz dönemi Araştırma Yöntem ve Teknikleri dersi için hazırladığım final projesi. Makalenin PDF'i [`makale/makale.pdf`](makale/makale.pdf) dosyasında.

Merve Uluser

[![Colab'da aç](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/merveuluser/ogrenci-basarisi-analizi/blob/main/analiz/ogrenci_basarisi_analiz.ipynb)

## Problem
Bir öğrencinin dersten kalma riski erken fark edilirse danışmanlık ve destek de zamanında planlanabilir. Bunun için başarıyla hangi etkenlerin ilişkili olduğunu ve önceki dönem notları bilinmeden başarının ne kadar tahmin edilebildiğini bilmek gerekiyor.

## Araştırma sorusu
Ortaöğretim öğrencilerinde haftalık çalışma süresi, geçmiş ders başarısızlığı ve devamsızlık ile dönem sonu notu (G3) arasında ilişki var mı? Öğrenciye ait değişkenler dersi geçip geçmeyeceğini önceden tahmin etmeye yeter mi?

### Alt problemler
1. Öğrencilerin dönem sonu notlarının ve geçme oranlarının dağılımı nasıldır?
2. Çalışma süresi, geçmiş başarısızlık ve devamsızlık ile G3 arasında ilişki var mıdır?
3. Önceki dönem notları (G1, G2) dahil edildiğinde ve hariç tutulduğunda geçme/kalma ne doğrulukla tahmin edilebilir?
4. Tahminde en etkili değişkenler hangileridir?

### Hipotezler
| | Hipotez (H₁) | Sıfır hipotezi (H₀) |
|---|---|---|
| H1 | Haftalık çalışma süresi ile G3 arasında pozitif ilişki vardır. | İlişki yoktur. |
| H2 | Geçmiş başarısızlık sayısı ile G3 arasında negatif ilişki vardır. | İlişki yoktur. |
| H3 | Devamsızlık ile G3 arasında negatif ilişki vardır. | İlişki yoktur. |

Veri setindeki not ve anket bilgilerinin öğrencilerin gerçek durumunu gösterdiği varsayıldı. Veri Portekiz'deki iki devlet okulundan ve 2005-2006 öğretim yılından geldiği için sonuçlar Türkiye'ye doğrudan genellenemez. Korelasyon nedensellik göstermez.

## Veri seti
Cortez, P. (2008). *Student Performance* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5TG7T

Veri seti [UCI sayfasından](https://archive.ics.uci.edu/dataset/320/student+performance) da indirilebilir. Lisansı CC BY 4.0, yani kaynak gösterilerek kullanılabiliyor. Matematik (n = 395) ve Portekizce (n = 649) dersleri için ayrı dosyalar var. Her dosyada öğrencinin ailesi, sosyal hayatı ve okuluyla ilgili bilgiler ile G1, G2 ve G3 notlarından oluşan 33 değişken bulunuyor, eksik değer yok.

Ders kuralları gereği kişilerden veri toplanmadı, yalnızca bu açık veri kullanıldı. CSV dosyaları `veri/` klasöründe (bkz. [`veri/README.md`](veri/README.md)). Dosyalar yoksa kod veriyi UCI'den indiriyor.

## Yöntem
| Adım | Yöntem / araç |
|---|---|
| Ortam | Google Colab, Python (pandas, SciPy, scikit-learn, matplotlib, seaborn) |
| Betimsel analiz | Ortalama, standart sapma, medyan, frekans; histogram ve kutu grafikleri |
| Hipotez testleri | Spearman sıra korelasyonu (sayısal/sıralı değişkenler), Mann-Whitney U (iki gruplu kategorik değişkenler); α = 0,05 |
| Tahmin | İkili sınıflandırma (geçti: G3 ≥ 10). Çoğunluk sınıfı (temel model), lojistik regresyon, karar ağacı, rastgele orman |
| Sınıf dengesizliği | Dengeli sınıf ağırlığı; iç içe çapraz doğrulama ile hiperparametre ayarı |
| Not tahmini | Ridge regresyonu ve rastgele orman regresyonu |
| Değerlendirme | 10 katlı çapraz doğrulama; doğruluk, dengeli doğruluk, makro F1; MAE, RMSE, R²; permütasyon önemi |
| Yazılım testi | PyTest (8 senaryo, 18 test) |
| Sürümleme | Git / GitHub |

## Bulgular
| Hipotez | Matematik (n = 395) | Portekizce (n = 649) |
|---|---|---|
| H1: çalışma süresi (+) | ρ = 0,11; p = 0,037 → desteklendi (zayıf) | ρ = 0,28; p < 0,001 → desteklendi |
| H2: geçmiş başarısızlık (−) | ρ = −0,36; p < 0,001 → desteklendi | ρ = −0,45; p < 0,001 → desteklendi |
| H3: devamsızlık (−) | ρ = 0,02; p = 0,73 → desteklenmedi* | ρ = −0,16; p < 0,001 → desteklendi |

\* G3 = 0 olan 38 öğrencinin hepsinin devamsızlığı 0 olarak kayıtlıdır. Bu öğrenciler çıkarıldığında ρ = −0,24 (p < 0,001) bulunur.

G1 ve G2 notları modele verildiğinde lojistik regresyon iki derste de %92,9 doğruluğa ulaşıyor. Bu notlar çıkarılınca en iyi doğruluk Matematikte %69,4 (temel model %67,1), Portekizcede %85,1 (temel model %84,6). Portekizcede sınıf ağırlığı kullanmak lojistik regresyonun dengeli doğruluğunu 0,62'den 0,74'e çıkarıyor.

Notun kendisini tahmin ederken rastgele ormanın ortalama mutlak hatası, G1 ve G2 ile Matematikte 0,98, Portekizcede 0,81 puan. Bu notlar olmadan hata 2,87 ve 2,01 puana çıkıyor.

Tüm tablolar: [`sonuclar/`](sonuclar) · Şekiller: [`sekiller/`](sekiller)

![Sınıf ağırlığının etkisi](sekiller/05_sinif_agirligi.png)

## Depo yapısı
```
├── README.md                 Proje özeti (bu dosya)
├── requirements.txt          Kullanılan kütüphaneler
├── analiz/                   Google Colab notebook'u (çıktılarıyla birlikte)
├── src/
│   ├── ogrenci_analiz.py     Analiz fonksiyonları
│   ├── final_analiz.py       Final tablolarını üretir
│   └── sekil_ciz.py          05-07 numaralı şekilleri çizer
├── tests/                    PyTest senaryoları (TS1-TS8)
├── sonuclar/                 Sonuç tabloları (CSV) ve PyTest HTML raporu
├── sekiller/                 Grafikler ve test ekran görüntüsü
├── uml/                      Use case, sınıf ve aktivite diyagramları
├── makale/                   IEEE makalesi (LaTeX kaynağı ve PDF)
├── veri/                     Veri dosyaları, kaynak ve lisans notu
└── sonuclar_model.csv        Vize aşamasındaki model karşılaştırması
```

## Kurulum ve çalıştırma
Google Colab'da çalıştırmak için yukarıdaki "Colab'da aç" rozetine tıklayıp *Runtime → Run all* seçin. İlk hücre depoyu indirir, başka bir kurulum gerekmez.

Kendi bilgisayarınızda (Python 3.10 veya üzeri):
```bash
git clone https://github.com/merveuluser/ogrenci-basarisi-analizi.git
cd ogrenci-basarisi-analizi
pip install -r requirements.txt
python src/final_analiz.py     # tabloları ve şekilleri üretir (birkaç dakika)
pytest -v                      # testleri çalıştırır
```
Rastgele tohum 42 olarak sabit. Kütüphane sürümleriniz farklıysa sonuçlar biraz oynayabilir.

## Testler
| No | Tür | Neyi sınar? |
|---|---|---|
| TS1 | Birim, kara kutu | Geçme notunun sınır değerleri (0, 9, 10, 11, 20) |
| TS2 | Birim, kara kutu | Geçersiz notlarda hata verilmesi (−1, 21) |
| TS3 | Birim, beyaz kutu | Hipotez karar fonksiyonunun dalları |
| TS4 | Birim | Senaryo B'de G1 ve G2'nin girdiden çıkarılması |
| TS5 | Entegrasyon | Ön işleme çıktısının boyutu ve ölçeklenmesi |
| TS6 | Entegrasyon | Veri yükleme ve doğrulama |
| TS7 | Sistem | Vize bulgularının yeniden üretilmesi |
| TS8 | Sistem | Uçtan uca modelleme |

Son çalıştırma: 18 testin 18'i geçti. Rapor: [`sonuclar/test_raporu.html`](sonuclar/test_raporu.html)

## Literatür (özet)
| Kaynak | Veri | Yöntem | Projeye katkısı |
|---|---|---|---|
| Cortez & Silva (2008) | Bu projedeki veri seti | Karar ağacı, rastgele orman, SVM, sinir ağı; G1/G2 dahil-hariç senaryoları | Veri setinin özgün çalışması; senaryo kurgusu buradan alındı |
| Romero & Ventura (2010, 2020) | Derleme | Eğitsel veri madenciliği alanının genel görünümü | Kavramsal çerçeve |
| Shahiri vd. (2015) | Derleme | Başarı tahmininde kullanılan değişkenler ve yöntemler | Değişken seçimi gerekçesi |
| Yağcı (2022) | Türkiye, 1854 üniversite öğrencisi | RF, SVM, LR, NB, k-NN | Türkiye bağlamında karşılaştırma |
| Credé vd. (2010) | Meta-analiz | Devam ile notlar arasındaki ilişki | H3'ün kuramsal dayanağı |
| Aydın (2025); Zilyas & Yılmaz (2023) | Türkçe çalışmalar | Özellik seçimi, RF, CART | Türkçe literatürde benzer yaklaşımlar |

Tam künyeler makalenin kaynakça bölümündedir.

## Yapay zekâ kullanımı beyanı
Kodun, testlerin, diyagramların ve makale taslağının hazırlanmasında, metinlerin dilinin düzenlenmesinde yapay zekâ destekli bir asistandan (Claude) yararlanılmıştır. Analiz sonuçları kod çalıştırılarak elde edilmiştir.
