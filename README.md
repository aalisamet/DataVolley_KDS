# OpenVolleyFinal

[İş planı](PROJECT_PLAN.md) · [Ekip rehberi](AGENTS.md) · [İzleyici](ProjectParts/OpenVolleyMonitor/README.md) · [Raporlar](Reports/README.md)

## Gerçek maç ve öğrenilmiş analiz

Python 3.10+ ile proje kökünden çalıştırın. İlk komut beş örneği indirir ve özetlerini denetler. Mevcut dosyaları tekrar indirmez.

```sh
cd ProjectParts/OpenVolleyMonitor
python3 prepare_matches.py
python3 server.py
```

[İzleyicide](http://127.0.0.1:8090) DataVolley, 2019-03-01 ve Öğrenilmiş · Fark CUSUM seçin. Örneğin 100 ms aralıkla başlatın. 193 ralli sonunda 7 rotasyon ve 5 hücum alarmı beklenir. Alarm düğmesi kanıtı açar. Aynı maçta Sabit · 10 ralli seçimi, hücum için aynı pencereyle karşılaştırma sağlar. İlk üç maç deneyin geçmişini oluşturur.

## Simülasyon

İzleyiciyi açık bırakın. İkinci terminalde proje kökünden Java 25 ve Maven ile çalıştırın.

```sh
cd ProjectParts/OpenVolleyKDS
mvn package
java -jar target/openvolley-kds-0.1.0.jar --server.address=127.0.0.1 --server.port=8080
```

Simülatör kaynağını, P4 düşüşünü ve seed 42 değerini seçin. Altıncı rallide skor 3,00 olur ve 2,50 eşiğini geçer.

## OV-12 · Tek komutla kabul

Beş kayıt hazırken proje kökünde Chrome veya Chromium kurulu bir Linux ortamında çalıştırın.

```sh
bash ProjectParts/OpenVolleyKDS/acceptance.sh
```

Betik ayrı yerel portlar kullanır ve açtığı Java sürecini kapatır. Python testlerini, iki deneyin tekrarını, rotasyon ve manşet raporlarını, beş sentetik maçı ve Chrome içinde gerçek maçtan simülasyona geçişi kontrol eder. [Deney protokolü](ProjectParts/OpenVolleyKDS/reports/protocol.md) ve [uzman değerlendirmesi](ProjectParts/OpenVolleyKDS/reports/validation.md) sonuçların sınırlarını açıklar.
