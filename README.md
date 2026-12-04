# Isparta Aşı Rotası

Senaryo 0. Isparta İl Sağlık Müdürlüğünden çıkıp 15 köyü ziyaret eden ve merkeze dönen turu ACO ile hesaplar.

## Kurulum ve çalıştırma

Windows PowerShell'de aşağıdaki komutları proje klasöründe çalıştır.

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m streamlit run main.py
```

Uygulama varsayılan olarak yalnızca yerel bilgisayardan erişilebilir.

Veri kaynağını, karınca sayısını ve iterasyon sayısını seç. **Rotayı hesapla** düğmesine bastığında harita, ziyaret sırası ve iterasyon grafiği ayrı sekmelerde açılır. Diğer ACO parametreleri `config.py` dosyasındadır.

## Mesafe verisi

| Mod | Mesafe ve rota |
| --- | --- |
| Google Maps | Geocoding API ile doğrulanan duraklar, Routes API ile 16 × 16 yönlü sürüş mesafesi matrisi ve ACO ile ziyaret sırası. Tur uygulama içinde haritada veya Google Maps bağlantılarında açılır. |
| OpenStreetMap | Mevcut yaklaşık durak koordinatları, OSRM sürüş mesafeleri ve OpenStreetMap üzerinde yol ağını izleyen rota çizgisi. |

Google Maps için aynı projede **Geocoding API**, **Routes API** ve faturalandırma etkin olmalı. Anahtarını uygulamadaki gizli alana gir veya `GOOGLE_MAPS_API_KEY` ortam değişkeniyle ver.

Uygulama içindeki harita için **Maps Embed API**'yi etkinleştir. Yalnızca bu API'ye ve tarayıcıda kullandığın yerel adrese (`http://127.0.0.1:8501/*` gibi) kısıtlı ayrı bir anahtarı, Git'in dışladığı `.env` dosyasında `GOOGLE_MAPS_EMBED_API_KEY` olarak tanımla. Bu anahtar tarayıcıya gönderilir. Alan boşken rota bağlantıları gösterilir.

Google Geocoding ve Routes verileri ilgili Google haritası ve sonuçlarında kullanılır. OpenStreetMap modu bağımsız olarak OSRM verisi kullanır. [Google Maps hizmet koşulları](https://cloud.google.com/maps-platform/terms/maps-service-terms)

Teslimden önce `isparta_asi_rotasi.ipynb` dosyasının ilk hücresindeki kimlik bilgilerini doldur.
