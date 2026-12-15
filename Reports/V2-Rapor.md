# OpenVolley v2.15 · Antrenör hangi rallilere geri dönmeli?

[Sunum](V2-Sunum.html) · [Çalıştırma](../README.md) · [Sürüm planı](../docs/V2-PLAN.md) · [Dokuz deney](../ProjectParts/OpenVolleyKDS/reports/v2-validation.md)

## 1 · Aynı alarm, daha ayrıntılı bir inceleme

2019 maçında HOME 02 için 66. rallide öğrenilmiş hücum alarmı açıldı. Önce 65 ve 66'yı, sonra 58 ve 63'ü açın. İlk çiftte P6'da iki hata var. İkinci çift aynı oyuncunun manşetten sonraki diğer iki ilk hücumunu gösteriyor. 61'de ise rakip blok teması oyunu bitirmedi.

| Soru | Gözlenen | Yorum sınırı |
|---|---|---|
| Oyuncu daha fazla hücum aldı mı? | 47–56 arasında 1/5, 57–66 arasında 5/7 | +51,43 yüzde puan takım içi pay. Sahada kalma süresi ölçülmedi. |
| Daha uzun geçmişte fark ne? | Maç başından 56'ya kadar 9/34 | +44,96 yüzde puan. Önceki pencere bu geçmişe dahil. |
| 04'ün eşleşmiş pasları nasıl dağıldı? | 02'ye 1/3 ve 4/6 | Hücum yüküyle aynı olayları içerir. Bağımsız ikinci kanıt sayılmaz. |
| İki hatadan önce kim servis attı? | AWAY 05, karşılayanlar 07 ve 14, bölgeler 9 ve 6 | Servisçinin niyeti bilinmiyor. |
| Blokla doğrudan kayıp var mı? | 0/5, 61'de oyun sürdü | Blok baskısı hakkında kesin hüküm verilemez. |

**Karar desteği** P6'daki iki manşet ve pas dizisini diğer iki ilk hücumla karşılaştırın. Alternatif pas seçeneklerini videoyla inceleyebilirsiniz. Kayıtlar oyuncu değişikliği veya yorgunluk teşhisi için yeterli kanıt sağlamıyor.

## 2 · Hesap ve veri akışı

Java 25 simülatörü kontrollü ralli üretir. Gerçek maçta Python izleyicisi yerel DVW dosyasını doğrular. Her ralli önce mevcut analiz motoruna girer. Ardından Python yalnız o ana kadar gözlenen temasları kullanarak açıklamayı ekler. Java API'si ve model dosyaları korunur.

- **Rotasyon** Servis karşılayan takımın ralli başındaki pasör pozisyonu izlenir. Fark CUSUM değeri S = max(0, önceki S + p − kazanım − 0,15). S > h olduğunda ihlal başlar. Sabit p = 0,65 ve h = 2,50. Öğrenilmiş yöntemde geçmiş maçlar p'yi, ayrı ayar maçı h'yi belirler. [Olabilirlik yöntemi](../ProjectParts/OpenVolleyKDS/reports/likelihood.md) farklı birikim kullanır.
- **Hücum** Verim = (sayı − hata − blokla kayıp) / deneme. Sabit ve öğrenilmiş karşılaştırmada aynı sette on ralli ve oyuncu başına en az beş hücum aranır. Demo beş rallidir. 66'da −0,20 sabit −0,40 sınırını geçmez. Beklenen 0,2783 çıkarıldığında −0,4783, öğrenilen −0,3737 sınırının altında kalır. [Eğitim ve ayar bölmeleri](../ProjectParts/OpenVolleyKDS/reports/protocol.md) maç bazında ayrıdır.
- **Bağlam** Takım hücum payı için iki tam onluk pencere gerekir. Alarmı tetikleyen hücumlarla on rallilik pay karşılaştırması ayrı tutulur. Eksik forma veya sıfır paydada pay verilmez. Pas dağılımı, o ana kadarki takım hücumlarının en az %80'i pasla eşleşince ve iki pencerede ortak pas veren olunca açılır. %70, %80 ve %90 kontrolleri panelde görülebilir. Bu oranlar ürün varsayımıdır. 2020'de eşleşme yetersizdir.
- **İlişki** Aynı sette, aynı takım ve farklı alarm türleri için son on rallideki alarm başlangıçları ile ortak kaynaklar aranır. İhlal sürerken yeni alarm açılmaz. İki hata inceleme önerisine yol açabilir. Bu kuralın taktik değeri henüz ölçülmedi.

## 3 · İki canlı demo ve tekrar

1. [Kurulumdan](../README.md) sonra Java ve izleyiciyi açın. Simülatörde seed 42 ile P4 düşüşünü, ardından P4 toparlanmasını seçin. İlk beş kayıp 2,50'ye ulaşır. Altıncı kayıp 3,00 ile alarm açar. Altıncı ralliyi kazanmak 2,00'a indirir. Sentetik kayıtlar eğitim dışında tutulur.
2. DataVolley → 2019-03-01 → Öğrenilmiş · Fark CUSUM → 20 ms. HOME ve HOME 02 filtreleriyle #66'yı açın. Kaynak düğmelerinden 65 ve 61'e dönün. Sabit · 10 ralli ile yeniden başlatın. Aynı ralliyi satır listesinden açıp alarm farkını gösterin.

Beş örnek hazırken proje kökünde çalıştırın.

```sh
bash ProjectParts/OpenVolleyKDS/acceptance.sh
```

Beş maçta 828 ralli, 826 geçerli rotasyon ve 1.141 hücum var. Dokuz yöntem-maç çalıştırmasında 47 alarmın 47'si kaynak ve öneri içerdi. Tekrar eden alarm kimliği, hatalı bağ, açıklamasız alarm ve bağlamın değiştirdiği sonuç sayıları sıfır. Yöntemler aynı rallileri tekrar işlediği için 47 bağımsız vaka yok.

## 4 · Sınırlar ve sonraki deney

[Beş pilotun kaynakları](../ProjectParts/OpenVolleyKDS/reports/quality.md) sabit sürümlerden doğrulanır. Ham maçlar dağıtılmaz. [199 yeni aday](../ProjectParts/OpenVolleyKDS/reports/v2-dvw-research.md) için eğitim izni doğrulanmadı. [Çok değişkenli model](../ProjectParts/OpenVolleyKDS/reports/v2-ml-decision.md) aynı organizasyondan doğrulanmış maçlar sağlanana kadar ertelendi. Mevcut istatistiksel modeller kullanılabilir.

Önce antrenör alarmları görmeden düşüş aralıklarını işaretlemeli. Ardından yalnız eşik gösteren ekranla kanıtlı ekranın inceleme süresi ve öneri yararı karşılaştırılmalı. [Kör inceleme](../ProjectParts/OpenVolleyKDS/reports/validation.md) yapılana kadar saha başarısı bilinmiyor.
