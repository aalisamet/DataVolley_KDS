# OpenVolleyKDS çalışma rehberi

Önce [requirements.md](requirements.md) dosyasını oku. Değişiklikten sonra [progression.md](progression.md) durumunu doğrula. API örnekleri [README.md](README.md) dosyasında.

- Java 25, Spring Boot MVC ve Maven kullan.
- HTTP katmanı istek doğrulama ve yanıtla, uygulama katmanı kullanım senaryoları ve yayın zamanıyla, domain katmanı voleybol kuralları ve ralli üretimiyle, altyapı katmanı saklamayla ilgilenir. Domain Spring sınıflarına bağımlı olamaz.
- Simülatörün public API'si analiz servisinin sınırıdır. Analiz veya KDS mantığını simülatörün içine ekleme.
- Veri sentetik ve kaynak etiketi SIMULATOR. JSON alanlarını resmî DataVolley API'si veya fiziksel ölçüm olarak sunma.
- Şema veya oyun kuralı değişirse kodu, sözleşmeyi ve ilgili doğrulamayı birlikte güncelle. Belirsiz alanları açıkça belirt.
- Paralel çalışmada aynı sözleşme ve dosyaya tek yazar ata.

## Teknik görüş ve mimari onay

- Feo'nun açıkça kesinleştirdiği gereksinimlere uy. Mevcut tasarım tercihlerini görevin bağlamında değerlendir. Kesin bir kısıt sorun yaratıyorsa etkisini açıkla ve o kısıt içinde uygulanabilir seçenek sun.
- İlgili bir hata, önemli risk veya daha uygun bir yaklaşım görürsen kendiliğinden paylaş. Gözlemi ve varsayımı ayır. Dosya, test veya ölçüme dayanarak mevcut yaklaşımın etkisini, önerinin maliyetini ve kendi tavsiyeni açıkla.
- Servis ya da modül sınırı, API sözleşmesi, veri modeli, saklama, iletişim biçimi veya temel teknoloji değişecekse öneriyi sun ve uygulamadan önce Feo'nun açık onayını al. Karardan bağımsız işlere görev kapsamında devam et.
- Bekleyen mimari öneriyi [notes.md](notes.md) içine ekle. Onaylanan kararı gerekçesi ve uygulama durumuyla [changes.md](agents_logs/changes.md) içinde kaydet.

## İş devri ve doğrulama

- [notes.md](notes.md) kullanıcı notları, kısıtlar ve tartışma alanıdır. Ajan önerilerini açıkça etiketle. Proje belgelerini [docs/bitirme-projesi](docs/bitirme-projesi/) altında ihtiyaç oldukça aç.
- Yarım kalan veya bekletilen işi kimliği, son doğrulanan durum ve sonraki adımla [backlog.md](agents_logs/backlog.md) içine yaz. Tamamlanmayı doğrulayınca aynı kimlikle [backlog_history.md](agents_logs/backlog_history.md) içinde kaydet, ardından açık kaydı kaldır.
- Tekrar edilmesi zaman kaybettirecek başarısız yaklaşımları [errors.md](agents_logs/errors.md) içine kanıtla kaydet. Önemli ve onaylı kararları [changes.md](agents_logs/changes.md) içinde tut. İlgili kayıtlara bağlantı ver.
- Bağımsız araştırma gerekiyorsa ve araç izin veriyorsa alt ajana kapsam ve beklenen kanıtı ver. Kalıcı araştırma sonucunu [reports/](reports/) altına kaynaklarıyla yaz. Ana ajan bulguları doğrular ve ortak kayıtları günceller.
- Kaynak kod değişikliklerinde devirden önce proje kökünde Java 25 ile `mvn package` çalıştır. API veya simülasyon davranışını değiştirdiğinde [README.md](README.md) komutlarıyla ilgili HTTP davranışını ve [requirements.md](requirements.md) kabul ölçütünü doğrula. Yalnız çalışma notları veya ajan dosyaları değiştiğinde dosyaları ve bağlantıları kontrol et.
- Gizli değerleri yerel `.env` içinde tut. Paylaşılabilir yapılandırma adlarını ve örnekleri `.env.example` içinde göster.

## Final çalışma kökü

[Ortak rehber](../../AGENTS.md) ve [final iş planı](../../PROJECT_PLAN.md) bu kopyada geçerlidir. Gerçek maç girdisi yalnız DataVolley DVW. Pasör hareketi ile birinci tempo imkânı aktif kapsam dışındadır.

## v2.15 · Gerçek maç bağlamı

[İki demo ve kurallar](../../Reports/V2-Rapor.md) · [Kabul kanıtı](../../ProjectParts/OpenVolleyKDS/reports/v2-validation.md)

DataVolley modunda HOME 02 için 2019 maçının 66. rallisini açın. Yük, rotasyon, ortak ralliler ve koşullu temaslar Python izleyicisindeki `context.subjects` alanında bulunur. Pas için %80 eşleşme başlangıç varsayımıdır. Yük tek başına alarm üretmez. Java sözleşmesi korunur. Beş dosyalık pilot dışında yeni eğitim yapılmadı. Çok değişkenli model ve uzman değerlendirmesi açıktır.
