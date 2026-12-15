# OpenVolleyKDS final geliştirme ve doğrulama planı

Bu plan, mevcut sentetik demo ve gerçek maç pilotu üzerine dört aday geliştirme önerir. İş sırası veri bağımlılıklarına göre verilmiştir. Uygulama durumunu ve sonuçları görmek için [gerçek maç rotasyon deneyi](../../reports/ogrenilen-rotasyon-cusum.md), [hücum deneyi](../../reports/ogrenilen-hucum-modeli.md) ve [final sunumu literatürü](final-sunum-literatur.md) kullanılabilir.

## Araştırma sorusu ve final teslimatının çekirdeği

**Gerçek maç geçmişinden öğrenilen rotasyon ve maç bağlamı, bir takımın servis karşılama performansındaki düşüşleri sabit kurallara göre daha yararlı biçimde işaretleyebilir mi?**

Ana teslimat, gerçek DVW dosyasından izleme ekranına uzanan tekrarlanabilir bir demo ve aynı test maçlarında adil yöntem karşılaştırmasıdır. Oyuncu hücum modeli, aynı akışın ikinci kullanım örneğidir. Aşağıdaki ilk iki geliştirme çekirdeği güçlendirir. Üçüncü ve dördüncü geliştirmeler veri ve süreye göre değerlendirilir.

## 0. Ortak hazırlık — Veri ve değerlendirme

Gerçek maç analizinin tek olay kaynağı DataVolley (.dvw) kayıtlarıdır. Simülatör kontrollü yazılım testi sağlar. Varsa uzman etiketleri değerlendirmede kullanılır ve model girdilerine eklenmez.

- Mümkünse aynı lig ve seviyeden daha çok tam DVW maçı edin. Erişim koşullarını, maç tarihlerini, kod profilini, kaynak sürümünü ve dosya özetlerini kaydet.
- Maç, set, ralli sırası, servis atan takım, galip ve ralli başı rotasyon alanlarını denetle. Manşet kodu, hücum kombinasyonu, koordinat ve zaman için kapsama oranını maç bazında çıkar. Eksik alanları bilinmeyen tut.
- Maçları kronolojik olarak eğitim, kalibrasyon ve son test gruplarına ayır. Aynı maçın rallileri gruplar arasında paylaşılmasın. Eğitim ve kalibrasyon tamamlandıktan sonra test maçlarında ayar değiştirme.
- Antrenör veya analist erişimi varsa yöntemlerin alarm yerlerini göstermeden, maç videosunda incelemeye değer düşüş dönemlerini ve takım/rotasyon öznesini işaretlet. Etiket yoksa kontrollü bozulmalar üzerinde tetikleme gecikmesini ölç. Gerçek maçlarda alarm yükü ve olasılık kalitesi raporlanabilir, ancak uzman etiketi olmadan doğru veya yanlış alarm oranı raporlanmaz.

**Kabul:** Veri envanteri, yeniden üretilebilir maç ayrımı ve önceden tanımlanmış ölçütler hazır. Yeni maç edinilemezse mevcut beş maçlık deney pilot olarak kalır. Yapay veri entegrasyon testi sağlar ve gerçek maç doğrulamasının yerini tutmaz.

## 1. Olabilirlik oranlı rotasyon CUSUM — İlk uygulama

- Mevcut fark CUSUM’u ile aynı ralli başı side-out olasılığı p₀ kullanılır. Alternatif p₁, araştırma ekibinin yakalamak istediği önceden belirlenmiş performans düşüşünü temsil eder ve p₁ < p₀ olur. Aday düşüş büyüklüğü kalibrasyon grubunda seçilir veya sportif gerekçeyle daha önce sabitlenir.
- Her karşılanan rallide x ∈ {0,1} için skor katkısı x·log(p₁/p₀) + (1−x)·log((1−p₁)/(1−p₀)). Sayaç max(0, önceki sayaç + katkı) ile güncellenir. Takım, rotasyon ve set ayrımı mevcut yöntemle aynıdır.
- Sabit demo kuralını tarihsel referans olarak raporla. Birincil kıyasta fark CUSUM’u ile olabilirlik oranlı CUSUM’a **aynı** p₀ ve aynı kalibrasyon alarm bütçesini uygula. Eşik etkisini ayırmak için fark CUSUM’unda sabit %65, öğrenilmiş genel oran ve öğrenilmiş rotasyon oranını da kalibre edilmiş eşiklerle dene.
- Kontrollü pozitif ve toparlanma senaryolarında ralli bazında davranışı sınayıp gerçek test maçlarında maç başına yeni alarm sayısı ve alarm sürelerini karşılaştır. Etiketli düşüşlerde yakalama ve gecikmeyi ayrıca ölç.

**Kabul:** Negatif ve pozitif katkı yönleri, eksik olay, set sıfırlaması ve eşik sınırı testlerden geçer. Her yöntemin ayarları ve alarm listesi aynı test maçları için üretilir.

## 2. Manşet kalitesiyle side-out modeli — Kapsama yeterliyse

