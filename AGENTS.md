# OpenVolleyFinal ekip çalışma rehberi

Bu dizin bitirme projesinin final geliştirme kopyasıdır. Uygulamaya başlamadan önce [iş planını](PROJECT_PLAN.md), [gereksinimleri](ProjectParts/OpenVolleyKDS/requirements.md) ve ilgili işin [durumunu](agents_logs/backlog.md) oku.

## Klasörler

- [ProjectParts/OpenVolleyKDS](ProjectParts/OpenVolleyKDS/) Java 25 ve Spring Boot simülatörü, Python analizi, deney modelleri ve asıl teknik kayıtlar.
- [ProjectParts/OpenVolleyMonitor](ProjectParts/OpenVolleyMonitor/) yerel izleme uygulaması. Komşu OpenVolleyKDS içindeki Python analizini kullanır.
- [docs](docs/README.md) teknik belgelerin dizini. [Reports](Reports/README.md) teslim edilen ara raporlar ve deney raporlarına bağlantılar.
- [agents_logs](agents_logs/README.md) ortak devir ve iş kayıtlarının dizini. Asıl kayıtlar OpenVolleyKDS altındadır.

## Kesin kapsam

- Gerçek maç olayları ve model girdileri yalnız DataVolley (.dvw). Sentetik akış kontrollü yazılım kabulü içindir ve kaynak etiketi ayrıdır. Uzman etiketleri değerlendirme için kullanılabilir.
- Pasör hareketi ve birinci tempo imkânı aktif kapsam dışında. Manşet ve gerçek bölge özellikleri DVW alan doluluğuna bağlı. Maç galibi tahmini çekirdek teslimin parçası değildir.
- Java simülatörü N katmanlıdır. Analiz ve KDS mantığı simülatörün dışındadır. Gerçek DVW oynatma beş pilot ve SHA-256 doğrulamalı 189 yerel araştırma dosyasıyla sınırlıdır. Arşiv eğitim dışında kalır. İzleyici varsayılan demo ve iki kronolojik test maçında öğrenilmiş modeller sunar.
- Servis/modül sınırı, API sözleşmesi, veri modeli, saklama, iletişim veya temel teknoloji değişmeden önce Feo'nun açık onayını al. Öneriyi notes.md dosyasına, onaylanan kararı changes.md kaydına yaz. Bağımsız kapsam içi işlere devam et.

## İş ve kabul

OV-01–OV-14 kimliklerini ve kabul koşullarını iş planından kullan. OV-01–13 tamamlandı. OV-14 ayrı kapsam kararı gerektirir. İş kimliğini devir ve test kanıtlarına ekle. Aynı kayda tek yazar ata. Açık işi backlog, doğrulanmış tamamlanmayı backlog_history, önemli kararı changes, tekrarlanmaması gereken denemeyi errors içinde tut. Çalıştırma ve test komutları [README](README.md) dosyasında.

Gerçek ortam değerlerini kopyalama veya paylaşma. Depoda yalnız güvenli .env.example örneğini kullan.

## Feo’nun aşamalı teslim kuralı

Her bağımsız işte neyin neden değiştiğini, nasıl uygulandığını, test sonucunu ve sınırını Türkçe açıkla. İlgili testleri çalıştır. Kök dizinde git status ile kapsamı kontrol et, ilgisiz veya gizli dosya varsa ayır. Temiz kapsamda sırasıyla `git add .`, `git diff --cached --check`, `git commit -m "English description"` ve `git push -u origin main` çalıştır. Başarılı gönderimi doğrula ve commit kimliğini paylaş. Ham maçları sürüm kontrolüne ekleme.

[Deney protokolü](ProjectParts/OpenVolleyKDS/reports/protocol.md) ve [kabul yönergesi](ProjectParts/OpenVolleyKDS/reports/validation.md) geçerlidir. NORMAL rastgele maçtır. Alarm adedini tek başına yanlış pozitif veya başarı oranı diye sunma.

## V2 çalışma düzeni

v2.19 sonrası [final planını](docs/V2-FINAL-PLAN.md) ve asıl açık iş listesini kullan. Commit mesajları İngilizce ve küçük v ile iki basamaklı sürüm önekli olmalı. Örnek `v2.03 Verify rally contact coverage`. Planlanan özelliği çalışıyor gibi anlatma. Her yeni ölçüm için payda, eksik kayıt, zaman aralığı, kaynak ralliler ve test kanıtını yaz. Kişisel bilgileri ve ham DVW dosyalarını commit etme.

## v2.15 · Gerçek maç bağlamı

[İki demo ve kurallar](Reports/V2-Rapor.md) · [Kabul kanıtı](ProjectParts/OpenVolleyKDS/reports/v2-validation.md)

DataVolley modunda HOME 02 için 2019 maçının 66. rallisini açın. Yük, rotasyon, ortak ralliler ve koşullu temaslar Python izleyicisindeki `context.subjects` alanında bulunur. Pas için %80 eşleşme başlangıç varsayımıdır. Yük tek başına alarm üretmez. Java sözleşmesi korunur. Beş dosyalık pilot dışında yeni eğitim yapılmadı. Çok değişkenli model ve uzman değerlendirmesi açıktır.

Teslim mevcut DVW kayıtlarıyla yapılır. Uzman etiketi, ek veri ve SRE teslim koşulu değildir. Uzman etiketi olmadan saha doğruluğu iddiası üretme. Arşivi model eğitiminden ayrı tut. Yeni arayüz yaklaşımı prototip sonrasında değerlendirilecek.
