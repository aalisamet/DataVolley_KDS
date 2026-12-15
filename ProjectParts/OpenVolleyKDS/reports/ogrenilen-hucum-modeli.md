# Gerçek DVW verisinden öğrenilen hücum alarmı

## Veri, model ve deney

Kaynak [OpenVolley ovdata](https://ovdata.openvolley.org/reference/ovdata_example.html). Beş tam salon maçı kullanıldı. Kısaltılmış klip ve temsili Click & Scout kaydı dışarıda tutuldu. 2012, 2015, 2018, 2019 ve 2020 maçları toplam 828 ralli ve 1.141 kodlanmış hücum içerir. Kaynak URL'leri ve SHA-256 değerleri [deney çıktısında](attack_model_results.json). Açık araştırma tablosundaki KOVO kayıtları seçilmiş pas–hücum zincirleri olduğu için bu tam ralli deneyiyle birleştirilmedi.

Model, eğitim maçlarından sayı, hata, bloklanma ve oyunda kalma olasılıklarını öğrenen kategorik bir modeldir. Oyuncu için mevcut pencere başlamadan önceki maç içi gözlemler bu dağılıma eklenir. Bilinmeyen oyuncu, ligler arası birleşik eğitim dağılımıyla başlar. Eğitim dağılımı 20 ağırlıklı sanal gözlem olarak kullanılır. Bu ağırlık ve alarm bütçesi deney ayarıdır.

Beklenen verim = P(sayı) − P(hata) − P(bloklanma). Sapma = pencerenin gözlenen verimi − beklenen verim. Eğitimden ayrı bir maçta dipteki pencerelerden, uygun pencerelerin en çok yüzde 10'unu işaretleyen kesim öğrenilir. Eşit sapmalar bir bütün olarak alınır. İki sabit parametreye göre sıralı test yapıldı: 10 tamamlanmış ralli ve en az 5 hücum. Beş rallilik mevcut ayarla ilk kalibrasyon maçında yalnız 5 uygun pencere vardı. Bu nedenle yöntemleri 10 ralli ve aynı uygun pencerelerde karşılaştırdık. Üretimde varsayılan 5 rallilik demo kuralı korunur.

## Sonuçlar

| Bağımsız test maçı | Uygun pencere | Öğrenilen sapma eşiği | Sabit −0,40 işaretli pencere / yeni alarm | Öğrenilen işaretli pencere / yeni alarm |
|---|---:|---:|---:|---:|
| Katowice–Będzin, 2019 | 64 | −0,374 | 11 / 4 | 21 / 5 |
| Hartberg–UVC Graz, 2020 | 31 | −0,921 | 0 / 0 | 0 / 0 |

2019 testinin eğitim maçları 2012/2015, kalibrasyon maçı 2018. 2020 testinin eğitim maçları 2012/2015/2018, kalibrasyon maçı 2019. 2019 testi sırasında 2019 eşiğin belirlenmesinde kullanılmadı. 2019 daha sonraki 2020 turunda kalibrasyon verisi oldu. Her iki testte de mevcut 5 rallilik ayar sırasıyla 7 ve 2 uygun pencere, sıfır alarm verdi.

2019'da sabit kuralın işaretlediği 11 pencere öğrenilen yöntemle de işaretlendi. Yeni alarm olaylarının 2'si iki yöntemde aynı anda başladı. 2020'de her iki yöntem de sessiz kaldı. Alarm sonrası aynı sette beş hücum daha bulunabilen olay sayısı 2019'da her yöntem için ikiydi ve ortalama sonraki verim her iki grupta da +0,50 idi. Bu küçük, örtüşebilen örnek sportif doğrulama sağlamaz. Etiket bulunmadığından doğru/yanlış alarm oranı ya da üstünlük çıkarılamaz. Sabit yüzde 10 kalibrasyon bütçesi test maçında yüzde 10 garantisi vermez. Kalibrasyon eşiğinin oynaklığı, daha fazla ve benzer düzeyde maç gerektiğini gösterir.

## Kayan pencere ve CUSUM

Hücum alarmı kayan penceredir. İlk aşamada yalnız hücum modeli öğrenir ve eşiğini kalibre eder. Her yeni rallide gözlenen verim yeniden hesaplanır. Referans oyuncu geçmişi, aktif pencereyi içermez.

Rotasyon CUSUM parametreleri demoda hâlâ sabittir. Gerçek veriyle ikinci aşamada aynı eğitim/kalibrasyon düzeni uygulanabilir. Ayrı bir ikili model her servis karşılama rallisi için beklenen kazanma olasılığı p tahmin eder. CUSUM takım ve rotasyon bazında max(0, önceki + p − gözlenen sonuç − tolerans) ile güncellenir. Ayrı kalibrasyon maçlarından alarm sınırı öğrenilir. Burada hesaplanan hücum modeli bir side-out olasılık modeli olarak kullanılmaz.