- DVW manşet değerlendirmesini hücumdan ve ralli sonucundan önce eşle. Kodu scout profiline göre yorumla. Ralliyi zaten bitiren manşet hataları ve ace vakalarında sonuç bilindiği için bunları manşet sonrası tahmin örneği sayma. Ralli öncesi genel rotasyon izleme bu olayları işlemeye devam edebilir.
- Rotasyon referansı ile rotasyon ve manşet kalitesini birlikte kullanan basit bir olasılık modelini aynı, manşet sonrası değerlendirilebilir alt kümede karşılaştır. Öncelikli aday düzenlileştirilmiş lojistik regresyondur. Yetersiz veya eksik manşet verisinde rotasyon referansına dön ve bu dönüşü raporla.
- Brier skoru, tahminlerin gözlenen kazanma oranıyla uyumu ve alarm yükü raporlanır. Ham puan, gelecekteki hücum sonucu veya aynı rallinin son skoru modele girdi olamaz.

**Kabul:** Analiz çıktısı özelliklerin tahmin anından önce mevcut olduğunu, ortak test alt kümesini ve modelin kaç gözleme uygulanabildiğini gösterir. Manşet eklemenin katkısı ayrı bir deney olarak raporlanır.

## 3. Pasör hareketi ve birinci tempo imkânı — Aktif kapsam dışında

DataVolley kayıtlarında bulunabilen pasör rotasyonu, manşet değerlendirmesi ve hücum kombinasyonları analiz için kullanılabilir. Pasörün sürekli hareketini veya pas anında hangi hücum seçeneklerinin kullanılabilir olduğunu mevcut DVW alanlarından güvenilir biçimde çıkaramayız. Bu iki özellik için ayrı bir veri toplama çalışması planlanmıyor. Birinci tempo kullanımı, kod profili ve doluluk yeterliyse gözlenen hücum davranışı olarak ayrıca sayılabilir.

## 4. Maç galibi tahmini — Seçmeli kapsam

- Takım ve ralli bazlı alarm çalışması tamamlandıktan sonra, danışman bu ek soruyu uygun görürse tahmin anını tanımla. Örnek olarak ikinci set sonu seçilebilir. Model o ana kadar bilinen skor ve maç bağlamını kullanır.
- Sadece skor/set durumunu kullanan bir referans ile rotasyon ve side-out özelliklerini ekleyen modeli aynı ayrı maçlarda kıyasla. Maç sonu istatistikleri ve gelecekteki setler girdi olamaz.
- Tahmin başarısını alarm başarısından ayrı raporla. Yeterli bağımsız maç bulunmazsa bu çalışma gelecek kapsamına bırakılır.

**Kabul:** Ayrı bir araştırma sorusu, maç bazında test ve olasılık performansı karşılaştırması bulunur. Maç galibi tahmini KDS alarmının kanıtı olarak kullanılmaz.

## Önerilen çalışma sırası ve teslim ölçütleri

| Aşama | Çıktı | Karar |
|---|---|---|
| Veri denetimi | DVW alan kapsaması, maç ayrımı ve etiketleme yönergesi | Dört adaydan hangileri veriyle mümkün? |
| CUSUM karşılaştırması | Ortak olasılık ve bütçeyle fark ve olabilirlik oranı deneyleri | Alarm yükü ve gecikme nasıl değişiyor? |
| Bağlamsal tahmin | Rotasyon ile rotasyon + manşet karşılaştırması | Manşet bilgisi ölçülebilir katkı sağlıyor mu? |
| Uçtan uca final demosu | Gerçek DVW yeniden oynatma, model seçimi, açıklamalı alarm ve vaka incelemesi | Sonuç yeniden üretilebilir ve antrenörce yorumlanabilir mi? |
| İleri kapsam | İsteğe bağlı maç galibi pilotu | Veri, takvim ve danışman beklentisi elverişli mi? |

## Proje tavsiyeleri

1. **Gerçek maçla çalışan tek bir güçlü demo tamamla.** Dosya → model → alarm → antrenöre kanıt zinciri, birbirinden kopuk dört algoritmadan daha savunulabilir bir teslim oluşturur. Ekranda model, rotasyon, gözlenen ve beklenen performans, ralli aralığı ve alarm eşiği birlikte görünmeli.
2. **Olasılık tahmini ile alarm yararını ayrı ölç.** Brier skoru beklentinin kalitesini ölçer. Etiketli olay yakalama, gecikme ve gereksiz alarm antrenör için yararı ölçer. Alarmın nedeni kanıtlanmadıkça kullanıcıya ilgili rallileri inceleme önerisi göster.
3. **Olumsuz veya karışık sonuçları raporla.** Bir model daha çok alarm verirken olasılık tahmininde kötüleşebilir. Daha fazla alarmı daha iyi tespit olarak yorumlama. Ortak veri ve kalibrasyon bütçesiyle gerçekleşen farkı açıkla.
4. **Danışmanla final kapsamını kilitle.** Beklenen teslimler, makine öğrenimi derinliği, gerçek veri ve kullanıcı değerlendirmesi konusunda bölüm ölçütlerini netleştir. Bu plan teknik yeterlilik değerlendirmesidir.

İyi yürütülen bir CUSUM karşılaştırması, yeterli gerçek maç doğrulaması ve çalışan izleme demosu bitirme projesi için tutarlı bir teknik kapsam oluşturur. Manşet modeli bu katkıyı güçlendirir. Maç galibi tahmini seçmeli bir araştırma başlığıdır.
