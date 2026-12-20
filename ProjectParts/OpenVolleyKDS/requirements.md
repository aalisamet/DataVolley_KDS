# OpenVolleyKDS simülatör gereksinimleri

## Amaç ve kapsam

Java 25 ve Spring Boot ile belirli iki takım arasında sentetik salon voleybolu maçı üret. Bağımsız anomali servisi veriyi HTTP üzerinden okuyabilsin. Bu teslimat veri üreticisini kapsar. Gerçek DVW adaptörü, anomali servisi ve KDS ayrı geliştirme işleridir.

## Maç ve senaryolar

- `POST /v1/simulations` ile takım kimlikleri seçilir. Varsayılan eşleşme `MAVI`–`KIRMIZI`. `YESIL` alternatif takımdır. Her takımın altı sentetik oyuncusu vardır.
- `NORMAL` ve `ROTATION_SIDEOUT_SLUMP` senaryoları desteklenir. İkinci senaryo ev sahibi takım P4'te servis karşılarken altı ardışık kayıpla başlar. Sonrası normal seed tabanlı üretime döner.
- `INDOOR_DEMO_V1` en iyi beş set üzerinden oynanır. İlk dört set için hedef 25, beşinci için 15, fark en az iki. Demo süresini sınırlamak için bir takım 40'a ulaşınca sonraki ralliler o an öndeki takıma yazılır ve iki fark kuralı korunur. Bu politika demo modeline aittir.
- Karşılayan takım kazanırsa oyuncular bir pozisyon döner ve servis o takıma geçer. Set başlangıç ilk servisi HOME/AWAY dönüşümlüdür (senaryo AWAY ile başlar). Başlangıç dizilişi her sette sıfırlanır. Mola, oyuncu değişikliği ve libero değişimi modellenmez.
- Ralli, servis ve geçerli bir sonuç zinciri içerir. Hücum ve manşet kalite kodları beceriyle birlikte yorumlanır. Aynı seed, senaryo, takımlar ve sürüm aynı oyun olaylarını üretir. Maç kimlikleri ve yayın temposu bu garantinin dışındadır.
- `startedAt` ve `endedAt` boştur. Aksiyonlar ralli dizisinde tam indeks taşır. Fiziksel metrikler ve ePV üretilmez.

## Taşıma ve durum

Sürüm 1 REST ve sıralı cursor polling kullanır. Tüketici HTTP üzerinden kaldığı ralliden tekrar okuyabilir. WebSocket veya pub/sub ileride bildirim katmanı olarak eklenebilir. Cursor endpoint'i tekrar oynatmanın kaynağıdır.

- `POST /v1/simulations` 201 ve Location döndürür. İstek alanları `scenario`, `seed`, `intervalMs` (1–60000), `rulesetId`, opsiyonel `homeTeamId` ve `awayTeamId`.
- `GET /v1/matches/{matchId}` maç ve kadro metadatasını, `GET /v1/matches/{matchId}/rallies?after=0&limit=50` görünür ralli sayfasını döndürür.
- Maç dizisi bellekte, değişmez şekilde oluşturulur. Saat ilerledikçe her aralıkta bir ralli görünür. GET maç durumunu değiştirmez. Son ralli görünür olduğunda durum FINISHED olur. Sunucu yeniden başlatılırsa maçlar yeniden oluşturulmalıdır.
- Maç boyunca sequence 1'den artar. `after` hariçtir. `limit` 1–200. Boş sayfada cursor değişmez. FINISHED görülünce tüketici kalan sayfaları bitirir. İstemci aldığı son sequence değerini saklar.
- Geçersiz istek 400, bilinmeyen maç 404, desteklenmeyen takım, kural seti, senaryo ya da aynı takım eşleşmesi 422.

## Katman sınırları

- `api` HTTP sözleşmesi ve hata yanıtları.
- `application` maç oluşturma, yayın temposu, cursor sayfalama ve saklama portu.
- `domain` skor, servis, diziliş, ralli ve maç üretimi.
- `infrastructure` eşzamanlı bellek deposu.

