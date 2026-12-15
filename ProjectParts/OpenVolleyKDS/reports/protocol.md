# OV-04 · Sabit deney protokolü v1

KDS kökünde [indirilen beş maçla](../analysis/README.md) tek komut çalıştırılır.

```sh
python3 analysis/repeat_pilot.py /tmp/openvolley-dvw
```

Her yöntem iki kez geçici klasörde çalışır. İki model ve iki sonuç dosyası depodaki v1 referanslarıyla bayt düzeyinde karşılaştırılır. [Envanter](inventory.json) tarih, kaynak, ralli sayısı ve SHA-256 sabitlemesidir. Farklı maçla deney için yeni sürüm gerekir.

| Tur | Eğitim | Kalibrasyon | Test |
|---|---|---|---|
| 1 | 2012, 2015 | 2018 | 2019 |
| 2 | 2012, 2015, 2018 | 2019 | 2020 |

Her satırda maçlar ayrıdır. Geçmiş test maçı bir sonraki turda artık geçmiş olduğu için kalibrasyona girebilir. Bu iki tur bağımsız örneklem sayılmaz. Model dosyaları son turundur. 2019 testi için son model kullanılamaz.

Rotasyonun p değeri servis anındaki alıcı rotasyonundan gelir. Sonuç CUSUM güncellemesinde kullanılır. Fark yöntemi max(0, önceki + p − sonuç − 0,15), alarm koşulu kesin > h. Demo p=0,65 ve h=2,50. Öğrenilen p genel orana 20 gözlem ağırlığıyla yaklaşır. Hücumda iki yöntem de set içinde son 10 ralli ve en az 5 hücumu kullanır. Sabit verim ≤ −0,40, öğrenilen sapma ≤ kalibrasyon eşiği. Referans oyuncu geçmişi pencereden önce biter. Kalibrasyonda uygun gözlemlerin en fazla %10’u işaretlenir. Bu bütçe test garantisi vermez.

| Test | Rotasyon uygun | Brier sabit / öğrenilen | İşaretli ralli → alarm, sabit / öğrenilen | Hücum penceresi | İşaretli pencere → alarm, sabit / öğrenilen |
|---|---:|---|---|---:|---|
| 2019 | 193 | 0,2360 / 0,2504 | 0→0 / 12→7 | 64 | 11→4 / 21→5 |
| 2020 | 177 | 0,2479 / 0,2466 | 0→0 / 16→10 | 31 | 0→0 / 0→0 |

Brier, (p − sonuç)² ortalamasıdır. Düşük değer daha iyi olasılık tahminidir. Alarm aynı özne için koşula ilk girişte sayılır. Devam eden ihlal ayrıca işaretli gözlem sayısına girer. Hücum birimi oyuncu-penceredir. Gecikme, aynı özne ve sette etiketli başlangıçtan ilk eşleşen alarma kadar geçen ralli sayısıdır. Aynı ralli sıfır, kaçırılan olay ayrı sayılır. Bu maçlarda başlangıç etiketi bulunmadığından gecikme ve doğruluk ölçülemedi. OV-08 kontrollü testlere ayrıldı.

[Rotasyon sonuçları](rotation_model_results.json) ve [hücum sonuçları](attack_model_results.json) pilot referanslarıdır. Rotasyonda p ve h beraber değiştiği için tek tek etkileri OV-06’da ayrıştırılacak.
