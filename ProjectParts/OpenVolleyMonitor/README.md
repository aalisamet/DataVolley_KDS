# OpenVolleyMonitor

Yerel maç izleme uygulaması. Python standart kütüphanesiyle çalışır. Simülatörde oluşturduğu maçların rallilerini cursor ile çeker. OpenVolleyKDS analiz kodunu kullanarak yeni alarmları ve eşik üstünde kalan rallileri gösterir.

Önce komşu OpenVolleyKDS klasöründe Java uygulamasını 8080 portunda başlatın. Ardından bu klasörde:

```sh
python3 server.py
```

Tarayıcıda <http://127.0.0.1:8090> açın. Senaryoyu seçin, ralli satırına tıklayarak ham olay ve hesaplanan kanıtı inceleyin. Farklı portlar için `--port` ve `--simulator` parametreleri var. Maç oturumları süreç belleğindedir.

Isı haritası sentetik V5, X1 ve V6 kombinasyonlarını 4, 3 ve 2 numaralı hücum çıkış bölgelerine eşler. Simülatör topun iniş koordinatını üretmediği için bu ekran iniş ısı haritası göstermez.

## Planlanan final geliştirmeleri

Mevcut sürüm simülatör rallilerini ve varsayılan alarm kurallarını gösterir. OV-03, OV-07 ve OV-10 kapsamında gerçek DVW yeniden oynatma, öğrenilen model seçimi ve gerekçeli alarm ekranı planlandı. OV-11 kapsamında gerçek DVW bölge görünümü veri doluluğuna bağlıdır. [Ana proje isterleri](../OpenVolleyKDS/docs/bitirme-projesi/final-ekip-isterleri.md).
