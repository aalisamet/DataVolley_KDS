# OpenVolley KDS

**v2.32 · [Oyuncu Merkezi](docs/V2-PLAYER-PLAN.md)** · Maç seç → DataVolley → Takımım → Takımın oyuncularını incele. Aynı menüde bir maç başlatabilir veya Simülasyon ile iki hayali takım seçebilirsiniz.

**v2.29 · Final** · [Sunum](Reports/V2-Final.html) · [Kabul ve sürümler](Reports/V2-Final.md) · [Deney tablosu](ProjectParts/OpenVolleyKDS/reports/final-protocol.md) · [Yol haritası](docs/V2-FINAL-PLAN.md)

Voleybolda rotasyon kayıplarını ve oyuncunun hücum verimindeki düşüşü izler. Her alarmdan kaynak rallilere dönebilirsiniz.

**v2.15** · [Vaka raporu ve iki demo](Reports/V2-Rapor.md) · [Yerel sunum](Reports/V2-Sunum.html) · [Doğrulama sonuçları](ProjectParts/OpenVolleyKDS/reports/v2-validation.md)

[Adım adım V2 planı](docs/V2-PLAN.md) · [İş listesi](ProjectParts/OpenVolleyKDS/agents_logs/backlog.md) · [V1 sunumu ve rapor](Reports/README.md) · [Ekip rehberi](AGENTS.md)

```mermaid
flowchart LR
  A[Gerçek DVW dosyası] --> C[Python izleyicisi]
  B[Java simülasyonu] -->|REST| C
  C --> D[Rotasyon CUSUM]
  C --> E[Oyuncu hücum penceresi]
  D --> F[Alarm ve kaynak ralli]
  E --> F
  F -->|DVW| G[Yük ve rotasyon]
  G --> H[Pas, manşet, servis ve blok]
  H --> I[İnceleme önerisi ve kaynak ralliler]
```

| Ne yapmak istiyorsun? | Nereden başlamalı? | Beklenen sonuç |
|---|---|---|
| Gerçek maç izle | Aşağıdaki Python komutları | 2019 maçında 193 ralli |
| Yöntemleri karşılaştır | [66. ralli demosu](Reports/V2-Rapor.md) | Sabit ve öğrenilmiş kuralın farkı |
| Kontrollü kayıp üret | İkinci terminalde Java | P4 altıncı rallide alarm |
| Tüm sistemi doğrula | Kabul betiği | Birim, HTTP ve tarayıcı testleri |

### 66. rallide ne değişti?

| HOME 02 | 47–56 | 57–66 |
|---|---:|---:|
| Takım hücumlarından aldığı pay | 1/5 · %20 | 5/7 · %71,43 |
| 04'ün bu oyuncuya verdiği eşleşmiş paslar | 1/3 | 4/6 |

**Önce 65 ve 66'yı açın.** İki hata da P6'da. 61'de ise bloktan sonra oyun sürdü. Beş hücumda doğrudan blok kaybı yok. Bu gözlemler antrenöre inceleyeceği rallileri gösterir. Düşüşün nedeni belirsizdir.

[Çok değişkenli model](ProjectParts/OpenVolleyKDS/reports/v2-ml-decision.md) veri yeterliliği nedeniyle ertelendi. Uzman değerlendirmesi açık.

## V2 veri araştırması

[199 kayıtlık envanter](ProjectParts/OpenVolleyKDS/reports/v2-candidates.json) · [Kaynaklar ve kalite raporu](ProjectParts/OpenVolleyKDS/reports/v2-dvw-research.md)

| Yapısal kontrolden geçen | Pasla eşleşen hücum | İnceleme bekleyen |
|---|---|---|
| 189 maç ve 29.790 ralli | 44.483 / 46.736 (%95,18) | 7 maçta rotasyon uyarısı ve arşiv izinleri |

**v2.18** · [Takım geçmişi](ProjectParts/OpenVolleyKDS/reports/v2-team-history.md) ve [yerel kurulum](ProjectParts/OpenVolleyMonitor/README.md). İzleyicide beş pilot ve 189 doğrulanmış araştırma maçı açılabilir. Öğrenilmiş modeller yalnız iki pilot test maçında kullanılabilir.

## Gerçek maç ve öğrenilmiş analiz

**v2.17** · [Antrenör paneli](ProjectParts/OpenVolleyMonitor/README.md) 2019 kaydı hazırsa 66. ralliyi açar. Sağ üstteki **Maç seç** ile başka bir kayıt veya simülasyon başlatabilirsiniz.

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

## v2.15 · Tek komutla kabul

Beş kayıt hazırken proje kökünde Chrome veya Chromium kurulu bir Linux ortamında çalıştırın.

```sh
bash ProjectParts/OpenVolleyKDS/acceptance.sh
```

Betik ayrı yerel portlar kullanır ve açtığı Java sürecini kapatır. Python testlerini, iki deneyin tekrarını, rotasyon ve manşet raporlarını, dokuz bağlam denetimini, model uygunluk kararını, beş sentetik maçı ve Chrome içinde gerçek maçtan simülasyona geçişi kontrol eder. [Deney protokolü](ProjectParts/OpenVolleyKDS/reports/protocol.md) ve [uzman değerlendirmesi](ProjectParts/OpenVolleyKDS/reports/validation.md) sonuçların sınırlarını açıklar.
