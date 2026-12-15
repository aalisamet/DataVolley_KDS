# OpenVolley V2 geliştirme planı

**Ürün sorusu** Bir performans alarmı açıldığında, antrenör aynı dönemde değişen hangi oyun göstergelerini hangi ralliler üzerinden doğrulayabilir?

[Çalışan sürüm](../README.md) · [İş sırası](../ProjectParts/OpenVolleyKDS/agents_logs/backlog.md) · [Karar kaydı](../ProjectParts/OpenVolleyKDS/agents_logs/changes.md)

V1 tabanı `84fd2ae`. V2.01 bu planı, V2.02 veri araştırmasını teslim eder. Aşağıdaki hedeflerin sonuçları [v2.15 raporunda](../Reports/V2-Rapor.md) yer alır.

## Hedef akış

```mermaid
flowchart LR
  A[Doğrulanmış DVW] --> B[Alan ve temas kontrolü]
  B --> C[Geçerli takım ve oyuncu pencereleri]
  C --> D[Mevcut hücum ve rotasyon dedektörleri]
  C --> E[Yük ve rotasyon bağlamı]
  C --> F[Koşullu pas, manşet, servis ve blok]
  D --> G[Alarm ile kanıtı eşleştir]
  E --> G
  F --> G
  G --> H[Antrenörün inceleyeceği ralliler]
  I[Java simülasyonu] -. kontrollü kabul .-> D
```

**Sınırlar.** Gerçek maçlar ve model girdileri yalnız DataVolley DVW. Uzman işaretleri değerlendirmede kullanılır. Otomatik değişiklik, kusur veya yorgunluk tanısı, pasör hareketi, birinci tempo imkânı ve maç galibi tahmini kapsam dışı. Gerçek zamanlı ticari bağlantı iddiası yok. Beş izinli maçın dışındaki kayıtlar önce çevrimdışı incelenir. Java 25, Spring Boot, N katmanlı simülasyon ve mevcut Python izleyicisi korunur. Ayrı Python projesine taşıma, yeni servis, saklama, yeni dış sözleşme veya izin listesini genişletme ayrıca değerlendirilir. Önceki model seçimi ve kanıt alanı onayıyla sınırlı kalınır.

## Teslim takvimi ve bağımlılıklar

| Sürüm | Öncelik | Sorumlu alan ve teslim | Önkoşul | Çıkış kanıtı |
|---|---|---|---|---|
| v2.01 | P0 | Ekip, kapsam ve görsel rehber | V1 | Durum ve bağlantı kontrolü |
| v2.02 | P0 | Veri, ayrıntılı DVW araştırması | 01 | Kaynak, lisans, kapsama ve dışlama raporu |
| v2.03 | P0 | Veri, kalite kontrolü ve temas eşlemesi | 02 | Beş dosyada tekrar üretilebilir ölçüm |
| v2.04 | P0 | Analiz, hücum payı | 03 | 66. ralli yük testi |
| v2.05 | P0 | Analiz, oyuncu ve rotasyon | 03 | P1–P6, set ve kimlik sınırları |
| v2.06 | P0 | Analiz, alarmları bulgularla ilişkilendirme | 04, 05 | Gelecek bilgisi ve çift sayım testi |
| v2.07 | P0 | KDS, kanıt ve inceleme önerileri | 06 | Olumlu, karşıt ve yetersiz kanıt örnekleri |
| v2.08 | P0 | İzleyici, alarm ayrıntısı ve grafikler | 07 | Gerçek ve sentetik tarayıcı kabulü |
| v2.09 | P1 | Pas dağılımı | 03, 07 | 2019 açık, 2020 yetersiz |
| v2.10 | P1 | Manşetten ilk hücuma geçiş | 03, 07 | Geçiş hücumu ve ace dışlaması |
| v2.11 | P1 | Rakip servis dağılımı | 03, 07 | Oyuncu ve bölge ayrı paydalar |
| v2.12 | P1 | Blok ve hücum ilişkisi | 03, 07 | Temas ve doğrudan sayı ayrımı |
| v2.13 | P0 | Doğrulama, senaryolar ve uzman incelemesi | 08 ve açılan P1 işleri | Kontrollü vaka matrisi ve gerçek maç yükü |
| v2.14 | P2 | Araştırma, çok değişkenli model | 02, 13 ve yeterli veri | Deney karşılaştırması veya gerekçeli erteleme |
| v2.15 | P0 | Teslim, regresyon, rapor ve sunum | 13, 14 kararı | Tek komut, iki demo, izlenebilir sonuçlar |

