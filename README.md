# Isparta Aşı Rotası

Yapay Zekâ Sistemleri dersi, Senaryo 0. Aşı ekibi Isparta İl Sağlık Müdürlüğünden çıkar, 15 köyü birer kez ziyaret eder ve merkeze döner. Python uygulaması Karınca Kolonisi Optimizasyonu (ACO) ile toplam mesafeyi azaltan bir ziyaret sırası arar.

## Kurulum ve çalıştırma

Windows PowerShell'de aşağıdaki komutları proje klasöründe çalıştır.

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m streamlit run main.py
```

Sol menüden karınca sayısını, iterasyon sayısını, feromon ve mesafe etkisini ve buharlaşma oranını ayarla. **Rotayı hesapla** düğmesine bastığında haritada turu, tabloda ziyaret sırasını ve grafikte her iterasyonda bulunan en iyi mesafeyi görebilirsin.

## Mesafe verisi

Demo, mevcut yaklaşık koordinatlardan 16 × 16 Haversine mesafe matrisi üretir. Mesafeler kuş uçuşu kilometredir. Haritadaki çizgi ziyaret sırasını gösterir. Hesaplama Google API anahtarı gerektirmez. OpenStreetMap taban haritasının yüklenmesi için internet bağlantısı gerekir.

## Kod yapısı

- `data/coordinates.py` başlangıç noktası ve köyler.
- `core/matrix_utils.py` demo mesafe matrisi.
- `core/ant_algorithm.py` mesafe matrisini kullanan ACO.
- `visual/plotting.py` durak işaretleri ve rota çizgisi.
- `main.py` Streamlit ekranı.
- `isparta_asi_rotasi.ipynb` teslim için algoritmanın demo çalıştırması.

Teslimden önce notebook'un ilk hücresindeki kimlik bilgilerini doldur.
