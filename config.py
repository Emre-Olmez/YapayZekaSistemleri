"""ACO varsayılan parametreleri. Arayüzden değiştirilebilir, buradan da kolayca ayarlanabilir."""

N_ANTS = 20          # her iterasyondaki karınca sayısı
N_ITERATIONS = 100   # iterasyon sayısı
ALPHA = 1.0          # feromonun etkisi
BETA = 5.0           # mesafenin (yakınlığın) etkisi
RHO = 0.5            # buharlaşma oranı (0-1 arası)
Q = 100.0            # bir karıncanın bıraktığı feromon miktarı katsayısı
RANDOM_SEED = 42     # aynı sonucu tekrar almak için sabit tohum
