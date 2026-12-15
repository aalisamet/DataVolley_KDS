# Onaylanan değişiklikler

Önemli mimari veya çalışma biçimi değişikliklerini kullanıcı onayından sonra kaydet. Açık öneriler [notes.md](../notes.md) içinde tartışılır.

<!-- Kayıt alanları: Tarih, önceki karar, yeni karar, gerekçe, etki, onay kaynağı, uygulama durumu, doğrulama kanıtı. -->

## Tam maç anomali prototipi

İstek kapsamında Java senaryo seçenekleri genişletildi. Mevcut ralli şeması üzerinden ayrı Python analizi ve yerel OpenVolleyMonitor uygulaması eklendi. [Kabul sonuçları](../reports/anomali-kabul.md).

## Gerçek maçtan öğrenilen hücum referansı

Feo'nun onayıyla Python analizine gerçek maçtan eğitilen kategorik hücum modeli ve kalibrasyon maçıyla öğrenilen sapma eşiği eklendi. Model CLI'da isteğe bağlıdır. CUSUM ayrı kalibrasyon çalışmasına bırakıldı. [Deney raporu](../reports/ogrenilen-hucum-modeli.md)

## Gerçek maçtan öğrenilen rotasyon CUSUM

Feo'nun isteğiyle Python analizine rotasyon bazında öğrenilen olasılık ve ayrı maçtan kalibre edilen eşik eklendi. Analiz CLI'ı modeli isteğe bağlı kabul eder. [Deney ve literatür](../reports/ogrenilen-rotasyon-cusum.md)
