# Onaylanan değişiklikler

Önemli mimari veya çalışma biçimi değişikliklerini kullanıcı onayından sonra kaydet. Açık öneriler [notes.md](../notes.md) içinde tartışılır.

<!-- Kayıt alanları: Tarih, önceki karar, yeni karar, gerekçe, etki, onay kaynağı, uygulama durumu, doğrulama kanıtı. -->

## Tam maç anomali prototipi

İstek kapsamında Java senaryo seçenekleri genişletildi. Mevcut ralli şeması üzerinden ayrı Python analizi ve yerel OpenVolleyMonitor uygulaması eklendi. [Kabul sonuçları](../reports/anomali-kabul.md).

## Gerçek maçtan öğrenilen hücum referansı

Feo'nun onayıyla Python analizine gerçek maçtan eğitilen kategorik hücum modeli ve kalibrasyon maçıyla öğrenilen sapma eşiği eklendi. Model CLI'da isteğe bağlıdır. CUSUM ayrı kalibrasyon çalışmasına bırakıldı. [Deney raporu](../reports/ogrenilen-hucum-modeli.md)

## Gerçek maçtan öğrenilen rotasyon CUSUM

Feo'nun isteğiyle Python analizine rotasyon bazında öğrenilen olasılık ve ayrı maçtan kalibre edilen eşik eklendi. Analiz CLI'ı modeli isteğe bağlı kabul eder. [Deney ve literatür](../reports/ogrenilen-rotasyon-cusum.md)

## OV-03 · 2026-12-15

Feo mevcut Python sunucusunda beş izinli DVW dosyasını listelemeyi ve seçilen maçı mevcut akıştan oynatmayı onayladı. Java API değişmedi. [Sözleşme ve test](../../OpenVolleyMonitor/README.md). Beş maçın 828 rallisi HTTP üzerinden doğrulandı. Chrome ile 2012 maçı 118. rallide 25–14 bitti.

## 2026-12-15 · OV-07 / OV-11

Feo yalnız Python izleyicisinde isteğe bağlı model seçimi ve kanıt alanlarını onayladı. [Model seçimi](../../OpenVolleyMonitor/README.md) önceki istemciler için demo varsayılanını korur. Java API değişmedi.

## v2.01 · 2026-12-15

Feo DataVolley sınırıyla dört P0, dört koşullu P1 ve veri yeterliliğine bağlı P2 kapsamını onayladı. [Sürüm planı](../../../docs/V2-PLAN.md) İngilizce commitlerde v2.01, v2.02 biçimini kullanır. Yeni servis veya proje taşıma kararı alınmadı.

## v2.19 · 2026-12-20

Feo mevcut maçlarla ilerlemeyi ve SRE çalışmalarını teslim sonrasına ayırmayı seçti. Profesyonel uzman gerektirmeyen değerlendirme ve anlaşılır ekran tasarımı planlandı. [Kapsam](../../../docs/V2-FINAL-PLAN.md)

## v2.30–32 · 2026-12-20

Takımı önce seç, ardından maçları ve kadroyu o takım içinde göster. Tek maçta mevcut ölçümleri koru. Kimlik eşleşmesi, pilot ayrımı ve geriye uyum [planda](../../../docs/V2-PLAYER-PLAN.md). Java API ve model eşikleri değişmedi. Python izleyicisi mevcut simülasyon alanlarını isteğe bağlı iletir.
