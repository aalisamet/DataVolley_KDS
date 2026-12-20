# İlerleme

- [x] Gereksinim ve ajan çalışma sınırları
- [x] Maç domain modeli ve REST akışı
- [x] Java 25 Maven paketleme ve yerel HTTP kabulü

HTTP istemcisi küçük sayfalarla iki senaryoyu sonuna kadar tüketti. P4 senaryosu 181, normal maç ve aynı seed ile tekrarı 177'şer ralli üretti. Sıra, skor, servis, diziliş, pas–hücum bağı, tekrar okuma ve 400/404/422 yanıtları doğrulandı.

Bu bölüm ilk simülatör kabulünü kaydeder. Analiz ve gerçek DVW pilotlarının güncel durumu aşağıdadır.

## Tam maç anomali prototipi

- [x] P2 düşüşü, P4 toparlanması ve kontrollü hücum düşüşü senaryoları
- [x] Python CUSUM ve hücum verimliliği dedektörleri
- [x] Ayrı yerel izleme uygulaması ve HTTP kabulü
- [x] Python CLI’da gerçek DVW okuma ve öğrenilmiş eşik pilotları
- [ ] Gerçek DVW’nin izleme ekranına bağlanması ve geniş veri üzerinde alarm doğrulaması

[Test bulguları](reports/anomali-kabul.md)

## Gerçek maçtan öğrenilen oyuncu referansı

- [x] Beş tam DVW dosyasıyla kronolojik eğitim, kalibrasyon ve bağımsız test
- [x] Öğrenilen hücum eşiğini sabit −0,40 kuralıyla karşılaştırma
- [ ] Aynı ligden daha geniş maç verisi ile eşik kararlılığı ve antrenör etiketli doğrulama
- [x] Ayrı side-out olasılık modeli ve CUSUM kalibrasyon pilotu

[Model deney raporu](reports/ogrenilen-hucum-modeli.md)

## Gerçek maçtan öğrenilen rotasyon CUSUM

- [x] Rotasyon bazlı side-out olasılığı ve ayrı maçta alarm eşiği kalibrasyonu
- [x] Sabit CUSUM ile aynı iki test maçında karşılaştırma ve literatür incelemesi
- [ ] Aynı ligde daha geniş ve uzman etiketli kayıtlarla alarm doğrulaması

[Deney ve literatür](reports/ogrenilen-rotasyon-cusum.md)

## Final uygulama sırası

[Final ekip isterleri](docs/bitirme-projesi/final-ekip-isterleri.md) ve [açık iş listesi](agents_logs/backlog.md).

1. OV-01, OV-02, OV-04 ile veri kapsaması, eşleme ve deney ayrımını sabitle.
2. OV-03, OV-05 ve OV-07 ile gerçek maç akışını ve dedektörleri hazırla.
3. OV-06, OV-08, OV-10 ile yöntem kıyası, doğrulama ve gerekçeli alarm ekranını bağla.
4. OV-12, OV-13 ile gerçek/sentetik demo kabulünü ve final teslimini tamamla.
5. OV-09 ve OV-11 veri kapsamasına bağlı. OV-14 seçmeli.

- [x] OV-01 · Beş dosya, 20 set, 828 puan ve 826 uygun rotasyon doğrulandı. [Kanıt](reports/quality.md)

- [x] OV-02 · 828 puan ve 4088 temas eşlendi. Hücum modeli ve sonuçları birebir korundu. [Kanıt](reports/mapping.md)

- [x] OV-04 · İki kronolojik tur sabitlendi. Her iki deney ikişer çalıştırmada referanslarla aynı sonucu verdi. [Kanıt](reports/protocol.md)

- [x] OV-05 · Bernoulli CUSUM ayrı kalibrasyonla sınandı. Önceki pilot değişmedi. [Kanıt](reports/likelihood.md)

- [x] OV-06 · Beş ayar aynı 370 test rallisinde karşılaştırıldı. Beş sentetik HTTP senaryosu geçti. [Kanıt](reports/comparison.md)