Kabul, HTTP üzerinden tam maç tüketimi, deterministik üretim, skor ve servis tutarlılığı, tekrar okunabilir sayfalama ve P4 senaryosunun ilk altı rallisi ile doğrulanır. Gerçek maç dağılımıyla uyum ayrıca araştırılır.

## Kontrollü tam maç kabul senaryoları

- `P2_SIDEOUT_SLUMP` HOME P2'de başlar ve ilk altı ralli kaybedilir.
- `P4_RECOVERY` HOME P4'te ilk beş ralliyi kaybeder ve altıncı ralliyi kazanır.
- `ATTACK_EFFICIENCY_SLUMP` ilk beş rallide HOME'un aynı hücumcusu rakip blokta kalır.
- Üçü de kontrollü girişten sonra tam maçın sonuna kadar sentetik üretime devam eder. Mevcut ralli JSON şeması korunur.

## Final ürün gereksinimleri

Bu bölüm simülatör sözleşmesinin üstüne eklenecek ürün davranışını tanımlar. Tamamlanan ve planlanan işler [final ekip isterlerinde](docs/bitirme-projesi/final-ekip-isterleri.md).

- Gerçek analiz ve eğitim girdileri DataVolley DVW kayıtlarıyla sınırlıdır. Sentetik akış kontrollü test ve demo amacıyla kaynak etiketiyle ayrılır.
- OV-01–OV-03. Gerçek maç olayları izlenebilir bir eşlemeyle doğrulanır ve yerelde baştan sona yeniden oynatılabilir.
- OV-04–OV-08. Rotasyon ve hücum yöntemleri ayrılmış maçlarda eğitilir/kalibre edilir ve aynı uygun test verisinde kıyaslanır. Olasılık kalitesi, alarm sıklığı ve etiketli yarar ayrı raporlanır.
- OV-10. İzleme ekranı kaynak, model, ralli, skor ve gerekçeli takım/oyuncu alarmı gösterir. KDS çıktısı kanıtla desteklenen inceleme önerisidir.
- OV-09 ve OV-11. Manşet bağlamı ve gerçek bölge görünümü DVW kapsamasına bağlıdır. Pasör hareketi ve birinci tempo imkânı aktif kapsam dışıdır.
- OV-12 ve OV-13. Bir gerçek ve bir sentetik maçın uçtan uca kabulü, yeniden üretilebilir deney ve final raporu/sunumu teslim edilir.

## V2 gereksinimleri

[İş bazında girdiler, kapsam ve kabul testleri](../../docs/V2-PLAN.md) V2 için geçerlidir. P0 yük, rotasyon, alarm ilişkisi ve kanıtlı inceleme önerisini kapsar. P1 yalnız desteklenen maçlarda pas, manşet, servis ve blok bağlamını ekler. P2 yeterli bağımsız veri koşuluna bağlıdır. V1 dedektörleri ve beş maçın regresyonu korunur.

## v2.15 · Gerçek maç bağlamı

[İki demo ve kurallar](../../Reports/V2-Rapor.md) · [Kabul kanıtı](../../ProjectParts/OpenVolleyKDS/reports/v2-validation.md)

DataVolley modunda HOME 02 için 2019 maçının 66. rallisini açın. Yük, rotasyon, ortak ralliler ve koşullu temaslar Python izleyicisindeki `context.subjects` alanında bulunur. Pas için %80 eşleşme başlangıç varsayımıdır. Yük tek başına alarm üretmez. Java sözleşmesi korunur. Beş dosyalık pilot dışında yeni eğitim yapılmadı. Çok değişkenli model ve uzman değerlendirmesi açıktır.

## v2.19 · Final sınırları

[Final yol haritası](../../docs/V2-FINAL-PLAN.md) geçerli. Ücretli uzman ve yeni veri gerekmiyor. SRE teslim sonrasına bırakıldı. Gerçek veride betimsel bulgu, kontrollü deneyde tespit başarısı raporlanır. Arayüz değişikliği taslak aşamasında.
