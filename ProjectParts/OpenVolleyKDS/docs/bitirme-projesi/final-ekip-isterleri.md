# OpenVolleyKDS final kapsamı ve ekip isterleri

Bu belge geliştirme işlerinin ana kaynağıdır. İş kimlikleri ilerleme, kabul ve devir kayıtlarında aynı kalır. Kritik yol **DVW veri sözleşmesi → gerçek maçın ekrana bağlanması → öğrenilen ve sabit modellerin adil karşılaştırması → KDS kanıtı → final kabulü**. Sorumluluklar ekip çalışma alanını gösterir, kişilere görev ataması yapılmamıştır.

## Kesin kapsam ve mevcut durum

- Gerçek maç olaylarının ve model girdilerinin tek kaynağı **DataVolley .dvw** kayıtları. Video, sensör veya oyuncu izleme verisi model girdisi olarak eklenmeyecek. Uzman, istenirse mevcut DVW olay dizisini etiketleyebilir. Bu etiketler alarmın değerlendirilmesi için kullanılacak.
- Java 25/Spring Boot simülatörü kontrollü, tekrar üretilebilir demo ve regresyon verisi sağlar. Sentetik ve gerçek kayıtların kaynağı görünür olacak. Python analiz kodu Java oyun kurallarının dışında kalır.
- Mevcut tam maç simülatörü, beş senaryo, sabit Python dedektörleri, CLI üzerinden gerçek DVW okuma, öğrenilen hücum ve rotasyon modelleri, yerel canlı izleme ekranı çalışıyor. Öğrenilen modeller CLI ile seçilebiliyor. İzleme ekranı simülatörü ve demo dedektörlerini kullanıyor.
- Pasör hareketi, birinci tempo imkânı, top iniş konumunu tahmin etme, canlı ticari DataVolley bağlantısı ve otomatik oyuncu değişikliği aktif kapsam dışında. Kod profili ve kapsama desteklerse gözlenen birinci tempo kullanımı veya bölge istatistikleri genişletme olarak değerlendirilebilir.
- Maç galibi tahmini seçmeli ve çekirdek çalışmanın teslim ölçütü değildir. Mimari onay gerektiren değişiklikler başlamadan önce tasarım ve etki notu paylaşılır. Üçüncü uzun ömürlü süreç veya yeni saklama zorunluluğu bu planla önceden seçilmiş sayılmaz.

## Öncelikler ve ekip çalışma alanları

| Öncelik | Anlamı | İşler |
|---|---|---|
| P0 | Final demosu ve araştırma iddiası için gerekli | OV-01–OV-08, OV-10, OV-12, OV-13 |
| P1 | Veri kapısı geçilirse çekirdeği geliştirir | OV-09, OV-11 |
| P2 | Çekirdek kabulünden sonra, açık kapsam kararıyla | OV-14 |

| Ekip çalışma alanı | Sorumluluk |
|---|---|
| Veri ve entegrasyon | DVW envanteri, ayrıştırma, olay eşlemesi, sıralı yeniden oynatma |
| Analiz ve deney | CUSUM, hücum modeli, deney protokolü, kalibrasyon ve değerlendirme |
| İzleme ve karar desteği | Kaynak/model seçimi, ralli akışı, alarm kanıtı ve açıklama |
| Doğrulama ve teslim | Regresyon, uçtan uca kabul, rapor, komutlar ve sunum |

## Veri ve entegrasyon

### OV-01 · DVW envanteri ve veri kalite raporu · P0

- **İş:** Mevcut beş maçın sabit kaynaklarını koru. Daha büyük veri için mümkünse aynı ligden erişilebilir tam DVW dosyaları topla. Maç tarihi, lig, ham dosya özeti, tekrar kayıt, scout profili ve erişim koşulunu kaydet. Maç/set/puan tutarlılığı, servis atan takım, galip, rotasyon, oyuncu, hücum, manşet ve bölge alanlarının kapsamasını dosya bazında ölç.
- **Teslim:** Tekrar üretilebilir veri envanteri ve kapsama raporu. Teknik iş alanı `analysis/`, çıktı `reports/`.
- **Kabul:** Beş mevcut maç doğrulanabilir. İçe alınan, eksik ve dışlanan olayların adedi ve gerekçesi raporlanır. Yeni veri bulunamazsa pilotun sınırlılığı deney raporunda açık kalır.

