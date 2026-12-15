# v2.14 · Çok değişkenli modeli erteleme kararı

**Karar** Mevcut alarm yöntemleri korunuyor. Beş izinli dosyada beş farklı organizasyon etiketi var. Aynı organizasyon içinde eğitim, eşik ayarı ve bağımsız test için üç ayrı maç grubu kurulamıyor. Ralli sayısını artırmak bu sorunu çözmüyor.

| Denetim | Bulgu | Sonuç |
|---|---|---|
| [Pilot](inventory.json) | En büyük organizasyon grubu tek dosya | Yalnız mevcut pilot karşılaştırmaları |
| [Yeni kaynaklar](v2-dvw-research.md) | 199 adayın 189'u yapısal kontrolden geçti | Eğitim ve yeniden kullanım izni doğrulanmadı |
| Rotasyon | 189 dosyanın 7'sinde geçiş uyarısı | 182 dosyada uyarı yok, izin durumu aynı |
| ABD | Geçerli 177 dosyada tarih 2019, sezon 2015/2016 | Organizasyon ve sezon dış kaynaktan teyit edilmeli |

Proje kökünde `python3 ProjectParts/OpenVolleyKDS/reports/model_readiness.py` sayıları yerel envanterden doğrular. Bu betik lisans ve aynı maçın farklı scout kayıtlarını doğrulamaz. Envanter değiştiğinde karar yeniden incelenir.

## Yeniden açma koşulları

1. Eğitim izni belgelenen tek organizasyon ve tutarlı değerlendirme profili seç. Dosya özeti, takım, tarih, set skorları ve ralli dizisiyle aynı maçı grupla. Sezon içi alan doluluğunu ve kod değişimlerini denetle.
2. Maç gruplarını tarihe göre eğitim, ayar ve kilitli test olarak ayır. Aynı maçın tüm pencerelerini bir arada tut. Her gözlemde yalnız o ana kadarki on ralliden hücum payı, verim, geçerli manşet ve doğrulanmış blok oranlarını çıkar. Eksik paydaları kaydet.
3. Aynı tam gözlemlerde eğitim medyanı ve medyan mutlak sapmasıyla standartlaştırılan en büyük mutlak sapmayı Isolation Forest skoru ile karşılaştır. Sabit sütunu dışla. Ölçekleme veya eksik değer tamamlama yalnız eğitimde öğrenilsin. Alarm bütçesini ayar maçlarında eşitle.
4. Eğitim maçları arttıkça 100 ralli başına alarm sayısının değişimini çiz. Maçları yeniden örnekleyerek belirsizliği ölç. Gecikmeyi yalnız başlangıcı bilinen olaylarda, yararı kör uzman puanlarıyla değerlendir. Sonuçlar maç seçimine duyarlıysa modeli yayımlama.

Bu aşamada eğitim, öğrenme eğrisi ve yeni paket kurulumu yapılmadı. [Mevcut pilotun sınırları](v2-validation.md) geçerli.
