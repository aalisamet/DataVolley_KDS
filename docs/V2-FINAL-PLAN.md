# OpenVolley · Mevcut verilerle final yol haritası

20 Aralık 2026 · v2.19 plan kaydı · Çalışan uygulama [v2.18](https://github.com/aalisamet/DataVolley_KDS/commit/fa51a803de1f51ff75b5fe0160c42501105e8f8d)

**Final sorusu** Antrenör işaretli bir rallide neyin değiştiğini, bunun geçmişte ne kadar sık görüldüğünü ve hangi temasları incelemesi gerektiğini anlayabiliyor mu? Kontrollü koşullarda bu değişimi kaç fırsatta yakalıyoruz?

**Kapsam** Beş pilot ve yerel 189 DVW maçı korunur. Yeni veri, ücretli uzman, video, SRE ve altyapı değişikliği teslim koşulu değildir. SRE teslim sonrasına ayrıldı. Java API'si, depolama ve servis sınırları korunur. Bu plan ekran tasarımı için bir öneridir. Arayüzün yeniden yazılması bu teslimde yapılmadı.

## 1 · Verinin taşıdığı analizler

| 20 Aralık yerel sayımı | Ne yapabiliriz? | Sınır |
|---|---|---|
| 189 arşiv maçı, 29.790 ralli | Takım ve maç içi karşılaştırma | 5 pilot deney grubunu ayrı tut |
| 135 takım kimliği, 13 takımda en az 5 maç, 10 takımda en az 10 maç | Geçmişi yeterli takımlarda tarihli karşılaştırma | Bu değerler arşiv toplamı. Seçili maçtan önceki sayı daha düşük olabilir. |
| 26.845 doğrudan servis → manşet çifti, hepsinde servis bölgesi, 1.630 manşet hata kodu | Bölge başına karşılama hata oranı | Manşetsiz servisler bu paydada yok. Servis bölgesi oyuncunun koordinatı değil. |
| 28.577 geçerli alıcı rotasyonu ve 28.577 geçerli servisçi takım rotasyonu | P1–P6 için servis ve karşılama fazları | Aynı rallinin iki bakışı. Yedi şüpheli maçta rotasyonlar kapalı. |

**Sayım kuralı.** v2.18 izleyicisinde archive.history ile aynı grup ve takım kodunu birleştir. Replay satırlarının ilk iki temasında sırasıyla farklı takımlardan SERVE ve RECEPTION ara. İlk temasın endZone, ikinci temasın evaluationCode alanını kullan. Hata sembolü eşittir. Rotasyon sayımında sideout(row) ve servis atan takımın geçerli başlangıç konumu ayrı incelenir. Bunlar yerel kapsam sayılarıdır. Üretim metriğinde tanınmayan değerlendirmeleri ayrıca say.

**Veri kararı.** [Yeni arşiv](../ProjectParts/OpenVolleyKDS/reports/v2-dvw-research.md) yerel betimsel incelemede kalır. Ham veri yayımlanmaz. Eğitim hakları ve sezon tutarsızlığı çözülmeden bu arşivde yeni model eğitimi veya eşik ayarı planlanmadı. Beş pilotla mevcut deneyleri tekrar etmek ve kontrollü test yapmak mümkündür. [Önceki model kararı](../ProjectParts/OpenVolleyKDS/reports/v2-ml-decision.md) geçerli.

## 2 · Teslim sırası

Her satır ayrı İngilizce commit ve test kanıtıyla kapatılacak. P0 final çekirdeğidir. P1 zaman kalırsa yapılır. P1 ertelenirse final kabulü devam eder.

| Sürüm | Öncelik ve bağımlılık | Çıktı | Kapanış koşulu |
|---|---|---|---|
| v2.19 | Plan | Veri kapsamı, iş sırası ve sınırlar | Yerel sayımlar ve belge bağlantıları doğrulandı |
| v2.20 | P0 · 19 | Deney kuralları, veri uygunluğu ve zaman kesiti | Aynı gün ve gelecek dışlanır. Eksik kayıt başarıya dönüşmez. Beş pilot sonuçları korunur. |
| v2.21 | P0 · 20 | Bilinen değişimlerle dedektör karşılaştırması | Aynı girdide sabit, fark ve olabilirlik CUSUM ile iki hücum yöntemi tekrarlanabilir. Kontrol ve kaçırılan olaylar raporlanır. |
| v2.22 | P0 · 20 | Servis bölgesi ve manşet hata haritası | Hacim ve hata oranı ayrı. Hücreden kaynak ralliye gidilir. Nebraska örnekleri tutar. |
| v2.23 | P0 · 20, 22 | Geçmiş maçla karşılaştırma ve tekrar | Ev/deplasman değişimi kimliği bozmaz. P5 ve B5 ayrı, referans ve tarih ekranda görünür. |
| v2.24 | P0 · 21–23 | KDS açıklama kartları | Gözlem, geçmiş, karşı bulgu, örneklem ve inceleme eylemi kaynaklarla gösterilir. |
| v2.25 | P0 · 24 | Ekran prototipi ve kullanıcı anlatımı | Üç görev masaüstü ve mobil taslakta çalışır. Görsel yön değerlendirilir. |
| v2.26 | P0 · 25, tasarım kararı | Mevcut JavaScript panelinin düzenlenmesi | Klavye, 390 ve 1366 piksel, kaynak ve takım geçişi, yetersiz veri testleri geçer. Mevcut tasarım korunursa aynı görevler mevcut ekranda iyileştirilir. |
| v2.27 | P1 · 20 | Servis ve karşılama fazları için 12 hücre | İki fazın paydası, kapsamı ve P1–P6 kaynakları doğrulanır. |
| v2.28 | P1 · 20–21 | Hücum yoğunlaşması veya servis hatası EWMA deneyi | Önce HHI. EWMA yalnız eşit alarm bütçesiyle ek fayda incelenebiliyorsa. Varsayılan alarm açılmaz. |
| v2.29 | P0 · 20–26 | Final kabulü ve güncel sunum | Tek komutla regresyon, iki gerçek vaka, kontrollü deney grafiği ve açık sınırlılıklar |

## 3 · Uzman etiketi olmadan doğrulama

### v2.20 · Önce ölçüm kurallarını sabitle

- Veri gruplarını ayrı göster. Gerçek maçta yalnız gözlenen sonuç ve işaretleme sıklığı, kontrollü deneyde bilinen değişimin yakalanması ölçülür.
- Mevcut beş pilotun [kronolojik protokolü](../ProjectParts/OpenVolleyKDS/reports/protocol.md) korunur. Fark CUSUM toleransı, önsel ağırlık, alarm bütçesi, pencere ve göreli düşüş varsayımı raporlanır.
- Seçili maç D tarihinde ise karşılaştırma yalnız tarih < D. Saat bilinmediği için aynı günün tamamı dışarıda. Seçili ralliden sonraki skorlar KDS'yi değiştiremez. Tam arşiv görünümü ayrıca etiketlenir.
- Tekrar karşılaştırmasında maç başına iki geçerli payda gerekir. Eşitlik artış sayılmaz. Sıfır payda, eksik forma ve kapalı rotasyon ayrı nedenlerle görünür. Maçlar arasında forma numarası oyuncu kimliği olarak kullanılmaz.

### v2.21 · İki düzeyli test

1. Java'nın mevcut beş senaryosu tam akışı sınar. NORMAL rastgele maçtır, temiz negatif etiket sayılmaz.
2. Python testlerinde yalnız dedektörün kullandığı gözlem dizilerini oluştur. Orijinal DVW dosyalarına dokunma. Bunlar fiziksel maç kaydı olarak sunulmaz. Temel oranlar pilot eğitim kısmından veya önceden kaydedilmiş simülasyon ayarından gelir.
3. Her yöntem aynı rastgele sayı dizilerini görsün. Başlangıç tasarımı her koşulda 100 ortak seed, sabit performans kontrolü, ani düşüş, kademeli düşüş ve toparlanma. Örneğin side-out için %10, %25, %40 göreli düşüş. Hücumda sayı olasılığından hata olasılığına tanımlı miktar aktar. Olasılıkların toplamını ve geçerli aralığını doğrula. Ayar ve test seed'lerini ayır.
4. Önce alarm sıfırlama, set geçişi, arka arkaya iki olay ve eksik pencere davranışını sınamak için küçük elle doğrulanmış örnekler ekle. Aynı takım, set, özne ve olay aralığındaki ilk yeni alarmı bir kez eşleştir. Başlamadan açık alarmı yeni tespit sayma. Diğer alarmları ve kaçırılan olayları ayrıca say.
5. Raporla: kontrollü yakalama oranı, olay bazlı precision/recall/F1, değişimsiz koşulda 100 uygun gözlem başına alarm, medyan ve yüzde 90 gecikme, toparlanma süresi ve değerlendirilemeyen payda. Gecikmeyi hem ralli hem ilgili öznenin uygun fırsatı cinsinden ver. Sadece yakalananlarda gecikme raporlandığını yaz. Belirsizliği bağımsız koşu düzeyinde hesapla.
6. Gerçek veride Brier yalnız ikili sonuç olasılığını değerlendirir. Ayrı olarak alarm yoğunluğu, eşik duyarlılığı ve kanıt kapsamasını raporla. %10 kalibrasyon bütçesi yanlış alarm oranı değildir. Uzman etiketi olmadan saha hassasiyeti, saha F1'i veya öneri yararı açıklanmaz.

## 4 · Yeni analizler ve KDS

### v2.22 · Hangi bölgeye gelen servislerde hata artıyor?

Her B1–B9 için hata oranı = o bölgedeki doğrudan eşleşmiş hatalı manşet / aynı bölgedeki geçerli eşleşmiş manşet. Haritada üç seçenek sun: servis sayısı, eşleşmiş manşet sayısı ve hata oranı. Manşeti olmayan ace, servis hatası, eksik bölge ve tanımsız kodlar ayrıca gösterilsin. Koni bölge sayılmaz.

Nebraska tam arşiv kontrolü: B5'te 17/179, B6'da 12/256, B3'te 1/1. Son hücrede tek gözlem olduğu için yüzdeyi öne çıkarma. Başlangıçta 20 temasın altında sıralamayı kapat, pay/paydayı göster. 10, 20 ve 30 sınırlarının etkisini kaydet. Bunlar tasarım seçenekleri, bilimsel eşikler değil. Kodlanmış servis bölgesini kesin iniş noktası veya rakip niyeti olarak sunma.

### v2.23 · Geçmişte tekrar etmiş mi?

- Referansları ayır. Takım ile aynı maçtaki rakip, belirli rotasyon ile takımın diğer rotasyonları ve güncel takım ile kendi önceki maçları farklı sorulardır.
- İki sonuç göster. Toplam hatalar / toplam fırsatlar ve daha yüksek oran gözlenen maçlar / karşılaştırılabilir maçlar. Son beş maç ve tarih öncesi tüm geçmiş ayrı etiketlensin. Yetersiz tarihçede örnek sayısını belirt, kesin hüküm verme.
- Tam arşivde [Nebraska](../ProjectParts/OpenVolleyKDS/reports/v2-team-history.md) 76/1.310 manşet hatası, rakipler 69/1.638. Takım oranı 16/22 maçta daha yüksek. P5'te 22/234, diğerlerinde 54/1.076 ve 13/22. P5 pasör konumu, B5 saha bölgesidir. İki marjinal sonuç birlikte P5 × B5 zayıflığı kanıtlamaz.
- 14 Aralık maçını açınca geçmişte en fazla önceki 21 Nebraska maçı bulunur. 2 Kasım öncesi 11 maç vardır. 14 Eylül'deki iki kayıt birbirini geçmiş olarak kullanamaz.

### v2.24 · Öneriyi kanıta bağla

Öneri sırası önce devam eden seçili takım alarmı, sonra ilgili geçmiş ve rakip gözlemi. Yeni alarm, süren ihlal ve geçmişte kapanmış alarm rozetlerini ayır. Bugün paneldeki son alarmın hâlen aktif olduğu varsayılmasın. Aynı rallilerden gelen pas payı ve hücum payı iki bağımsız kanıt gibi sayılmasın.

Kart örneği, 2019 pilotu #66

> **02 numaranın hücum payı arttı.** Son 10 rallide takımın 7 hücumundan 5'ini kullandı. Önceki 10 rallide 5 hücumdan 1'ini kullanmıştı. P6'da iki hata, beş hücumda sıfır doğrulanmış blok kaybı var. Önce #65 ve #66'yı #58 ve #63 ile karşılaştırın. Beş deneme düşüşün nedenini belirlemeye yetmez.

Manşet ve servis geçmişi bu aşamada betimsel kanıt sağlar. Yeni alarm türü sayılmaz. Rotasyon bilgisi kapalıysa P5 tavsiyesi üretilmez. Simülasyonda olmayan temaslar ve geçmiş kayıtlar uydurulmaz.

## 5 · Kullanıcı arayüzü önerisi

**Hedef** Antrenör ilk bakışta sıradaki incelemeyi, öğrenci sunum sırasında aynı sonucun formülünü bulabilsin.

| Görünüm | Önce göster | Ayrıntı |
|---|---|---|
| Maç özeti | Takımım seçimi, skor, set, veri kaynağı ve KDS | Aktif alarm ve rakip gözlemi ayrı zaman damgalarıyla |
| Oyun analizi | Karşılama başarısı, hücum verimi, yük ve bölge haritası | P1–P6, filtre ve kaynak ralliler |
| Takım geçmişi | Takım, tarih kesiti, karşılaştırma türü, maç sayısı | Maç bazlı oran, tekrar ve hata düğmeleri |
| Ralli kanıtı | Ne değişti? Hangi temaslar? Ne incelenmeli? | Pas ve manşet sırası, ilişkili alarmlar, karşı kanıt |
| Yöntem ve deney | Testin hangi soruyu yanıtladığı | CUSUM, eşik, Brier, veri kapsamı, ham JSON |

- Kırmızı kendi riskimiz, yeşil rakip fırsatı. Metin ve simge de kullan. Yoğunluk haritasına ayrı tek renkli ölçek, örnek sayısı ve file yönü koy. Hacim ile riski aynı renk anlamına bağlama.
- “Side-out” önce “Servis karşılarken kazanılan sayı”, “residual” önce “Beklentiden fark” olarak açıklansın. 1/5 → 5/7 için +51,43 yüzde puan yaz. Payda yoksa çizgi ve neden göster.
- Masaüstünde iki sütun, telefonda önce öneri ve kaynak düğmeleri. Kullanıcı başka maç seçince eski alarmlar temizlensin. Seçili ralli ile maçın son skoru net ayrışsın.
- Kabul görevleri: #66'dan iki hatayı aç, Nebraska'da P5 ve B5 farkını göster, az gözlenen B3 için güvenilir yorum yapılamadığını bul. Klavye ve tarayıcı testleri gezinmeyi ölçer. Gerçek antrenör faydasını kanıtlamaz.

## 6 · Seçmeli genişleme ve final

**v2.27** [Rotasyon çalışması](../ProjectParts/OpenVolleyKDS/docs/bitirme-projesi/final-sunum-literatur.md) doğrultusunda servis kullanırken kazanılan / servis kullanılan ralli ile karşılarken kazanılan / karşılanan ralli ayrı hesaplanır. Maç galibi modeli kurulmaz. Şüpheli maçlarda iki faz da kapalı.

**v2.28** Hücum yoğunlaşması HHI = oyuncu paylarının kareleri toplamı. Bir oyuncunun tüm hücumları alması 1, beş oyuncunun eşit paylaşması 0,20. Kadro ve pencere boyutu farklıyken doğrudan kıyaslama. Dağılım değişimi taktik tercih olabilir. EWMA zaman kalırsa aynı kontrollü dizilerde mevcut yöntemlerle karşılaştırılır.

**v2.29** Kökten `bash ProjectParts/OpenVolleyKDS/acceptance.sh` çalıştır. Mevcut 45 Python testi, Java paketleme, beş HTTP senaryosu ve Chrome kabulüne yeni testleri ekle. Arşivsiz kurulumda beş pilot çalışmalı. Arşiv mevcutsa tarih, rotasyon ve bölge sayımlarını ayrıca doğrula. Sunum sırası kontrollü P4 → gerçek #66 → Nebraska geçmişi → deney sonuçları ve sınırlar. Eski raporları koru.

**Teslim sonrası** SRE, gözlemlenebilirlik, yük altyapısı, servis ve veritabanı değişimleri, uzman etiketleme, ilave veri arama ve yeniden eğitim ayrı kararlardır. Mevcut kapsamı bloke etmezler.