İlk çalışan teslim v2.08’dir. P1 fonksiyonları maç başına bağımsız açılır. P2 ertelenirse çekirdek teslim devam eder. Sürüm numaraları iş sırasını belirtir. V1 uzun dönemli istatistikleriyle yeni deneyler ayrı raporlanır.

## 1. Veri hazırlığı ve tutarlılık

### v2.02 · Kaynak seçimi

1. Erişimi açık kaynaklarda tam salon maçlarını ara. Aynı lig, sezon ve takımların tekrar ettiği, ayrıntılı temas sırası bulunan dosyalara öncelik ver.
2. URL, sabit sürüm, indirme koşulu, dosya özeti ve benzersiz maç kontrolünü kaydet. Açık bir kod lisansının üçüncü taraf maç kayıtlarını kapsadığını varsayma. Ham dosya, kadro ve kişisel bilgi yayımlama.
3. Set ve maç sonuçlarını, geçerli puan sayısını, ralli başı rotasyonu, forma ve değerlendirmeyi kontrol et. Özet tablo, örnek kod ve eksik maçları ayrı listele.
4. Sonuçları doğrulanmış aday, inceleme bekleyen ve dışlanan olarak ayır. Araştırma sırasında model eğitme, kronolojik V1 bölmelerini veya izin listesini değiştirme.

### v2.03 · Veri kalitesi ve temas eşlemesi

- Maç kimliği içerik özetiyle, oyuncu maç + taraf + forma ile tanımlanır. Aynı karşılaşmanın iki farklı scout kaydını tarih, takım, set skorları ve puan dizisiyle ara. Bunları farklı veri bölmelerine dağıtma.
- [Mevcut eşlemeyi](../ProjectParts/OpenVolleyKDS/analysis/check_mapping.py) temel al. Her temasta kaynak sırasını koru. Ralli, set veya rakip teması üzerinden pas-hücum bağı kurma. Tek rallide birden çok hücumu ayrı deneme say.
- Maç düzeyinde kayıt profili, beceri sayıları, geçerli kod ve eşleşen temas oranlarını raporla. Ekranda her analiz için kullanılabilir, kısıtlı veya yetersiz durumunu, pay/paydayı ve eksik alan gerekçesini ver. Eksik veri sıfır başarı sayılmaz.
- Çevrimdışı dosya kalitesi ile karar anındaki kapsama ayrıdır. Canlı değerlendirmede o ana kadar görülen olayları kullan. Gelecek ralliler değiştirilince eski alarm ve açıklamalar aynı kalmalı.
- V1 kabulü 828 puan, 826 rotasyon gözlemi ve 1.141 hücumdur. Kaynak profili bilinmiyorsa ham kodu koru. Farklı anlamdaki sembolleri aynı kategoriye zorla eşleme.

## 2. P0 analizi ve KDS

### v2.04 · Hücum yükü

Alarm zamanı t için aynı sette güncel aralık [t−9,t], karşılaştırma [t−19,t−10]. Ayrı uzun referans maçın başından t−10 dahil tüm geçmişidir. İlk sette ve set başında eksik önceki pencereyi işaretle. Aktif pencere referansa giremez.

**Hücum payı = oyuncunun geçerli hücumları / aynı takımın geçerli hücumları.** Yüzde puan değişimi 100 × (güncel pay − önceki pay). Payda sıfırsa oran tanımsızdır. Bilinen ve bilinmeyen formaları ayrı say. Kimliği belirsiz denemeleri saklama, kapsama oranını belirt. Oyuncu saha süresi doğrulanamıyorsa sonucu takım hücum payı olarak adlandır. Yük artışı tek başına alarm açmaz.

