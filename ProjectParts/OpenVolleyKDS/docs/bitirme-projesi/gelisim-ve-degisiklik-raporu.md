# OpenVolleyKDS Bitirme Projesi — Gelişim ve Değişiklik Raporu

**Rapor tarihi:** 4 Aralık 2026  
**İncelenen dönem:** İlk proje notundan Java 25 simülatörünün kabulüne ve ilk iki anomali dedektörünün tasarımına kadar  
**Başlangıç belgesi:** [Bitirme Projesi 1. NOT](Bitirme%20Projesi%201.%20NOT.md)

## Özet

OpenVolleyKDS, salon voleybolunda ralli olaylarını kullanarak takım ve oyuncu düzeyinde performans uyarıları üretmeyi amaçlayan bir bitirme projesidir. İlk proje notu, giyilebilir sensörlerle fiziksel efor takibinden DataVolley gözlem kayıtlarına geçişi, birden fazla anomali algoritmasını ve gelişmiş bir karar destek modelini aynı çerçevede ele alıyordu. İncelemede ilk nottaki örnek JSON'un, maç kaydından alınabilen alanları, proje tarafından hesaplanacak metrikleri ve ayrıca kanıt gerektiren tahminleri bir araya getirdiği görüldü. Bu ayrım veri kaynağının sınırlarını belirlemek ve çalışır bir ilk prototip kurmak için yeniden ele alındı.

Uygulama aşamasında Java 25 ve Spring Boot ile sentetik maç simülatörü geliştirildi. Simülatör, normal bir maç ile P4 rotasyonunda art arda servis karşılama kayıpları içeren bir maçı üretebiliyor. Ralliler sıralı ve sayfalı REST yanıtlarıyla servis ediliyor. Yerel kabul çalışmasında iki senaryo maç sonuna kadar okundu ve aynı başlangıç tohumu ile yeniden üretilebilirlik kontrol edildi. Analiz katmanı için rotasyon bazlı side-out düşüşü ve oyuncu bazlı hücum verimliliği düşüşü seçildi. Bunların formülleri ve beklenen alarm çıktıları tasarım düzeyinde belgelendi. Anomali servisinin uygulanması, KDS'nin bağlanması ve eşiklerin gerçek maçlarda değerlendirilmesi sonraki aşamadır. [Proje ilerleme kaydı](progression.md) · [Simülatör kabul kaydı](../../progression.md)

## 1. Başlangıç kapsamı ve raporun amacı

İlk proje notu, antrenörün maç sırasında oyuncu performansındaki değişimleri fark etmesini ve uygun bir tepkiyi değerlendirmesini hedefliyordu. Bu hedef için fiziksel ölçümler, gözlem kodları, skor ve rotasyon bilgisi, geçmiş oyuncu profilleri ve karar önerileri birlikte ele alınmıştı. Kavramsal olarak bu girdiler farklı soruları yanıtlar. Bir sıçrama sensörü hareketin fiziksel özelliğini ölçebilir. Maç gözlemi ise temasın hangi beceriyle yapıldığını ve oyunda nasıl sonuçlandığını gösterir. Oyuncu değişikliği gibi bir öneri ise bunlara ek olarak kadro, saha konumu ve yarışma kurallarını gerektirir.

İlk raporun geniş kapsamı, hangi işin önce tamamlanabileceğini belirlemeyi güçleştiriyordu. Örneğin bir ralli olayı içinde oyuncu kimliğiyle birlikte kalan kondisyon yüzdesi verilirse iki alan da aynı kaynaktan geliyormuş gibi görünebilir. Oyuncu kimliği bir kadro veya gözlem kaydına bağlanabilir. Yüzdeyle ifade edilen kondisyon tahmini ise ölçüm ve model doğrulaması gerektirir. Benzer biçimde, bir pozisyondaki side-out oranı sayımla elde edilirken bu oran için seçilen hedef, proje konfigürasyonu veya geçmiş maç verisiyle belirlenir.

Geliştirme aşamasında öncelik, girdisi tanımlı ve çıktısı yeniden üretilebilir bir yazılım akışı oldu. Önce veri biçimi ve gözlem sınırları doğrulandı. Sonra simülatörün, analiz servisinin ve KDS'nin yapacağı işler tanımlandı. Ardından bu tasarımın veri kaynağı tarafı Java uygulamasına dönüştürüldü. Bu rapor, o geçişte değişen varsayımları, tasarım kararlarının gerekçelerini ve mevcut uygulamayla gerçekten gösterilebilen sonuçları kayda geçirir. [İlk proje notu](Bitirme%20Projesi%201.%20NOT.md) · [Veri doğrulaması](datavolley-dogrulama.md) · [Mimari ve API](mimari-ve-api.md)

