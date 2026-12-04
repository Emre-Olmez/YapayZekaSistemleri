"""
Senaryo 0 — Isparta kırsalında aşı rotası için konum verileri.

LOCATIONS listesinin İLK elemanı "depo"dur: aşı ekibi buradan çıkar ve tüm köyleri
gezdikten sonra buraya geri döner. Geri kalan 15 eleman ziyaret edilecek köylerdir.

NOT: Koordinatlar şimdilik OpenStreetMap'ten alınmış YAKLAŞIK değerlerdir.
Google Maps API anahtarı aktif olunca "address" alanları Geocoding API'ye
gönderilip gerçek koordinatlarla güncellenecek.
"""

LOCATIONS = [
    # --- Depo (başlangıç ve bitiş noktası) ---
    {"name": "Isparta Merkez (İl Sağlık Müdürlüğü)", "address": "İl Sağlık Müdürlüğü, Isparta", "lat": 37.7648, "lng": 30.5566},

    # --- Isparta Merkez ilçesine bağlı köyler ---
    {"name": "Yakaören",     "address": "Yakaören Köyü, Merkez, Isparta",     "lat": 37.7804, "lng": 30.4839},
    {"name": "Direkli",      "address": "Direkli Köyü, Merkez, Isparta",      "lat": 37.7218, "lng": 30.6176},
    {"name": "Aliköy",       "address": "Aliköy, Merkez, Isparta",            "lat": 37.8106, "lng": 30.6242},
    {"name": "Büyükhacılar", "address": "Büyükhacılar Köyü, Merkez, Isparta", "lat": 37.7913, "lng": 30.6400},
    {"name": "Kayıköy",      "address": "Kayıköy, Merkez, Isparta",           "lat": 37.8183, "lng": 30.4980},
    {"name": "Darıören",     "address": "Darıören Köyü, Merkez, Isparta",     "lat": 37.7163, "lng": 30.7241},
    {"name": "Kışla",        "address": "Kışla Köyü, Merkez, Isparta",        "lat": 37.6793, "lng": 30.7184},

    # --- Keçiborlu ---
    {"name": "Kılıç",        "address": "Kılıç Köyü, Keçiborlu, Isparta",     "lat": 37.8754, "lng": 30.3139},
    {"name": "Kuyucak",      "address": "Kuyucak Köyü, Keçiborlu, Isparta",   "lat": 37.8455, "lng": 30.2580},
    {"name": "Aydoğmuş",     "address": "Aydoğmuş Köyü, Keçiborlu, Isparta",  "lat": 37.9681, "lng": 30.2436},

    # --- Eğirdir ---
    {"name": "Akpınar",      "address": "Akpınar Köyü, Eğirdir, Isparta",     "lat": 37.8443, "lng": 30.8485},
    {"name": "Barla",        "address": "Barla Köyü, Eğirdir, Isparta",       "lat": 38.0191, "lng": 30.7816},
    {"name": "Sorkuncak",    "address": "Sorkuncak Köyü, Eğirdir, Isparta",   "lat": 37.8931, "lng": 30.9300},

    # --- Senirkent ve Sütçüler ---
    {"name": "Başköy",       "address": "Başköy, Senirkent, Isparta",         "lat": 38.1778, "lng": 30.6001},
    {"name": "Çandır",       "address": "Çandır Köyü, Sütçüler, Isparta",     "lat": 37.4482, "lng": 30.8944},
]