**Kabul vakası.** 2019 HOME 02 için 47–56 arasında 1/5, 57–66 arasında 5/7 ve önceki maç geçmişinde 9/34. Önceki pencereye göre +51,43 yüzde puan, geçmişe göre +44,96 puan. İki referansı aynı etikette gösterme. Pencerede beş denemenin küçük örneklem olduğunu belirt.

### v2.05 · Rotasyona göre oyuncu

- Hücum eden tarafın ralli başı pasör konumuna göre P1–P6 kırılımı üret. Bu alan oyuncunun saha koordinatı değildir. Servis karşılamada ilk hücumu ve devam hücumunu ayır. Rotasyon side-out paydasına yalnız alıcı takım girer.
- Deneme, sayı, hata, blok ve net verim = (sayı − hata − blok) / deneme. Aynı oyuncunun diğer rotasyonlarını ve kendi geçmişini paydalarıyla göster. Eksik konum için ayrı sayaç tut.
- 2019 örneğinde 65 ve 66. ralliler P6 içinde iki hata olarak görünmeli. İki hatadan kalıcı bir rotasyon zayıflığı çıkarma. Takım değişimi, aynı forma, bilinmeyen konum ve set geçişini test et.

### v2.06 · İlişkilendirme

1. Alarmı maç, set, taraf, tür, özne ve başlangıç sırasıyla tekilleştir. Aynı ihlal sürerken yeni kart açma.
2. Hücumda tetikleyen pencereyi, rotasyonda aynı öznenin son sıfırdan başlayan CUSUM birikimini kullan. Yalnız bu aralıkta aynı takım ve doğrulanmış bağ bulunan temasları ekle. Rakip servisi ve bloğu açık karşı taraf ilişkisiyle bağla.
3. Bulguları özne, ölçüm, referans, payda, ralli numaraları ve veri eksikleriyle saklanabilir biçimde hesapla. Örtüşen gözlemleri bağımsız istatistiksel kanıt sayma. Yük ve pas payı aynı hücumlara dayanıyorsa ortak kanıtı bir kez göster.
4. Yeniden okuma, sıra boşluğu, set değişimi, yalnız rakipte alarm ve gelecek skorun değişmesi için otomatik test ekle. Kopya okuma önceki toplamları değiştirmemeli.

### v2.07 · Kanıta dayalı karar kuralları

| Durum | Ekrandaki inceleme önerisi | Kısıt |
|---|---|---|
| Verim düşmüş ve hücum payı artmış | İlgili hücumların dağılımını ve alternatifleri incele | Ölçümleri ve örneklem uyarısını ver |
| P6 içinde hatalar toplanmış | P6’daki manşet ve hücum zincirlerini aç | Konum kayıtsızsa önerme |
| Rakip blok sayısı görülmemiş | Bu pencerede blokla kayıp bulunmadığını göster | Blok baskısı olmadığı sonucunu çıkarma |
| Pas veya manşet kapsamı eksik | Desteklenmeyen açıklamayı bastır | Eksik payda ve nedeni açık kalsın |
| Alarm yok veya pencere eksik | Durumu göster, taktik yönlendirme yapma | İki durumu ayrı tut |

Kuralları deterministik ve sürümlü tut. Her öneriden kaynak rallilere dönülebilsin. Destekleyen bulgu, karşı bulgu, bilinmeyen ve alternatif inceleme ayrımı kullan. Sayısal güven yüzdesi üretme. Küçük örneklerde yalnız gözlem sun. Öneri eşikleri veriyle doğrulanana dek hipotez olarak belgelenir.

### v2.08 · İzleme deneyimi