- [x] OV-03 · Beş izinli maç ve 828 ralli HTTP ile doğrulandı. Chrome gerçek maçı, izleyici P4 toparlanma senaryosunu tamamladı. [Kanıt](../OpenVolleyMonitor/README.md)

- [x] OV-09 · 287 ortak rallide manşet bağlamı iki maçta da Brier değerini artırdı. Çevrimdışı pilot olarak kaldı. [Kanıt](reports/reception.md)

- [x] OV-08 · Kontrollü gecikme, tekrar, toparlanma ve set geçişi sınandı. Uzman etiketi yok. [Kanıt](reports/validation.md)

- [x] OV-07 · Aynı on rallilik pencerede sabit ve öğrenilmiş seçenekler, kronolojik iki turla eşleşti. [Kanıt](../OpenVolleyMonitor/README.md)

- [x] OV-10 · 2019 maçının 193 rallisi Chrome ile tamamlandı. 12 alarm, kanıt, kalibrasyon ve yetersiz veri kontrol edildi. [Kanıt](../OpenVolleyMonitor/README.md)

- [x] OV-11 · Beş dosya sınandı. 191 hücum bölgesi, 242 koni ve 320 servis bölgesi ayrı sayıldı. [Kanıt](../OpenVolleyMonitor/README.md)

- [x] OV-12 · Java paketleme, Python testleri, deney tekrarları ve Chrome içinde iki kaynak doğrulandı. [Kanıt](../../README.md)

- [x] OV-13 · Dört sayfalık teknik rapor, dokuz bölümlü sunum ve iki demo teslim edildi. 66. ralli iki yöntemle doğrulandı. [Kanıt](../../Reports/README.md)

## V2

- [x] v2.01 · [Geliştirme ve kabul planı](../../docs/V2-PLAN.md) hazırlandı.

- [x] v2.02 · [Aday arşivleri ve kapsama ölçümü](reports/v2-dvw-research.md). V1 verileri değişmedi.

- [x] v2.03 · Beş dosyada 828 ralli, 826 rotasyon, 1.141 hücum ve doğrudan pas bağları doğrulandı.

- [x] v2.04 · HOME 02 için 1/5, 5/7 ve 9/34 payları doğrulandı. Eksik pencerede değişim hesaplanmıyor.

- [x] v2.05 · Oyuncunun P1–P6 verimi ve ilk hücumları ayrıldı. P6 içinde iki hata ve eksik konum sınandı.

- [x] v2.06 · Aynı takım, set ve ortak rallideki alarmlar bağlandı. 193 rallide 12 benzersiz alarm, sıra ve gelecek bilgisi sınandı.

- [x] v2.07 · Alarm varsa yük, doğrudan blok kaybı ve rotasyon hataları açıklanır. Sabit kural sessizken öneri üretilmez.

- [x] v2.08 · Alarm çizelgesi, filtreler, kaynak ralliler ve P1–P6 karşılaştırması eklendi. Chrome 66. ralli ve kaynak değişimini sınadı.

- [x] v2.09 · Eşleşen pas payı 1/3 ve 4/6 olarak doğrulandı. 2020 yetersiz kapsamda kapalı kaldı.

- [x] v2.10 · İlk hücum zincirleri 58, 63, 65 ve 66. rallilere bağlandı. Ace, kesinti ve eksik pas durumları sınandı.

- [x] v2.11 · Servisçi, karşılayan ve bölge dağılımları ayrı sayıldı. 2019 maçında 193 servis bölgesi doğrulandı.

- [x] v2.12 · 61. rallideki devam eden blok ve beş hücumda sıfır doğrudan blok kaybı ayrıldı. Çelişkili eşleşmeler sınandı.

- [x] v2.13 · Dokuz oynatmada 47 alarmın kaynak ve önerileri denetlendi. Kural dışı bağ, tekrar ve eksik açıklama yok. Uzman değerlendirmesi açık.