## 2. İlk nottan bu aşamaya değişiklikler

| Konu | İlk nottaki yaklaşım | Bu aşamadaki değişiklik ve gerekçe |
|---|---|---|
| Veri toplama | Sensörler ve DataVolley üzerinden geniş kapsamlı performans takibi | İlk prototip gözlemlenebilir maç olaylarına dayanır. Böylece donanım veya biyometrik veri beklenmeden ralli işleme denenebilir. |
| Örnek JSON | Ham temas, pencere istatistiği, tahminler ve KDS girdileri tek yapıda | Simülatör maç olayını servis eder. Analiz servisi pencereleri ve metrikleri hesaplar. KDS alarm kanıtını karar bağlamıyla birleştirir. |
| Canlı veri | DataVolley benzeri bir canlı veri beklentisi | İlk demo sentetik REST akışı kullanır. Gerçek dosya adaptörü ve lisanslı canlı bağlantı için ayrı doğrulama gerekir. |
| Algoritma kapsamı | Aksiyon yükü, ePV, yorgunluk, taktik ve rotasyon birlikte | İlk entegrasyon için iki dedektör seçildi. Gerekli alanlar mevcut REST şemasıyla taşınabiliyor. |
| Alarm yorumu | Bazı örneklerde sinyalden doğrudan yorgunluk ve oyuncu değişikliği sonucu | İlk öneriler gözlemlenen performansla sınırlı. KDS'ye alarm gerekçesi iletilir ve inceleme önerisi üretilebilir. |
| Uygulama | Formüller ve örnek çıktı seviyesinde tasarım | Java 25, Spring Boot ve dört katmanlı simülatör uygulaması tamamlandı. |

Özellikle iki karar sonraki çalışmayı etkiler. Birincisi, simülatörün yanıtını ham olaylara yakın tutmaktır. Aynı temas dizisi üzerinden ileride farklı pencere uzunlukları ve eşikler karşılaştırılabilir. İkincisi, kontrollü senaryolarla rastgele maçları birlikte kullanmaktır. Normal maçlar akışın genel tutarlılığını sınarken P4 gibi belirlenmiş bir durum, beklenen alarmın hangi rallide ortaya çıkacağını hesaplamaya izin verir. Sentetik maçta bir senaryonun tekrarlanabilir olması, gerçek maçta aynı örüntünün aynı sıklıkta görüldüğü yönünde bir sonuç sağlamaz.

İlk nottaki geniş algoritma listesi, araştırma yol haritası olarak kullanılabilir. Bu aşamada önceliklendirme kararı, her algoritmadan önce onun veri gereksinimini karşılamaktır. Aksiyon yükü için referans dağılımı, pas örüntüsü için yeterli eşleşme, ePV için bir olasılık modeli ve yorgunluk yorumları için bağımsız dayanak gerekir. İlk iki dedektörün ortak özelliği, girdilerinin maç olaylarında açıkça izlenebilmesidir. [Çalışma mantığı](calisma-mantigi.md) · [DataVolley veri doğrulaması](datavolley-dogrulama.md)

## 3. DataVolley doğrulaması ve veri kökeni