- Üstte veri kaynağı, maç, set, skor, model sürümü ve veri kalitesi. Altında alarm zaman çizelgesi, takım ve oyuncu filtresi, altı rotasyon hücresi ve seçili oyuncunun geçmişi.
- Alarm seçilince gözlenen ve beklenen verim, CUSUM ve sınırı, iki pencerenin yük payları, ilişkilendirilmiş kanıtlar ve tıklanabilir ralli dizisi aynı ekranda açılır. Eksik hücreler boş değer işareti ve gerekçeyle gösterilir.
- Eşik üzerindeki devam durumunu yeni alarmdan ayır. Renkle birlikte metin kullan. Klavye ile seçim, dar ekranda okunabilirlik, kaynak değiştirince temiz durum ve iki oturum izolasyonu tarayıcı testine girer.
- V1 sabit ve öğrenilen seçenekler korunur. 2019 ralli 66 için verim −0,20, beklenen 0,2783, sapma −0,4783, sınır −0,3737. Sabit −0,40 kuralı sessiz kalmalı. Yeni bağlam mevcut dedektör sonucunu değiştirmemeli.

## 3. P1 koşullu analizler

Her P1 işi için aynı aralıkta kayıt sayısı, uygun temas ve dışlama gerekçeleri raporlanır. Bir özelliğin kullanılamaması diğerlerini kapatmaz. Kapsama yeterliliği için önerilen başlangıç kuralı, pas eşlemesinde en az %80 ve karşılaştırılan iki pencerede de en az bir uygun eşleşmedir. Bu bir ürün denemesi varsayımıdır. Küçük sayılar yalnız betimlenir. Eşiğin etkisi %70, %80 ve %90 duyarlılık tablosuyla sunulur.

### v2.09 · Pas dağılımı

Aynı takımın art arda kaydedilen E ve A temaslarını eşle. Pas veren ve hücum eden oyuncu kimliğini doğrula. Pasör başına oyuncu payı = eşleşen ilgili hücumlar / o pasörün eşleşmiş tüm hücumları. İsteğe bağlı H = −Σ p log₂ p ile çeşitliliği göster. Sıfır olasılığı atla. Farklı sayıdaki kullanılabilir oyuncuları gözet. Tüm pasların niyetini bu oranla özdeşleştirme.

2019’da 246/254, 2020’de 2/215 doğrudan eşleşme beklenir. 2019 HOME 04’ten 02’ye 1/3 ve 4/6 beklenir. 61. rallide doğrudan aynı takım pası bulunmayan hücum pay hesabında kalır, pas paydasına girmez.

### v2.10 · Manşet ve ilk hücum

Servis sonrası alıcıdaki R, isteğe bağlı E ve ilk A arasındaki sıralamayı doğrula. Rakip temasıyla zinciri kes. Ace, manşet hatası, manşetsiz servis, eksik pas ve serbest topu ayrı etiketle. Geçiş hücumlarını ilk hücumla birleştirme. Profil doğrulanmadığında yalnız sembol ve frekans ver. Manşet sonrası tahmin ile ralli sonrası açıklamanın zamanını ayır. [V1 pilotunda](../ProjectParts/OpenVolleyKDS/reports/reception.md) hata arttığı için manşet seçeneğini kendiliğinden ana modele ekleme.

### v2.11 · Rakip servis dağılımı

Rakip servisçi başına karşılayan forma dağılımı ve geçerli servis varış bölgesi dağılımını ayrı hesapla. Servis hatası, karşılayan kimliği bilinmeyen ace ve bölgesiz kayıt ayrı sayılır. Yön konisini bölgeye çevirme. Karşılayan oyuncuyu bilinçli hedef seçimi olarak sunma. 2019’da 65 ve 66. rallilerde aynı servisçi ile iki farklı karşılayan doğrulanmalı. 193 servis bölgesi sayılmalı.

### v2.12 · Hücum ve blok

Hücum değerlendirmesi ile hemen sonraki rakip blok kaydını ayrı ölç. Blokla doğrudan kayıp oranı = doğrulanmış blokta kalan hücum / geçerli hücum. Blok temasıyla devam eden hücum ayrı kategoridir. Çelişkili sembolleri ve eşleşmeyen blokları işaretle. 2019 HOME 02 için 57–66 aralığında sıfır doğrudan blok kaybı beklenir. 61. rallide rakip blok teması bulunması bu sonucu değiştirmez.

