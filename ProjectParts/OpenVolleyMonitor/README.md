# OpenVolleyMonitor

Yerel maç izleme uygulaması. Python standart kütüphanesiyle çalışır. Simülatörde oluşturduğu maçların rallilerini cursor ile çeker. OpenVolleyKDS analiz kodunu kullanarak yeni alarmları ve eşik üstünde kalan rallileri gösterir.

Simülatör için önce komşu OpenVolleyKDS klasöründe Java uygulamasını 8080 portunda başlatın. Ardından bu klasörde:

```sh
python3 server.py
```

Tarayıcıda <http://127.0.0.1:8090> açın. Senaryoyu seçin, ralli satırına tıklayarak ham olay ve hesaplanan kanıtı inceleyin. Farklı portlar için `--port` ve `--simulator` parametreleri var. Maç oturumları süreç belleğindedir.

Isı haritası sentetik V5, X1 ve V6 kombinasyonlarını 4, 3 ve 2 numaralı hücum çıkış bölgelerine eşler. Simülatör topun iniş koordinatını üretmediği için bu ekran iniş ısı haritası göstermez.

## Gerçek maçı izleme

Python sunucusu beş izinli kaydı yerelden oynatır. Bu modda Java süreci gerekmez. OpenVolleyMonitor klasöründe ilk kurulum ve kontrol için aşağıdaki komutları çalıştırın.

```sh
python3 prepare_matches.py
python3 -m unittest test_replay
python3 server.py
```

Örnekler sabit kaynaklardan indirilir ve SHA-256 ile doğrulanır. Varsayılan konum `~/.local/share/openvolley/dvw`. Yerel kopyalar varsa `python3 prepare_matches.py --from-dir /tmp/openvolley-dvw` kullanılabilir. Sunucuda farklı kaynak dizini için `--dvw-dir`, testte `DVW_DIR` kullanılır.

Tarayıcıda http://127.0.0.1:8090 üzerinden DataVolley kaynağını, maçı ve aralığı seçin. Oynatma zamanları ayarlanabilir. Sentetik bölge grafiği bu modda gizlenir. Eksik servis veya rotasyonda puan korunur. Her başlatma ayrı bir bellek oturumu açar. Sunucu kapanınca geçmiş silinir.

- GET /dvw-matches izinli beş tarih, takım adları ve varsa doğrulama hatasını verir.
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

## v2.16 · Tek tıkla örnek inceleme

Açılışta **66. ralliyi incele** düğmesi 2019 maçını öğrenilmiş fark modeliyle oynatıp HOME 02 değerlendirmesini seçer. Skor maçın sonunu, seçili ralli kartı 66. ralliyi gösterir. Hücum payları ve blok kaybı gerçek yanıttan hesaplanır. **Kanıtlara git** ile ayrıntılara ulaşılır. Simülatörde aynı kart kontrollü eşik ölçümlerini gösterir.
