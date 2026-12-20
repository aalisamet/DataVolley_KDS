# OpenVolleyMonitor

Yerel maç izleme uygulaması. Python standart kütüphanesiyle çalışır. Simülatörde oluşturduğu maçların rallilerini cursor ile çeker. OpenVolleyKDS analiz kodunu kullanarak yeni alarmları ve eşik üstünde kalan rallileri gösterir.

Simülatör için önce komşu OpenVolleyKDS klasöründe Java uygulamasını 8080 portunda başlatın. Ardından bu klasörde:

```sh
python3 server.py
```

Tarayıcıda <http://127.0.0.1:8090> açın. Senaryoyu seçin, ralli satırına tıklayarak ham olay ve hesaplanan kanıtı inceleyin. Farklı portlar için `--port` ve `--simulator` parametreleri var. Maç oturumları süreç belleğindedir.

Isı haritası sentetik V5, X1 ve V6 kombinasyonlarını 4, 3 ve 2 numaralı hücum çıkış bölgelerine eşler. Simülatör topun iniş koordinatını üretmediği için bu ekran iniş ısı haritası göstermez.

## Gerçek maçı izleme

Python sunucusu beş pilotu ve kurulu araştırma arşivini yerelden oynatır. Bu modda Java süreci gerekmez. OpenVolleyMonitor klasöründe ilk kurulum ve kontrol için aşağıdaki komutları çalıştırın.

```sh
python3 prepare_matches.py
python3 -m unittest test_replay
python3 server.py
```

Örnekler sabit kaynaklardan indirilir ve SHA-256 ile doğrulanır. Varsayılan konum `~/.local/share/openvolley/dvw`. Yerel kopyalar varsa `python3 prepare_matches.py --from-dir /tmp/openvolley-dvw` kullanılabilir. Sunucuda farklı kaynak dizini için `--dvw-dir`, testte `DVW_DIR` kullanılır.

Tarayıcıda http://127.0.0.1:8090 üzerinden DataVolley kaynağını, maçı ve aralığı seçin. Oynatma zamanları ayarlanabilir. Sentetik bölge grafiği bu modda gizlenir. Eksik servis veya rotasyonda puan korunur. Her başlatma ayrı bir bellek oturumu açar. Sunucu kapanınca geçmiş silinir.

- GET /dvw-matches pilot ve yüklü arşiv kimlikleri, takım adları ve varsa doğrulama hatasını verir.
- POST /matches örneği `{"source":"DATAVOLLEY","pilotId":"2012-12-28","intervalMs":160}`. Serbest dosya yolu kabul edilmez. Yanıttaki matchId oynatma oturumudur. Rallideki matchId kaynak dosyanın özetidir.
- GET /matches/{matchId}?after=0 mevcut geçmişi ve yeni olayları döndürür. nextAfter ile devam edilir. Son boş sayfada FINISHED görülür.

## OV-07 · Model seçimi

POST /matches isteğinde isteğe bağlı model alanı demo (5 ralli), fixed (10 ralli), learned (10 ralli ve fark CUSUM) veya likelihood (10 ralli ve olabilirlik CUSUM) değerini alır. Varsayılan demo korunur. Gerçek maçlarda sabit yöntemler −0,40 kullanır. İki öğrenilmiş seçenekte oyuncunun pencere öncesi hücum geçmişi ve kalibre edilmiş sapma eşiği kullanılır. Minimum beş hücum gerekir.

2019 testinde 2012 ve 2015 eğitime, 2018 kalibrasyona girer. 2020 testinde 2018 eğitime eklenir ve 2019 kalibrasyon olur. Önceki kayıtların tamamı doğrulanmalıdır. Yanıttaki model alanı v1 yöntemini, pencereyi, deneme sınırını ve varsa kalibrasyon tarihini taşır. Java değişmedi.

## OV-10 · Karar desteği