### OV-02 · DVW olay eşleme ve kimlik kuralları · P0 · OV-01

- **İş:** Mevcut Python okuyucusuna dayanan tekrar oynatma için maç/set/ralli kimliği, ralli başı rotasyon, servis, kazanım, skor ve kodlanmış temasları tutarlı biçimde eşle. Yalnız dosyada güvenilir biçimde bulunan temas ve ayrıntıları taşı. Eksik alanları bilinmeyen olarak koru. Dosyalar arasında oyuncu kimliği doğrulanamıyorsa forma numarasını sezon boyunca ortak kimlik sayma. Hata ve uyumsuz kod profili için okunabilir hata çıktısı ver.
- **Teslim:** Eşleme tablosu, okuyucu doğrulama sonuçları ve mevcut Java olaylarıyla kesişen alanların örneği.
- **Kabul:** Bir tam DVW dosyası kaynak skoru, seti ve rallileriyle karşılaştırılır. Eksik rotasyon atlanır ve gerekçesi görünür. Eski hücum deneyi aynı girdide aynı sonucu verir.

### OV-03 · Gerçek maç yeniden oynatma akışı · P0 · OV-02

- **İş:** Yerel DVW dosyasını seçme veya önceden tanımlı örnek maç açma, güvenli dosya doğrulama, sırayla okuma, tempo ayarı ve bitiş durumu. Her oturum kendi analiz durumunu taşır. Sayfa tekrar okunduğunda çift sayım oluşmaz. Kaynak DataVolley olarak gösterilir.
- **Teslim:** Gerçek maçın mevcut Python dedektörlerine ve OpenVolleyMonitor’a bağlanabildiği yerel akış. Bağlantı ve dosya taşıma sözleşmesi uygulama öncesi gözden geçirilir.
- **Kabul:** Bir DVW maçı ilk ralliden son rallisine dek ekrandan tüketilir. Eksik veya desteklenmeyen dosya anlaşılır hata üretir. Java simülasyon senaryoları da aynı ekran üzerinden açılabilir.

## Analiz ve deney

### OV-04 · Deney protokolü ve sabit karşılaştırma grupları · P0 · OV-01

- **İş:** Kronolojik eğitim/kalibrasyon/test ayrımını maç bazında sabitle. Model girdilerinin o ralli anında mevcut olduğunu, test maçlarının eşik seçiminde kullanılmadığını kontrol et. Tekrarlanabilir config/model sürümleri ve alarm ölçütleri tanımla.
- **Teslim:** Maç listeleri, parametreler, metrik açıklamaları ve deney komutu. Alarm olayı ile eşik üstünde kalan ralli sayısı ayrı sayılır.
- **Kabul:** Aynı veri ve ayar aynı sonucu verir. Brier skoru tahmin kalitesi için, maç başı alarm ve gecikme alarm davranışı için ayrı raporlanır.

### OV-05 · Olabilirlik oranlı CUSUM · P0 · OV-04

- **İş:** Mevcut toplamsal CUSUM’a alternatif olarak Bernoulli olabilirlik oranlı tek taraflı CUSUM ekle. Ralli başına aynı öğrenilmiş normal p₀ kullanılır. p₁ < p₀ altında sınanacak düşüş büyüklüğü önceden seçilir veya kalibrasyon maçlarında belirlenir. Sağlıklı olasılık sınırları, eksik olay, takım/rotasyon ayrımı ve set sıfırlaması test edilir.
- **Teslim:** Python yöntem seçeneği, model artefaktı veya konfigürasyon, alarm kanıtı ve sınır testleri.
- **Kabul:** Kontrollü kayıp ve toparlanma senaryoları beklenen davranışı gösterir. İki CUSUM aynı p₀ ve aynı kalibrasyon bütçesiyle ayrı eşik öğrenir. Test verisinden eşik öğrenilmez.

