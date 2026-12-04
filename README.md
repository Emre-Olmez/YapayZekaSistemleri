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

Sol menüden veri kaynağını, karınca sayısını ve iterasyon sayısını seç. **Rotayı hesapla** düğmesi turu, ziyaret sırasını ve iterasyon grafiğini gösterir. Diğer ACO parametreleri `config.py` dosyasındadır.

## Mesafe verisi

| Mod | Mesafe ve rota |
| --- | --- |
| Google Maps | Geocoding API ile doğrulanan duraklar, Routes API ile 16 × 16 yönlü sürüş mesafesi matrisi ve ACO ile ziyaret sırası. Turun parçaları Google Maps bağlantılarında açılır. |
| OpenStreetMap | Mevcut yaklaşık durak koordinatları, OSRM sürüş mesafeleri ve OpenStreetMap üzerinde yol ağını izleyen rota çizgisi. |

Google Maps için aynı projede **Geocoding API**, **Routes API** ve faturalandırma etkin olmalı. Anahtarını uygulamadaki gizli alana gir veya `GOOGLE_MAPS_API_KEY` ortam değişkeniyle ver.

Google Geocoding ve Routes verileri ilgili Google haritası ve sonuçlarında kullanılır. OpenStreetMap modu bağımsız olarak OSRM verisi kullanır. [Google Maps hizmet koşulları](https://cloud.google.com/maps-platform/terms/maps-service-terms)

Teslimden önce `isparta_asi_rotasi.ipynb` dosyasının ilk hücresindeki kimlik bilgilerini doldur.
