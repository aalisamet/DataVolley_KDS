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