### OV-06 · Rotasyon bilgisi ve eşik etkisinin karşılaştırması · P0 · OV-04, OV-05

- **İş:** Demo sabit %65 / 2,50 ayarını tarihsel referans olarak tut. Fark CUSUM’unda sabit %65, veriden öğrenilen tek genel oran ve rotasyona özel oranı ortak kalibrasyon hedefiyle dene. Sonra aynı rotasyon olasılığıyla fark ve olabilirlik oranı CUSUM’unu kıyasla. Olasılık tahmini ve alarm davranışını ayrı yorumla.
- **Teslim:** Kalibrasyon/eşik tablosu, alarm olayları, örnek vakalar ve tekrarlanabilir test raporu.
- **Kabul:** Karşılaştırmalar aynı uygun test rallilerinde yapılır. Alarm adedi farkından otomatik doğruluk sonucu çıkarılmaz.

### OV-07 · Öğrenilmiş oyuncu modelinin final akışına alınması · P0 · OV-02, OV-04

- **İş:** Sabit −0,40 hücum kuralını ve mevcut öğrenilmiş oyuncu referansını aynı DVW yeniden oynatma akışına bağla. Pilotun 10 rallilik penceresini ve minimum beş hücumu açıkça göster. Adil karşılaştırmada sabit kuralı da aynı pencereyle değerlendir. Aktif pencerenin oyuncu geçmişine sızmasını önle.
- **Teslim:** Oyuncu alarmı için gözlenen ve beklenen verim, sapma, eşik, deneme sayısı ve ilgili ralli aralığı.
- **Kabul:** Yetersiz hücum sayısı ile değerlendirilen ama alarm vermeyen pencere ayrıştırılır. Deney ve model sürümü kaydedilir.

### OV-08 · Uzman değerlendirmesi ve kontrollü düşüş testi · P0 · OV-04, OV-06, OV-07

- **İş:** Mümkünse uzman, dedektör sonuçları kapalıyken DVW olay dizisinde incelemeye değer düşüşleri aralık ve özneyle işaretler. Alarm–düşüş eşleştirme penceresi önceden belirlenir. Kontrollü simülasyonda P2/P4, toparlanma, hücum düşüşü, set değişimi ve tekrar okuma vakaları kullanılır.
- **Teslim:** Etiket yönergesi, mevcutsa uzman değerlendirmesi ve sentetik kontrol sonuçları.
- **Kabul:** Etiket varsa yakalama, gecikme ve maç başı gereksiz alarm ölçülür. Etiket yoksa gerçek maç alarm yükü ve kontrollü senaryoda davranış ayrı raporlanır.

### OV-09 · Manşet bağlamı pilotu · P1 · OV-01, OV-04, OV-06

- **İş:** DataVolley manşet kodlarını beceri ve scout profiliyle eşle. Sonuç belli olmadan yapılabilen manşet sonrası tahmini, ralli başı tahminden ayrı değerlendir. Manşette biten veya ace olan ralli için gelecek bilgisi kullanma. Rotasyon ve manşetli modele aynı uygun alt kümede Brier ve alarm ölçümü uygula.
- **Teslim:** Alan kapsaması, tahmin anı ve karşılaştırma raporu. Yeterli veri varsa deneysel model seçeneği.
- **Kabul:** Eksik manşette referans rotasyon modeline dönülür ve dönüş sayılır. Kapsama yetersizse model açılmadan neden belgelenir.

## İzleme ve karar desteği

### OV-10 · İzleme ve gerekçeli KDS çıktısı · P0 · OV-03, OV-05, OV-07

- **İş:** Ekranda sentetik/gerçek kaynak, seçili dedektör ve model sürümünü göster. Set, skor, rotasyon, oyuncu, temaslar ve alarm kanıtını ilgili ralliye bağla. Üç durumu görünür yap: alarm var, geçerli değerlendirme var ve alarm yok, veri yetersiz. Aynı alarm devam ederken farklı uyarı olarak listeleme.
- **Teslim:** Takım alarmında beklenen side-out, CUSUM, eşik ve kayıp aralığı. Oyuncu alarmında gözlenen/beklenen verim, sapma, eşik ve deneme. KDS, bu kanıtla ilgili rallilerin, manşet-hücum zincirinin veya rotasyon düzeninin incelenmesini önerir.
- **Kabul:** Kullanıcı alarmı tek ekranda kaynağı ve hesabıyla doğrulayabilir. Sistem nedensel oyuncu kusuru, yorgunluk tanısı veya otomatik değişiklik kararı üretmez. Model seçiminin ralli çıktısında ve ekranda eşleştiği sınanır.

