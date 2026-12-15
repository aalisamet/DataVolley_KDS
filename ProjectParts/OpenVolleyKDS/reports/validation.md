# OV-08 · Kör değerlendirme ve kontrollü kabul hazırlığı

## 15 Aralık 2026 tarihli sentetik kontrol

Java 25 ile KDS kökünde `mvn -o package` sonrası `java -jar target/openvolley-kds-0.1.0.jar --server.address=127.0.0.1 --server.port=18763` başlatıldı. İkinci terminalde `python3 analysis/test_matches.py --simulator http://127.0.0.1:18763` çalıştırıldı. Seed 42 ve demo dedektörleri kullanıldı.

| Senaryo | Ralli | Rotasyon / hücum alarmı | Doğrulanan davranış |
|---|---:|---:|---|
| ROTATION_SIDEOUT_SLUMP | 181 | 2 / 3 | HOME P4 altıncı rallide 3,0 |
| P2_SIDEOUT_SLUMP | 176 | 1 / 1 | HOME P2 altıncı rallide 3,0 |
| P4_RECOVERY | 188 | 0 / 1 | İlk altıda 2,5’ten 2’ye dönüş, rotasyon alarmı yok |
| ATTACK_EFFICIENCY_SLUMP | 181 | 3 / 4 | MAVI-2 beşinci rallide beş blok ve −1 verim |
| NORMAL | 177 | 2 / 2 | Akış tamamlandı, tekrar okuma çift sayılmadı |

Sayılar tüm maçın alarmlarıdır. Kontrollü başlangıçtan sonra oyun rastgele sürer. NORMAL kasıtlı düşüş içermez, doğal kötü seriler mümkündür. Dört alarmı yanlış pozitif diye etiketlemeyin. Bu testler yeni olabilirlik yönteminin gerçek maç doğruluğunu ölçmez.

## Uzman turundan önce sabitlenecek kayıt

1. Uzman yalnız DVW puan ve temas dizisini görür. Model sonucu, alarm zamanı ve eşik gizlenir. Maç özeti, set, takım, tür, rotasyon veya forma, ilk ve son global ralli, gerekçe ve belirsizlik kaydedilir. İncelenen ama olaysız setler de işaretlenir.
2. Bir olay tek özneye ve tek sete aittir. Aralıklar uçlar dahil kaydedilir. Aynı özne ve türde örtüşen aralıklar inceleme sırasında birleştirilir. Etiket dosyası sürümü değerlendirme öncesi sabitlenir. Kalibrasyona eklenmez.
3. Önerilen birincil kural, aynı maç/set/takım/tür/özne için aralıktaki ilk alarm girişini bire bir eşleştirir. Aralık sonrasına ek tolerans sıfırdır. Tekrarlanan giriş ayrı eşleşmeyen alarmdır. Etiket öncesi başlamış ve süren ihlal yeni alarm sayılmaz.
4. Yakalama = eşleşen aralık / tüm kesin aralıklar. Gecikme = giriş sırası − başlangıç sırası, eşleşenlerde medyan ve örnek sayısı verilir. Eşleşmeyen girişler yalnız tam incelenmiş maçlarda maç başına raporlanır. Belirsiz bölümler ve eksik incelemeler ayrıca sayılır. Payda sıfırsa ölçüm yoktur.

Uzman etiketleri henüz yok. OV-07 sonrasında gerçek oynatma ve öğrenilmiş yöntemlerin kontrollü doğrulaması açık kalır.

## OV-08 · Öğrenilmiş modelin kontrollü sınaması

`python3 -m unittest discover -s analysis -p test_controlled.py` son pilotun 2020 öncesi eğitim ve kalibrasyonunu kullanır. Bunlar dedektör girdisi düzeyinde bağımsız stres testleridir. Servis sırasını izleyen tam maç kontrolü yukarıdaki Java senaryolarıdır.

| Altı ardışık kayıp | İlk fark alarmı | İlk olabilirlik alarmı | Başlangıca göre gecikme |
|---|---:|---:|---|
| P2 | 3 | 4 | 2 ve 3 gözlem |
| P4 | 2 | 2 | 1 ve 1 gözlem |

Her seri ilk gözlemde başlar. Aynı rotasyonda 12 kazanım sonrasında iki yöntemde de skor sıfıra indi. Seri başına yalnız bir alarm açıldı. Aynı ralli yeniden gönderildiğinde durum değişmedi. Tek kayıp ardından kazanımda ihlal yoktu.

Hücumda ilk beş rallide birer blok ve sonraki beş rallide deneme yokken ilk alarm 10. rallide geldi. Başlangıçtan gecikme 9 ralli, ilk uygun pencereden gecikme 0. Dört denemede değerlendirme oluşmadı. Set değişiminde pencere ve rotasyon skoru temizlendi.

[Gerçek maç alarm yükü](comparison.md) ve [hücum sonuçları](protocol.md) ayrıdır. Uzman anotasyonu alınmadı. Bu yüzden gerçek maç yakalama oranı, gereksiz alarm ve gecikme hesaplanmadı.
