# OpenVolley KDS

Voleybolda rotasyon kayıplarını ve oyuncunun hücum verimindeki düşüşü izler. Her alarmdan kaynak rallilere dönebilirsiniz.

**Çalışan sürüm** V1 · **Geliştirme** v2.02 veri araştırması tamamlandı

[Adım adım V2 planı](docs/V2-PLAN.md) · [İş listesi](ProjectParts/OpenVolleyKDS/agents_logs/backlog.md) · [V1 sunumu ve rapor](Reports/README.md) · [Ekip rehberi](AGENTS.md)

```mermaid
flowchart LR
  A[Gerçek DVW dosyası] --> C[Python izleyicisi]
  B[Java simülasyonu] -->|REST| C
  C --> D[Rotasyon CUSUM]
  C --> E[Oyuncu hücum penceresi]
  D --> F[Alarm ve kaynak ralli]
  E --> F
  F -. V2 hedefi .-> G[Yük ve taktik bağlam]
```

| Ne yapmak istiyorsun? | Nereden başlamalı? | Beklenen sonuç |
|---|---|---|
| Gerçek maç izle | Aşağıdaki Python komutları | 2019 maçında 193 ralli |
| Yöntemleri karşılaştır | [66. ralli demosu](Reports/Demo.md) | Sabit ve öğrenilmiş kuralın farkı |
| Kontrollü kayıp üret | İkinci terminalde Java | P4 altıncı rallide alarm |
| Tüm sistemi doğrula | Kabul betiği | Birim, HTTP ve tarayıcı testleri |

> **V2 hedefi** 66. rallide oyuncunun hücum payı önceki 10 rallide 1/5 iken son 10 rallide 5/7 oldu. V2 bu değişimi alarmın yanında gösterecek. Beş denemeden neden veya yorgunluk çıkarılamaz.

## V2 veri araştırması

[199 kayıtlık envanter](ProjectParts/OpenVolleyKDS/reports/v2-candidates.json) · [Kaynaklar ve kalite raporu](ProjectParts/OpenVolleyKDS/reports/v2-dvw-research.md)

| Yapısal kontrolden geçen | Pasla eşleşen hücum | İnceleme bekleyen |
|---|---|---|
| 189 maç ve 29.790 ralli | 44.483 / 46.736 (%95,18) | 7 maçta rotasyon uyarısı ve arşiv izinleri |

Bu adaylar yalnız araştırmada incelendi. İzleyicide beş izinli kayıt açık.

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