### OV-11 · DVW bölge görünümü · P1 · OV-01, OV-03, OV-10

- **İş:** Yeterli kodlanmış bölge varsa servis/hücum varış bölgelerini beceri ve kaynak bazında göster. Bölge kapsamasını ve kaç olayın eksik olduğunu görünür kıl. Konilerle kodlanmış yönleri doğrudan varış bölgesine çevirmeden ayrı değerlendir.
- **Teslim:** Gerçek DVW için veriye dayanan bölge görünümü veya kapsama sınırlaması. Mevcut sentetik hücum çıkış bölgesi grafiği doğru adla korunur.
- **Kabul:** Grafikteki sayım geçerli olay sayısıyla eşleşir. Kayıtsız düşüş noktası tahmin edilmez.

## Kabul ve final

### OV-12 · Uçtan uca doğrulama ve çalışma komutları · P0 · OV-03, OV-06, OV-07, OV-10

- **İş:** Java paketleme, Python birim testleri, sentetik tam maç HTTP regresyonu, gerçek DVW tekrar oynatma ve tarayıcı kontrolü. Temiz çalıştırma rehberinde servislerin başlatılması, senaryo, örnek DVW, model seçimi ve sonuç üretimi yer alsın.
- **Kabul:** Bir sentetik maç beklenen alarma ulaşır. Bir gerçek maç öğrenilen modelle baştan sona oynatılır. Model ve eşik sürümü, kanıt ve dosya kaynağı doğrulanır. Engelli veya koşullu her iş devir kaydında görünür.

### OV-13 · Rapor, sunum ve demo senaryosu · P0 · OV-08, OV-12

- **İş:** Son rapor ve sunumda hedef, veri kapsamı, mimari, formüller, kalibrasyon ayrımı, sabit/öğrenilen kıyas, vaka ve sınırlılıkları tutarlı anlat. Bir kontrollü ve bir gerçek DVW kesiti hazırla. [Literatür notundaki](final-sunum-literatur.md) kaynakları uygulanan ve incelenen yöntemlerden ayır.
- **Kabul:** Sunumdaki her nicel sonuç deney raporuna bağlanır. Gerçek maçtan öğrenme, sentetik doğrulama ve uzman doğrulaması ayrı ifade edilir. Tamamlanmamış özellikler çalışan demo olarak sunulmaz.

### OV-14 · Maç galibi tahmini · P2 · OV-12, OV-13 ve kapsam kararı

- **İş:** Gerekiyorsa belirli bir tahmin anı seç ve yalnız o ana kadar elde edilen DVW özellikleriyle bir model karşılaştırması tasarla. Skor temelli bir temel yöntem kullan.
- **Kabul:** Ayrı araştırma sorusu, ayrı metrik ve bağımsız test maçları tanımlanmışsa yürütülür. Alarm doğrulaması yerine kullanılmaz.

## İlerleme ve devir

İlk sprint OV-01, OV-02 ve OV-04. Bunlar tamamlanırken OV-05 için kontrollü senaryo testleri hazırlanabilir. Bir sonraki teslim OV-03 ve OV-10 ile gerçek maçın ekrana bağlanmasıdır. Son deney ve demo kabulünden sonra P1 maddeleri, veri kapsamına göre açılır. Takvim ve kişi ataması ekip tarafından kesinleştirilir.

Geliştirici her işte değişen dosyaları, test kanıtını ve açık engelleri ekler. Açık durum [iş listesinde](../../agents_logs/backlog.md), tamamlanma kanıtı [iş geçmişinde](../../agents_logs/backlog_history.md), kabul sırası [ilerleme kaydında](../../progression.md) tutulur.