- [x] v2.14 · Beş pilotta organizasyon başına tek dosya var. Yeni kaynaklarda izin ve sezon teyidi eksik. Çok değişkenli model ertelendi.

- [x] v2.15 · Alarm kaynakları tetikleme aralığıyla sınırlandı. 41 Python testi, dokuz karşılaştırma, beş simülasyon ve Chrome geçti. İki oturum, klavye, 390 piksel ekran ve 13 slayt ayrıca denetlendi.

- [x] v2.16 · Açılışa doğrudan 2019 maçını oynatıp 66. ralliyi seçen düğme ve seçili ralli özeti eklendi. Simülasyona geçişte eski kanıtın temizlenmesi doğrulandı.

- [x] v2.17 · Antrenör paneli, takım perspektifi, KDS kartları, set ve eşik grafikleri, ısı haritası, oyuncu ve rotasyon karşılaştırmaları eklendi. Chrome ile taraf renkleri, 193 bölge, ralli seçimi ve simülasyon geçişi sınandı.

- [x] v2.18 · 189 doğrulanmış arşiv maçı yerelde açıldı. Sabit modelle 29.790 ralli işlendi. Nebraska’nın 22 maçı, manşet hataları, P5 ve geçmişten hata rallisine dönüş doğrulandı.

- [x] v2.19 · [Mevcut verilerle final yol haritası](../../docs/V2-FINAL-PLAN.md) ve v2.20–29 kabul ölçütleri hazır. Uygulama değişmedi.

- [x] v2.20 · Aynı gün ve gelecek kayıtlarını dışlayan kesit ile olay eşleştirme, gecikme ve toparlanma kuralları sabitlendi.

- [x] v2.21 · Ortak tohumlarla 2.500 kontrollü çalıştırma yapıldı. %25 düşüşte fark yöntemi 83/100 olayı yakaladı, kontrolde 100 fırsatta 4,12 alarm üretti.

- [x] v2.22 · Arşivde servis hacmi, karşılanan servis ve hata oranı haritaları ayrıldı. B5 için 17/179 ve 17 kaynak bağlantısı, B3 için az veri durumu sınandı.

- [x] v2.23 · Seçili ralliye kadarki dört oran, son beş ve önceki tüm maçlarla karşılaştırılıyor. Nebraska için 21, 11 ve 3 maçlık tarih kesitleri sınandı.

- [x] v2.24 · KDS seçili ralliye kadar alarmın durumunu, hücum payı farkını ve kaynakları gösteriyor.

- [x] v2.25 · Üç inceleme görevini içeren taslakta beş düğme 390 ve 1366 px genişlikte Enter ile sınandı.

- [x] v2.26 · Seçili skor ile maç geneli ayrıldı. Mobil menü ve 390/1366 px klavye geçişleri canlı pilot ve arşivde doğrulandı.

- [x] v2.27 · P1–P6 için servis ve karşılama kazanımları 12 hücrede ayrıldı. Eksikler dışlandı ve hücrelerden kaynaklara geçiş sınandı.

- [x] v2.28 · Aynı sette iki 10 rallilik pencerede HHI, oyuncular ve deneme sayıları gösteriliyor. Eksik kayıt ve set sınırı sınandı.

- [x] v2.29 · Beş pilotla arşivsiz kabul ve tam arşiv kabulü, 2.500 kontrollü çalıştırmanın tekrarı, 16 sayfalık sunum ve canlı panelin iki genişlikte denetimi tamamlandı.

- [x] v2.30 · 189 maçta kadro kimlikleri tarandı. Nebraska 16 profil, 352 kadro kaydı ve 2.598 hücum ile doğrulandı.

- [x] v2.31 · Gerçek maçlar seçili takıma süzüldü. Pilot ve tüm maçlar korundu. Simülatörde üç hayali takım arasından iki farklı takım seçilebiliyor.

- [x] v2.32 · Takıma özel kadro, geçmiş maç verimi, pay, servis ve manşet oranları ile hata rallileri eklendi. Tek maç, tarih sınırı ve iki ekran boyutu kontrol edildi.
