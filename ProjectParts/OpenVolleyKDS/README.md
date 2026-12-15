# OpenVolleyKDS maç simülatörü

Java 25 ve Maven gerekir. API yerel demo için çalışır.

```sh
mvn package
java -jar target/openvolley-kds-0.1.0.jar --server.address=127.0.0.1
```

## Maç oluşturma ve okuma

```sh
curl -i -X POST http://localhost:8080/v1/simulations \
  -H 'Content-Type: application/json' \
  -d '{"scenario":"ROTATION_SIDEOUT_SLUMP","seed":42,"intervalMs":100,"rulesetId":"INDOOR_DEMO_V1","homeTeamId":"MAVI","awayTeamId":"YESIL"}'
```

Yanıttaki `matchId` değerini aşağıdaki adreslerde kullan. Maç isteği `teams`, `attackCombinations`, `scoutingProfile`, `source` ve `status` döndürür.

```sh
curl http://localhost:8080/v1/matches/MAC_KIMLIGI
curl 'http://localhost:8080/v1/matches/MAC_KIMLIGI/rallies?after=0&limit=50'
```

Ralli yanıtı `items`, `nextAfter` ve `status` taşır. Her olayın kimliği, maç geneli ve set içi sırası, önceki ve sonraki skor, servis atan taraf, kazanan taraf, ralli başı diziliş ve indeksli temasları vardır. Pas–hücum bağı `precedingSetIndex` ile kurulur. Başlangıç ve bitiş zamanları mevcut olmadığı için `null` döner.

1. İlk isteği `after=0` ile gönder.
2. Olayları artan sırada işle. Başarıyla işlenen son `sequence` değerini sonraki `after` olarak sakla.
3. Boş ve RUNNING sayfada bekle ve tekrar dene. FINISHED sayfada kalan olayları tüket, FINISHED ve boş sayfada dur.
4. Aynı `after` ile yeniden okunan olayları `rallyId` üzerinden tekilleştir.

[Veri ve mimari sınırları](requirements.md) · [İlerleme](progression.md)

## Python analizi ve yerel izleme

[Analiz ve test komutları](analysis/README.md). Varsayılan simülatör portu 8080. Komşu `OpenVolleyMonitor` klasöründe `python3 server.py` ile izleme uygulaması 8090 portunda açılır. [Tam maç test sonuçları](reports/anomali-kabul.md).