Data Volley 4, gözlemci tarafından kodlanan voleybol aksiyonlarının kaydedilmesini ve oyuncu, beceri, bölge veya rotasyon temelinde incelenmesini destekler. Üretici ayrıca Professional Web Client ile maç sırasında paylaşım olanağını belgeler. Bu özellik, ilk nottaki bütün alanları içeren bir üçüncü taraf JSON API sözleşmesi için kanıt olarak kullanılmadı. Bu aşamada canlı bağlantı denenmedi. Prototipte kullanılan akışın kaynağı uygulamanın ürettiği sentetik maçlardır. [Data Volley 4 ürün dokümanı](https://www.dataproject.com/Products/US/en/Volleyball/DataVolley4) · [Proje veri incelemesi](datavolley-dogrulama.md)

OpenVolley veri sözlüğü, DataVolley dosyasının ayrıştırılmasından sonra takım, oyuncu, beceri, değerlendirme, skor ve pasör pozisyonu gibi alanların nasıl temsil edilebildiğini gösterir. Pasör çağrısı ve hücum kombinasyonu ayrı kavramlardır. İlkinde pasörün kodlanan çağrısı, ikincisinde hücumun kombinasyon kodu yer alır. Projede pasın hangi hücumla sonuçlandığını analiz edebilmek için aynı rallide ilişkilendirilmiş bir pas–hücum çifti gerekir. Gerçek kayıtta bu ilişki kurulamazsa gözlem eksik sayılmalıdır. Örneğin kombinasyon kodundan doğrudan pasörün niyetini veya tüm alternatiflerini çıkarmak mümkün değildir. [OpenVolley alan sözlüğü](https://datavolley.openvolley.org/reference/dv_read.html) · [Ayrıştırılmış maç örneği](https://pydatavolley.openvolley.org/filtering.html)

Hücum kayıtlarında değerlendirme sembolü, ana top türü ve vuruş alt türü birbirinden ayrılır. Varsayılan hücum değerlendirmesinde `#` sayı, `=` hata, `/` blokla kaybedilen hücumdur. Aynı sembol başka beceride başka anlam taşıyabilir. Genişletilmiş hücum alt türünde `T` plase, `P` yumuşak smaç ve `H` sert smaçtır. Ana hücum türündeki `H` yüksek topu ifade eder. Bu ayrım plase oranı hesaplanırken özellikle önemlidir. İlk notta geçen `T` ve `P` kodlarının birlikte plase sayılması bu nedenle düzeltilmiştir. [Data Project kodlama kılavuzu](https://dataprojectwebsoftware.blob.core.windows.net/software/dvw4media/DataVolleyMedia_handbook.pdf#page=27) · [OpenVolley değerlendirme sözlüğü](https://datavolley.openvolley.org/reference/dv_read.html)

Projede veri kökeni şu şekilde raporlanır:

| Veri kökeni | Örnek | Projedeki karşılığı |
|---|---|---|
| Gözlem veya maç kaydına eşlenebilen alan | Takım, oyuncu, beceri, değerlendirme, ralli galibi, ralli başı rotasyon | Simülatör sentetik değer üretir. Gerçek kullanımda dosya adaptörü alanı eşler. |
| Opsiyonel gözlem ayrıntısı | Bölge, oyuncu sayısı, vuruş alt türü, kombinasyon veya video referansı | Kaynakta varsa taşınabilir. Eksikliği sıfır veya olumsuz sonuç olarak kodlanmaz. |
| Proje hesabı | Side-out oranı, hücum verimliliği, CUSUM | Geçerli gözlemler üzerinden analiz katmanı hesaplar. |
| Proje yapılandırması | Side-out hedefi, pencere boyutu, alarm eşiği | Konfigürasyonda sürümlenir. Demo değerleri ve gerçek maç eşikleri farklı doğrulamalar gerektirir. |
| Bağımsız model ya da ölçüm | ePV, kondisyon yüzdesi, sıçrama yüksekliği | İlk prototipte veri alanı olarak desteklenmez. |

Side-out, karşılayan takımın ralliyi kazanması olarak kullanılacaktır. Kazanılan rallinin ilk hücumda bitmesi gerekmez. Takım servis atarken kazanılan ralli ise break point hesabına girer. Bu tanımlar servis atan taraf ve ralli galibi alanlarıyla doğrudan uygulanabilir. İlk hücum başarısı ayrı bir metrik olarak ileride, ralli temaslarının sırasından hesaplanabilir. Ayrımı korumak, rotasyon alarmının hangi oyun sonucunu izlediğini açık tutar. [Proje veri incelemesi](datavolley-dogrulama.md)

## 4. Mimari ve iletişim kararı

Mimari üç işlev üzerine kuruludur. Veri kaynağı servisi maç ve ralli olaylarını sağlar. Ayrı analiz servisi aynı olayları sıralı biçimde tüketir, dedektörlerin durumunu günceller ve alarm kaydı oluşturur. KDS, analiz uygulamasının bir modülü olarak başlayabilir. Alarmın öznesini, ölçümünü ve maç bağlamını kullanarak antrenöre bir inceleme önerisi sunar. Mevcut uygulama bu mimarinin veri kaynağı servisidir. [Mimari ve API](mimari-ve-api.md)

Simülatörün Java uygulamasında katmanların sorumlulukları belirlenmiştir. HTTP katmanı istekleri doğrular ve yanıtı oluşturur. Uygulama katmanı maç oluşturma, saklamaya erişim, görünür ralli sayısı ve sayfalamayı yönetir. Domain katmanı skor, diziliş, servis, rotasyon ve temas zincirini üretir. Altyapı katmanı ise maçları süreç içinde saklar. Bu bölünme, bir HTTP sözleşmesi değişikliğinin oyun kurallarını doğrudan etkilemesini önler. Ayrıca depolama ya da taşıma tercihi değiştiğinde oyun mantığının aynı kalmasını kolaylaştırır. [Simülatör gereksinimleri](../../requirements.md) · [Ajan çalışma kuralları](../../AGENTS.md)

WebSocket ve yayıncı–abone modeli, olay hazır olduğunda tüketiciyi bilgilendirmek için değerlendirildi. İlk uygulamada **cursor tabanlı REST polling** seçildi. Analiz servisi en son başarıyla işlediği sıra numarasını bilerek aynı akışı kesintiden sonra yeniden okuyabilir. Ralli olayları maç oluşturulduğunda üretildiği için GET isteğinin tekrar edilmesi yeni ralli yaratmaz. Daha düşük yayın gecikmesi gerekirse bildirim katmanı eklenebilir. Güvenilir yeniden okuma için sıra numarası ve olay kimliği yine korunmalıdır.

Önerilen analiz algoritması, sayfa yanıtını tek bir işlem birimi saymaz. Bir sayfada birden çok ralli gelebilir ve tüketici her ralliyi sırayla işler. Eğer sayfanın yarısında işlem kesilirse analiz servisi son kaydedilen ralli numarasından devam eder. Aynı rallinin tekrar gelmesi CUSUM miktarını veya hücum sayısını ikinci kez artırmamalıdır. Bu davranış, dedektörün durumu ve işlenen sıra numarası aynı kaydetme sınırı içinde güncellendiğinde güvenceye alınabilir. Mevcut simülatörde maçlar bellekte tutulur. Sunucunun yeniden başlatılması durumunda eski maç kimliğinden devam etmek için kalıcı depolama ileride ayrıca gerekir. [Mimari ve API](mimari-ve-api.md) · [Simülatör gereksinimleri](../../requirements.md)

## 5. Simülatörün maç ve ralli üretimi

Maç oluşturma isteğinde senaryo, rastgele üretim tohumu, yayın aralığı ve kural seti gönderilir. İsteğe bağlı takım kimlikleri ile farklı eşleşmeler seçilebilir. Takımların altışar sentetik oyuncusu ve belirli saha rolleri vardır. Maç başına benzersiz bir kimlik üretilir. Aynı takımlar, senaryo, tohum ve kod sürümü kullanıldığında oyun olayları tekrarlanabilir. Çalıştırma kimliği ve yayın aralığı oyun sonuçlarının eşitliğini karşılaştırırken kapsam dışı tutulur.

Normal senaryoda simülatör ralli galibini olasılıkla belirler. Temel olasılık karşılayan takım için %58, servis atan takım için %42'dir. Bunlar maç verisinden tahmin edilmiş oranlar olmayıp normal üretim parametreleridir. Simülatör seçilen sonuca uygun bir temas dizisi kurar. Örneğin servis, manşet ve pasla başlayan bir ralli, hücum sayısıyla tamamlanabilir. Sonuç blokla kayıpsa hücumun değerlendirmesine bloklanma kodu ve rakibin sayıyla sonuçlanan blok teması eklenebilir. Bazı ralliler servis hatası veya ace ile ilk temasta sona erer. Bu yapı hem takımın ralli sonucunu hem de oyuncunun temas düzeyindeki katkısını analiz etmeye olanak verir.

Ralli galibi bir sayı alır. Set içindeki sıradaki rallide servis hakkı galibe geçer. Karşılama yapan takım servis hakkını kazandığında oyuncu dizilişi bir sıra döner. Ralli kaydına bu değişiklikten önceki diziliş yazıldığı için analiz servisi sonucun hangi rotasyonda ortaya çıktığını belirleyebilir. İlk dört sette 25, beşinci sette 15 puan hedefi ve en az iki puan farkı kullanılır. Üç set alan takım maçı tamamlar. Uzayan setleri sınırlamak için 40 puan seviyesinde önde olan tarafa avantaj veren sentetik bir bitiş kuralı uygulanır. Demo, mola, libero değişimi veya oyuncu değişikliği olaylarını modellemez. [Maç üreticisi](../../src/main/java/dev/openvolley/domain/MatchGenerator.java) · [Simülatör gereksinimleri](../../requirements.md)

P4 düşüş senaryosunda konuk takım ilk servisi atar ve ev sahibinin pasörü başlangıçta 4. bölgededir. İlk altı ralli boyunca konuk takım kazanır. Ev sahibi servis hakkını alamadığı için dizilişi değişmez. Bu altı gözlem aynı rotasyon altında sayılabilir. Senaryo bundan sonra normal üretime döner. P4 davranışının teste uygun tarafı, ilk alarm öncesindeki bütün ralli sonuçlarının ve sıralarının önceden bilinebilmesidir. [Çalışma mantığı](calisma-mantigi.md)

## 6. Endpoint'ler, alanlar ve tüketim

| Endpoint | Dönen veri | Kullanım |
|---|---|---|
| `POST /v1/simulations` | Maç kimliği, durum, kaynak, takımlar ve kombinasyon sözlüğü. HTTP 201 ve Location başlığı. | Yeni simülasyon başlatma. |
| `GET /v1/matches/{matchId}` | Maç ve kadro metadatası. | Oyuncu kimliklerini ve senaryo verisinin bağlamını çözme. |
| `GET /v1/matches/{matchId}/rallies?after=0&limit=50` | Ralli listesi, `nextAfter`, `status`. | Olayları işleme ve kaldığı yerden devam etme. |

Ralli olayında `sequence` maç boyunca artar, `rallyNumberInSet` her sette yeniden başlar. `scoreBefore` ve `scoreAfter` ralliye karşılık gelen skor değişimini, `servingTeam` ve `winnerTeam` tarafları bildirir. `setterPositionBefore` rotasyon analizinin temel alanıdır. `lineupBefore` saha konumu ve oyuncu kimliğini eşler. Temas listesinde beceri, oyuncu ve değerlendirme kodu bulunur. Hücum olaylarında vuruş alt türü ve kombinasyon kodu bulunabilir. Pas–hücum bağı `precedingSetIndex` ile temsil edilir. Bu alanlar iki ilk dedektörün ihtiyaç duyduğu gözlemleri taşır. [HTTP sözleşmesi](../../src/main/java/dev/openvolley/api/SimulationController.java) · [Mimari ve API](mimari-ve-api.md)

Maçın tamamı bellekte saklansa da olaylar istenen hızla görünür hâle gelir. Yayın başlangıcından beri geçen süre milisaniye, yayın aralığı aynı birim ve $N$ toplam ralli sayısı olmak üzere görünür kayıt sayısı şöyle hesaplanır:

$$
V(t)=\min\left(N,\left\lfloor\frac{t}{\mathrm{intervalMs}}\right\rfloor\right)
$$

Örneğin aralık 750 ms ise 2.400 ms sonunda ilk üç ralli görünür. Bu sayı maç süresi ya da fiziksel ralli süresi olarak yorumlanmaz. `startedAt` ve `endedAt` alanları bu sürümde boş gelir. `after=2` isteği yalnız üçüncü ve sonrasındaki görünür olayları döndürür. Sayfa boşsa cursor aynı kalır. Durum `FINISHED` olduğunda istemci, kalan kayıtları okuyup boş son sayfada durur. [Yayın hesabı](../../src/main/java/dev/openvolley/application/SimulationStore.java) · [Çalıştırma ve istek örnekleri](../../README.md)

## 7. İlk dedektör — Rotasyon bazlı side-out düşüşü

`ROTATIONAL_BOTTLENECK`, takımın servis karşıladığı bir rotasyonda birikimli performans düşüşünü izler. Girdi ralli başındaki pasör pozisyonu, servis atan takım ve ralli galibidir. Servis atan takımın karşısındaki takım alıcıdır. Alıcı ralliyi kazanırsa $x_t=1$, kaybederse $x_t=0$ olur. Her takım ve rotasyon için ayrı sayaç tutulur. Aynı takım servis atmaya başladığında, o ralli onun side-out serisini güncellemez. Set değişiminde sayaç sıfırlanır. Böylece bir takımın P4 göstergesi başka rotasyonlar veya önceki setlerin sonuçlarıyla karışmaz.

Tek taraflı kümülatif toplam (CUSUM) şu şekilde tasarlanmıştır:

$$
C_t = \max(0,C_{t-1}+p_0-x_t-k)
$$

Burada $p_0$ beklenen side-out oranıdır. $k$ toleransı küçük sapmaların birikmesini sınırlar. Demo konfigürasyonunda $p_0=0{,}65$, $k=0{,}15$, alarm eşiği $h=2{,}5$ ve başlangıç skoru $C_0=0$ kullanılır. Alarm koşulu $C_t>h$ olur. Karşılama kaybında artış 0,50, karşılama galibiyetinde azalış 0,50'dir. Alt sınır, başarılı serilerin ileride oluşacak düşüşü süresiz maskelemesini önler.

| P4 gözlemi | Karşılama sonucu | CUSUM | Alarm koşulu |
|---|---|---:|---|
| 1 | Kayıp | 0,50 | Sağlanmaz |
| 2 | Kayıp | 1,00 | Sağlanmaz |
| 3 | Kayıp | 1,50 | Sağlanmaz |
| 4 | Kayıp | 2,00 | Sağlanmaz |
| 5 | Kayıp | 2,50 | Sağlanmaz |
| 6 | Kayıp | 3,00 | Sağlanır |

İlk prototipte bu dedektörün seçilme gerekçesi, olay şemasının bütün gerekli bilgileri taşıması ve simülatörde hazır bir pozitif test senaryosu bulunmasıdır. Beklenen alarm altıncı rallide açılır. Bir uygulama testi, beşinci rallideki eşitliğin alarm üretemediğini ayrıca doğrulamalıdır. Alarm kanıtı takım, set, rotasyon, ralli numarası, önceki ve güncel sayaç, hedef ve eşik bilgilerini içerebilir. KDS bu kanıtla karşılamanın ve ilk hücum düzeninin incelenmesini önerebilir. Sonucun hangi oyuncu veya teknik hatadan kaynaklandığını söylemek için temas düzeyinde ek inceleme gerekir. [Çalışma mantığı](calisma-mantigi.md) · [Alarm sözleşmesi](mimari-ve-api.md)

## 8. İkinci dedektör — Oyuncu bazlı hücum verimliliği düşüşü

`EFFICIENCY_COLLAPSE`, belirli bir oyuncunun yakın dönemdeki net hücum sonucunu ölçer. İlk notta bu alarm, hücum verimliliği ve ePV üzerinden hesaplanan üstel hareketli ortalamayla birlikte tasarlanmıştı. Prototip kapsamı mevcut hücum kodlarıyla hesaplanabilen verimlilik koluna daraltıldı. Bu seçim, ayrı bir ralli olasılığı modelini beklemeden oyuncu düzeyinde bir performans uyarısı tasarlamayı mümkün kılar.

Pencere aynı sette tamamlanan son beş ralliden oluşur. Bu rallilerdeki bütün `ATTACK` olayları takım ve oyuncu kimliği üzerinden gruplanır. Bir rallide bir oyuncunun birden fazla hücumu olabilir. Her geçerli değerlendirme girişimin paydasına katılır. Doğrudan sayı paya +1, doğrudan hata veya blokla kayıp −1 katkı verir. Oyunda kalan hücum paya sıfır katkı verir. Formül şöyledir:

$$
E_w=\frac{N_{\#}-N_{=}-N_{/}}{N_{\mathrm{deneme}}}
$$

İlk beş ralli tamamlanınca pencere değerlendirmeye alınabilir. Oyuncuya ait değerlendirilmiş hücum sayısı beşin altındaysa alarm açılmaz. Yeterli veri varsa demo alarm koşulu $E_w\leq -0{,}40$ olur. Bu eşik, oyuncunun geçmiş ortalamasından sapmayı değil, yakın pencerenin mutlak net verimliliğini ölçer. KDS'nin yorumu da bu kapsamda kalmalıdır. Örneğin düşük verim, belirli bir dönemde kayıpların sayılardan daha fazla olduğunu gösterir. Bu durum oyuncunun genel performansını veya fiziksel durumunu tek başına belirlemeye yetmez.

Örnek senaryoda bir oyuncu beş hücumda bir sayı, bir doğrudan hata, iki blokla kayıp ve bir oyunda kalan hücum üretir. Sonuç $(1-1-2)/5=-0{,}40$ olur. Eşik eşitliği içerdiği için beş deneme tamamlanır tamamlanmaz alarm koşulu sağlanır. Kontrollü maç senaryosu bu dağılımı bir oyuncuda toplamalı, skor ve ralli sonuçlarının temas zinciriyle tutarlı olmasını korumalıdır. Mevcut P4 senaryosunda bloklanan aksiyonlar farklı hücumculara dağılabildiğinden, ikinci algoritmanın kabul testi için ayrı bir üretim senaryosu gerekir. [Çalışma mantığı](calisma-mantigi.md) · [Maç üreticisi](../../src/main/java/dev/openvolley/domain/MatchGenerator.java)

İki dedektör aynı ralli sayfasını okuyabilir. Rotasyon dedektörü takım bazında ve yalnız servis karşılama olaylarıyla durum günceller. Hücum dedektörü ise oyuncu bazında, pencere içindeki geçerli hücum temaslarını sayar. Bu ayrım, aynı maçta gözlenen iki alarmın ayrı kanıtlarla açıklanabilmesini sağlar. Aynı rallide iki koşul oluşursa birinin diğerine neden olduğu sonucu çıkmaz. KDS her alarm için ilgili özne ve ölçümü göstermeli, devam eden koşullarda tekrar bildirim politikasını analiz servisi yönetmelidir.

## 9. Diğer yöntemlerin sonraki aşamaya alınması

**Aksiyon yoğunluğu.** Simülatör kayıtlı temasları ve sıçrama gerektirebilen bazı becerileri içerir. Ağırlıklı yük veya Z-skoru kullanılacaksa mevcut pencere ve referans pencere aynı kuralla ölçülmelidir. Oyuncu için geçmiş veri azsa ya da standart sapma sıfırsa skor hesaplanamaz. Bu metrik kayıtlı katılımı gösterir. Sıçrama yüksekliği, fiziksel efor ya da toparlanma süresi için farklı ölçümler gerekir.

**Pasör dağılımı.** Pas–hücum bağlantısı ve kombinasyon bilgisi üzerinden pasörün belirli kombinasyonları ne sıklıkla kullandığı sayılabilir. Shannon entropisi için yeterli sayıda geçerli eşleşme ve bilinen kombinasyon sözlüğü gerekir. Düşük entropinin manşet kalitesi, pasörün erişebildiği seçenekler ve skor bağlamı düşünülerek yorumlanması gerekir. Kontrollü senaryo tek kombinasyona ağırlık verebilir. Gerçek maçta anlamlı eşik için gözlemlenen dağılımlar değerlendirilmelidir.

**ePV ve dolaylı yorgunluk.** Bir aksiyon öncesi ve sonrası ralli kazanma olasılığı farkı, açık bir takım perspektifi ve eğitilmiş bir olasılık modeli gerektirir. Plase payı veya bloklanma oranı davranış değişimi gösterebilir. Yorgunluk gibi fizyolojik bir yorum bu değişimin bağımsız bir ölçümle ilişkisi kurulduğunda araştırılabilir. Bu nedenle ilk iki dedektörün eşik testi dışında tutuldu. KDS'nin yedek seçimi için de mevcut kadro, değişiklik geçmişi ve kuralların sağladığı uygunluk bilgisi ayrıca gereklidir. [DataVolley veri doğrulaması](datavolley-dogrulama.md) · [Anomali tasarımı](mimari-ve-api.md)

## 10. İlk yazılım demosu ve kabul bulguları

Demo, Java 25 ile derlenen Spring Boot uygulamasının yerelde çalıştırılması ve ayrı bir HTTP istemcisinin API'yi tüketmesi üzerinden yapıldı. İstemci önce simülasyon oluşturdu, ardından maç kimliğini kullanarak rallileri küçük sayfalar hâlinde aldı. Sayfa cursor'ı cevapla birlikte takip edildi. Son ralli okunup boş ve tamamlanmış sayfa alınınca maç tamamlandı. Bu düzen, analiz servisinin ağ üzerinden yapacağı temel okuma biçimini taklit etti.

| Kabul adımı | Kayıtlı sonuç |
|---|---|
| Java 25 ile üretim paketi | Maven paketlemesi başarılı. |
| P4 senaryosu | Maç sonuna kadar 181 ralli alındı. İlk altı ralli aynı P4 rotasyonunda AWAY galibiyeti olarak doğrulandı. |
| Normal senaryo ve tekrar | Aynı tohumla iki çalıştırmada 177'şer ralli alındı. Maç ve ralli kimlikleri hariç olay içerikleri eşleşti. |
| Maç tutarlılığı | Sıra, skor değişimi, servis hakkı, diziliş ve temas dizisindeki pas–hücum bağı kontrol edildi. |
| REST davranışı | Cursor ile tekrar okuma, bilinmeyen maç ve geçersiz istek sınıfları kontrol edildi. |

Bu sayılar, kabul sırasında kullanılan belirli sentetik maçlara aittir. Takımlar, tohum veya senaryo değiştiğinde ralli sayısı değişebilir. Demosu yapılan çıktı bir maç akışıdır. P4 alarmının beklenen değeri bu akış üzerinde formülle hesaplanabilir, ancak bu kabul çalışmasında ayrı analiz servisiyle alarm üretimi ölçülmedi. Hücum alarmı da tasarım örneği olarak hesaplandı. KDS'nin öneri üretmesi, ikinci takım veya oyuncu düzeyinde doğrulamayla birlikte entegrasyon aşamasında gösterilecektir. [Simülatör kabul kaydı](../../progression.md) · [Çalışma mantığı](calisma-mantigi.md)

## 11. Sonuç ve sonraki doğrulama adımları

İlk raporda çeşitli veri kaynakları ve algoritmalar kapsamlı biçimde düşünülmüştü. Bu aşamanın somut sonucu, inceleme gerektiren varsayımların belirlenmesi, olay sözleşmesinin tanımlanması ve bu sözleşmeye uygun sentetik maç üreten bir uygulamanın geliştirilmesidir. Simülatör maç ve ralli uçlarını, zamanlanmış görünürlüğü ve sıralı tüketimi destekler. İlk analiz hedefleri, takım düzeyinde servis karşılama sapması ve oyuncu düzeyinde hücum verimliliğinin düşmesidir. İki hedef de açıklanabilir hesaplara ve izlenebilir ham veri alanlarına dayanır.

Bir sonraki kabul çalışmasında ayrı analiz servisi P4 maçını okuyup altıncı rallide tek bir rotasyon alarmı üretmelidir. Ardından hücum senaryosu eklenip gereken beş hücum sağlandığında oyuncu alarmı açılmalıdır. Pencere dolmadan alarm açılmaması, tekrar okumanın çift sayım üretmemesi ve set geçişlerinin durumu doğru sıfırlaması aynı çalışmada sınanabilir. KDS'nin ilk çıktısı her iki alarm için de ilgili özneyi, göstergeyi ve önerilen incelemeyi açıklayan bir kayıt olabilir.

Gerçek maç aşamasında önce bir tamamlanmış DVW dosyasıyla eski ve yeni kayıtlar karşılaştırılmalı, özellikle kadro ve rotasyon alanlarının doluluğu ölçülmelidir. Ardından gerçek maç gözlemlerinde kullanılan kod profili, turnuva bağlamı ve örnek sayısı dikkate alınarak hedef ve eşikler değerlendirilmelidir. Sentetik kabulün sağladığı tekrarlanabilirlik yazılımın denetlenmesini kolaylaştırır. Sahadaki karar değeri ise gerçek maçlarda elde edilecek hata oranları ve alarm örnekleriyle ölçülmelidir. [İlerleme planı](progression.md) · [Mimari ve API](mimari-ve-api.md)

## Kaynaklar

1. [Bitirme Projesi 1. NOT](Bitirme%20Projesi%201.%20NOT.md) — Başlangıç raporu ve kavramsal algoritma önerileri.
2. [DataVolley veri doğrulaması](datavolley-dogrulama.md) — Veri alanları, kodlama düzeltmeleri ve uygulama sınırları.
3. [Ralli akışı, anomali tespiti ve KDS API tasarımı](mimari-ve-api.md) — Servis sınırları, istek ve yanıt sözleşmeleri.
4. [OpenVolleyKDS çalışma mantığı](calisma-mantigi.md) — Algoritma tanımları ve örnek hesaplar.
5. [OpenVolleyKDS gereksinimleri](../../requirements.md) ve [kabul kaydı](../../progression.md) — Uygulama kapsamı ve demo bulguları.
6. [Data Project — Data Volley 4](https://www.dataproject.com/Products/US/en/Volleyball/DataVolley4) ve [kodlama kılavuzu](https://dataprojectwebsoftware.blob.core.windows.net/software/dvw4media/DataVolleyMedia_handbook.pdf#page=27) — Ürün özellikleri ve gözlem kodları.
7. [OpenVolley — DataVolley dosya ayrıştırıcı ve alan sözlüğü](https://datavolley.openvolley.org/reference/dv_read.html) — Ayrıştırılmış olay alanları ve varsayılan kod yorumları.