## 4. Deney ve teslim

### v2.13 · Doğrulama

- Kontrollü girdilerde yük artışı tek başına, yük artışı ve verim düşüşü birlikte, yetersiz pas, çelişkili blok, aynı forma ve farklı takım, P2/P4, toparlanma ve set geçişini sına. Java sözleşmesini değiştirmeden önce Python sabit test girdilerini kullan.
- Beş V1 dosyasını ve iki test turunu geriye dönük karşılaştır. 2019’da öğrenilmiş fark yöntemiyle 7 rotasyon ve 5 oyuncu alarmı beklenir. Alarm sayısı, açıklama kapsaması, hatalı bağ, mükerrer kayıt ve açıklamasız alarm sayılarını ayrı ver.
- Uzman varsa [kör inceleme protokolünü](../ProjectParts/OpenVolleyKDS/reports/validation.md) uygula. Alarm doğruluğuyla önerinin yararlılığını ayrı puanla. Uzman yoksa saha doğruluğu, hassasiyet ve yakalama oranı iddiası üretme.

### v2.14 · Çok değişkenli model kararı

Aynı organizasyondan bağımsız maçlar, tutarlı profil ve maç bazında kronolojik eğitim, ayar, test bölmeleri gerekir. Örtüşen pencereleri farklı bölmelere dağıtma. Tekrarlı scout kayıtlarını birlikte tut. Yalnız eğitim bölümünde ölçekleme ve eksik değer işlemi öğren. En az bir sezon içi tutarlılık incelemesi, maç bazında belirsizlik ve veri miktarı arttıkça sonuçların kararlılığını gösteren eğri hazırla. Beş pilot maçla model yayınlama.

Koşullar karşılanırsa önce sağlam bir istatistiksel referans ile Isolation Forest adayını aynı tam gözlemlerde karşılaştır. Deney için yük, verim, manşet ve blok oranlarını değerlendir. Alarm yoğunluğu, gecikme, farklı maçlarda kararlılık ve varsa uzman yararı ölçülür. Ek bağımlılık ve üretime alma ayrı karar gerektirir. Yetersizse gerekçeyi raporla ve P0 teslimini koru.

### v2.15 · Sürüm kabulü

V1 kabul komutunu, V2 karşılaştırmalarını ve tarayıcı kontrollerini tek çalıştırmada doğrula. P4 sentetik kontrol ve 66. ralli gerçek vaka demosunu güncelle. Veri lisansları, yöntem sınırlılıkları, öğrenilen ve sabit parametreler, açık işler ve tekrar komutlarını rapor ve sunuma ekle. V1 belgelerini sürüm geçmişi olarak koru.

## Ekip işleyişi

Her teslim için çalışma alanı, bağımlılıklar, örnek girdi, beklenen hesap, test komutu ve gerçekleşen sonucu aynı iş kimliğiyle bağla. Değişen davranışı Türkçe açıkla. İngilizce commit başlığı örneği `v2.04 Calculate player attack share over matched rally windows`. Doküman ve araştırma commitleri de bu sıraya girer. Aynı teslimde ek düzeltme gerekiyorsa aynı sürüm kimliğini koru. Git etiketi ve Java paket sürümü bu kuralla otomatik değişmez.

## Gerçekleşen teslimler

v2.01 kapsamı ve [v2.02 veri araştırması](../ProjectParts/OpenVolleyKDS/reports/v2-dvw-research.md) tamamlandı. v2.03–12 beş dosyaya uygulandı. [v2.13 doğrulaması](../ProjectParts/OpenVolleyKDS/reports/v2-validation.md) ve [v2.14 erteleme kararı](../ProjectParts/OpenVolleyKDS/reports/v2-ml-decision.md) kaydedildi. v2.15 ile kabul ve sunum hazır. Uzman değerlendirmesi açık.