Alarm geçmişindeki düğme veya ralli numarası aynı kanıt alanını açar. Rotasyon kayıp listesi aynı set, takım ve rotasyonda CUSUM son kez sıfırdan başladığından beri kaybedilen gözlemleri gösterir. Hücum bölümü pencereyi, sayımları, verimi ve öğrenilmiş seçenekte beklenen verim ile sapmayı gösterir. Devam eden ihlal yeni alarm sayılmaz. Verisi yetersiz pencereler ayrıca belirtilir. Öneriler antrenörün inceleyeceği rallileri gösterir. Nedensel oyuncu kusuru ve otomatik değişiklik kararı üretilmez.

## OV-11 · Bölge ve yön konileri

[OpenVolley alan açıklaması](https://raw.githubusercontent.com/openvolley/datavolley/master/R/read_dv.R) ile uyumlu olarak 3MATCH profilinde Z hücum bölgelerini, C yön konilerini belirtir. 3SCOUT kodunda on birinci karakter doluysa servis için endZone, hücum için profile göre endZone veya endCone üretilir. Ekran iki takımın o ana dek işlenen temaslarını beceri bazında sayar. Gerçek varış bölgesi kodu fiziksel iniş ölçümü sayılmaz.

2015 maçında 127/128 servis ve 191/210 hücum bölgesi var. 2019 maçında 193/193 servis bölgesi ve 242/254 hücum konisi var. Diğer üç kayıtta harita gizlenir. [Envanterdeki](../OpenVolleyKDS/reports/quality.md) 433 dolu hücum bitiş alanının yalnızca 191’i bölgedir. Sentetik harita altı çıkış bölgesini korur.

## v2.15 · Gerçek maç bağlamı

[İki demo ve kurallar](../../Reports/V2-Rapor.md) · [Kabul kanıtı](../../ProjectParts/OpenVolleyKDS/reports/v2-validation.md)

DataVolley modunda HOME 02 için 2019 maçının 66. rallisini açın. Yük, rotasyon, ortak ralliler ve koşullu temaslar Python izleyicisindeki `context.subjects` alanında bulunur. Pas için %80 eşleşme başlangıç varsayımıdır. Yük tek başına alarm üretmez. Java sözleşmesi korunur. Beş dosyalık pilot dışında yeni eğitim yapılmadı. Çok değişkenli model ve uzman değerlendirmesi açıktır.

## v2.17 · Antrenör paneli

2019 kaydı hazırsa açılışta öğrenilmiş fark modeliyle maç oynatılır ve 66. ralli seçilir. Üstte maçın son skoru, grafikte seçili set ve ralli görünür. **Maç seç** menüsünde kaynak, maç, yöntem ve hız değiştirilebilir. Java yalnız simülasyon için gerekir.

| Kontrol | Kapsam |
|---|---|
| Takımım | Ev sahibi veya konuk. Kırmızı kendi hatalarını ve risklerini, yeşil rakibin hatalarını ve olası fırsatları gösterir. |
| Antrenör önerileri | Her tarafta seçilen alarm, yoksa o takımın son alarmı yer alır. İki kart farklı rallilere ait olabilir. Rakip önerisi alarm türünü yorumlayan bir inceleme kuralıdır. |
| Maç metrikleri | Ralli sayısı iki takımı kapsar. Side-out ve net hücum verimi seçili takımın maç toplamıdır. Tekrar eden ihlal yeni alarm sayılmaz. |
| Set içi skor | Seti ve kaydırıcıyı seçip skor düğmesiyle ralli kanıtını açın. Mor çizgi takımınızı, turuncu çizgi rakibi gösterir. Skor sırası ev sahibi ve konuktur. |
| Isı haritası | Maç boyunca seçilen tarafın yaptığı servis veya hücumun kodlanmış varış bölgesi. Ton koyulaştıkça sayı artar. En koyu ton seçimin en yüksek frekansıdır. 2019'da 193 servis bölgesi ve 242 hücum yön konisi bulunur. Koni ayrı gösterilir. Simülasyonda yalnız tahmini hücum çıkışı kullanılır. |
| Performans | Takım karşılaştırması, altı rotasyonda kazanılan karşılama fırsatları ve forma bazında hücum dağılımı. Blokta kalan hücum kodu ile ralli detayındaki doğrulanmış blok eşleşmesi ayrı ölçülür. |
| Ralli analizi | Aynı sette ilgili oyuncu veya rotasyonun o ana kadarki son 16 uygun ölçümü gösterilir. Kesikli çizgi alarm sınırıdır. Çubuklar kaynak rallilere gider. Pas, manşet, servis ve blok kanıtı veri kapsamına bağlıdır. |
| Yöntem | Aktif model ve pencere bilgisi ile sabit pilot sonuçları ayrıdır. Uzman değerlendirmesi henüz yapılmadı. |

Kabul için proje kökünde `bash ProjectParts/OpenVolleyKDS/acceptance.sh` çalıştırın. Chrome testi takım değişimi, bölge toplamı, skor seçimi, 66. ralli ve simülasyona geçişi denetler.

## v2.18 · Araştırma arşivi

**Takım geçmişi** arşivi maçtan bağımsız inceler. Takım ve beceri seçin. Manşette belirli bir rotasyon seçerseniz karşılaştırma aynı takımın diğer rotasyonlarıyla yapılır. Maç satırındaki numaralar hata rallisini açar. **Maç seç → DataVolley** altında takım filtresi de vardır. Arşiv sabit veya demo modeliyle oynatılır. Yedi maçta rotasyon geçişi şüpheli olduğundan rotasyon analizi devre dışıdır.

[İki arşivin kaynakları](../OpenVolleyKDS/reports/v2-dvw-research.md) yerel olarak elinizdeyse aşağıdaki komutla yükleyin. Kaynak klasörü içinde markov-volleyball ve R_workshop_2022 alt klasörleri beklenir. Dosya adlarını değiştirmeyin.

```sh
python3 prepare_archive.py --from-dir /yerel/kaynaklar
python3 server.py
```

İçe aktarıcı yalnız sabit SHA-256 ile eşleşen 189 kaydı kullanıcı veri dizinine kopyalar. Ham dosyaları Git'e eklemeyin. Yeni arşiv olmadan beş pilot kullanılabilir. [Nebraska incelemesi](../OpenVolleyKDS/reports/v2-team-history.md) örnek hesapları ve sınırlılıkları içerir.

## v2.29 · Ekranı doğrulama

Kök dizinde `bash ProjectParts/OpenVolleyKDS/acceptance.sh` beş pilotla çalışır. İsteğe bağlı arşiv varsa Nebraska sayımlarını da denetler. Yöntem bölümündeki grafik sabit deney raporundan gelir. Maç veya takım seçimi bu grafiği değiştirmez.

Ek yerleşim testi için 189 maçlık yerel arşivle izleyiciyi açın. Playwright ve Chrome bulunan ortamda bu klasörde `node check_layout.cjs http://127.0.0.1:8090` çalıştırın. CHROME değişkeni tarayıcı yolunu belirler. Test 390 ve 1366 pikselde klavyeyle pilot, takım, bölge ve arşiv maçına geçer.

## v2.32 · Takım ve oyuncu seçimi

Sunucuyu güncel kodla çalıştırın. İlk açılışta #66 örneği korunur. **Maç seç → DataVolley → Takımım** altında seçim yapın. Karşılaşmalar otomatik süzülür. Maç açmadan **Takımın oyuncularını incele** ile kadroya geçebilirsiniz. Tüm maçlar seçeneği listenin sonunda kalır. **Simülasyon** seçeneğinde Mavi, Kırmızı ve Yeşil arasından farklı iki takım kullanılır. Java çalışıyor olmalıdır.

**Takım geçmişi → Bu takımın oyuncuları** takım ve tarih sınırını aktarır. Oyuncu Merkezi maç öncesi inceleme için bitmiş maçları kullanır. Tarih boşsa tüm kayıtlar dahil olur. Ralli düğmesi kaynak maçı açar. Ekranda oyuncu kodu ve ad eşleşmesi aynı takım içinde aranır. Kadro bilgileri yerel tarayıcıya iletildiği için sunucuyu yalnız localhost üzerinde kullanın. Tek maçta değişim hesaplanmaz. Sıfır deneme çizgiyle gösterilir.
