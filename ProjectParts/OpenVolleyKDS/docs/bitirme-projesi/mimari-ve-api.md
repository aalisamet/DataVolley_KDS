# Ralli akışı, anomali tespiti ve KDS API tasarımı

Bu tasarım [veri doğrulamasındaki](datavolley-dogrulama.md) alanlara dayanır. Bütün endpoint'ler bu projeye aittir.

## Üç bileşen, iki servis

```mermaid
flowchart LR
    S["Simülatör veya DVW yeniden oynatma adaptörü"]
    A["Anomali servisi"]
    K["KDS modülü"]
    U["Demo ekranı"]
    A -->|"Sıralı ralli sayfalarını çeker"| S
    A -->|"Alarm ve ilgili ralli bağlamı"| K
    K -->|"Öneri ve gerekçe"| U
    A -->|"Skor, metrikler ve alarmlar"| U
```

**Öneri:** Simülatör ve analiz uygulaması iki ayrı süreç olsun. Analiz uygulaması anomali tespiti ve KDS'yi ayrı modüller olarak çalıştırsın. Bir anomali açıldığında analiz servisi, KDS'ye aynı rallinin bağlamını ve tetikleyici metrikleri iletir. İlk demoda KDS bir öneri ve gerekçe üretebilir. Kural seti büyürse modül ileride ayrı servis olarak çıkarılabilir.

Simülatör bir maç durumu tutar. Seed ile yeniden üretilebilir temel akışın üstüne olasılıkları kontrollü değiştiren senaryolar ekler. Örneğin servis karşılarken bir rotasyonda art arda kayıplar üretir ve beklenen alarmı test verisinde işaretler. Dedektör bu etiketi almaz. Skor, ralli kazananı, servis sırası ve ralli başı rotasyon aynı durumdan türetilir. Her maç için ralli sırası yeniden üretilebilir, sunuluş temposu bağımsızdır. Daha sonra gerçek `.dvw` yeniden oynatma adaptörü aynı sözleşmeyi kullanabilir.

## Endpoint'ler

| Sahip              | İstek                                                           | Başarılı cevap                                                                                                                                                  |
| ------------------ | --------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Veri kaynağı       | `POST /v1/simulations`                                          | `201`, `Location: /v1/matches/{matchId}` ve oluşturulan maç. Gövde `scenario`, `seed`, `intervalMs` ve seçilen `rulesetId`.                                     |
| Veri kaynağı       | `GET /v1/matches/{matchId}`                                     | `200`. Maç kimliği, kaynak türü, takımlar ve kadrolar, kombinasyon sözlüğü, scout profili ve durum.                                                             |
| Veri kaynağı       | `GET /v1/matches/{matchId}/rallies?after=0&limit=50`            | `200`. `items`, `nextAfter`, `status`. İlk okuma `after=0`.                                                                                                     |
| Analiz             | `PUT /v1/analysis/matches/{matchId}`                            | İlk kayıt `201`, aynı ayarla tekrar `200`. Gövde `detectorConfigId`. Kayıt, yapılandırılmış veri kaynağından polling başlatır. Farklı ayarla aynı kimlik `409`. |
| Analiz             | `GET /v1/analysis/matches/{matchId}`                            | `200`. `status`, `lastProcessedSequence`, son skor ve her dedektör için `WARMING_UP`, `READY` veya `UNAVAILABLE` ile gerekçe.                                   |
| Analiz             | `GET /v1/analysis/matches/{matchId}/anomalies?after=0&limit=50` | `200`. `items` ve `nextAfter`. Bu cursor alarm akışına aittir.                                                                                                  |
| Analiz, KDS sonucu | `GET /v1/analysis/anomalies/{anomalyId}/recommendation`         | `200` öneri, `202` işlem bekliyor. Bilinmeyen kimlik `404`.                                                                                                     |

Geçersiz JSON veya cursor `400`, desteklenmeyen senaryo ya da konfigürasyon `422`, bilinmeyen maç `404`. Liste sınırı 1–200. Boş sayfa `items: []` döndürür ve cursor aynı kalır. Kaynak durumu `RUNNING` veya `FINISHED`. `FINISHED` görülürse sayfalar boşalana kadar okunur.

### Simülasyon oluşturma

```json
{
  "scenario": "ROTATION_SIDEOUT_SLUMP",
  "seed": 42,
  "intervalMs": 750,
  "rulesetId": "INDOOR_DEMO_V1"
}
```

```json
{
  "schemaVersion": 1,
  "matchId": "sim-42-01",
  "source": "SIMULATOR",
  "status": "RUNNING",
  "rulesetId": "INDOOR_DEMO_V1",
  "scoutingProfile": "DATAVOLLEY_DEFAULT",
  "teams": {
    "HOME": {"name": "Ev Takımı", "roster": [{"playerId": "h4", "number": 4, "role": "OUTSIDE_HITTER"}, {"playerId": "h1", "number": 1, "role": "SETTER"}]},
    "AWAY": {"name": "Konuk Takım", "roster": [{"playerId": "a9", "number": 9, "role": "OUTSIDE_HITTER"}, {"playerId": "a2", "number": 2, "role": "MIDDLE_BLOCKER"}]}
  },
  "attackCombinations": {"V5": {"description": "Bu senaryoda 4 numara yüksek top"}}
}
```

Bu kadro örneği kısa gösterimdir. Çalışan simülasyon tam kadroyu döndürür.

### Ralli sayfası

Örnek istek `GET /v1/matches/sim-42-01/rallies?after=96&limit=1`. Bu rallide konuk takım servis atıyor, ev takımının hücumu rakip blokla bitiyor.

```json
{
  "items": [
    {
      "schemaVersion": 1,
      "source": "SIMULATOR",
      "matchId": "sim-42-01",
      "rallyId": "sim-42-01:97",
      "sequence": 97,
      "setNumber": 3,
      "rallyNumberInSet": 42,
      "scoreBefore": {"HOME": 21, "AWAY": 20},
      "scoreAfter": {"HOME": 21, "AWAY": 21},
      "servingTeam": "AWAY",
      "winnerTeam": "AWAY",
      "setterPositionBefore": {"HOME": 4, "AWAY": 2},
      "startedAt": null,
      "endedAt": null,
      "touches": [
        {"index": 1, "team": "AWAY", "playerId": "a9", "skill": "SERVE", "skillType": "JUMP_SERVE", "evaluationCode": "+"},
        {"index": 2, "team": "HOME", "playerId": "h4", "skill": "RECEPTION", "evaluationCode": "-"},
        {"index": 3, "team": "HOME", "playerId": "h1", "skill": "SET", "evaluationCode": "+"},
        {"index": 4, "team": "HOME", "playerId": "h4", "skill": "ATTACK", "evaluationCode": "/", "skillSubtype": "TIP", "attackCode": "V5", "precedingSetIndex": 3},
        {"index": 5, "team": "AWAY", "playerId": "a2", "skill": "BLOCK", "evaluationCode": "#"}
      ]
    }
  ],
  "nextAfter": 97,
  "status": "RUNNING"
}
```

`sequence` maç boyunca 1'den başlar ve set geçişinde devam eder. `rallyNumberInSet` set içinde sıfırlanır ve 1'den başlar. Sayım puanla biten rallileri kapsar. Tamamlanmamış veya tekrar kararı verilmiş ralliler MVP ralli akışına girmez. `scoreBefore`, `scoreAfter`, servis ve galip koşulları arasında tutarlılık kontrol edilir. Sonraki rallide servis hakkı önceki galibe aittir, set başlangıcı ayrı kuralla belirlenir.

`source` ilk sürümde `SIMULATOR`, dosya adaptöründe `DVW_REPLAY`. `skillType`, `skillSubtype`, `attackCode`, `setterCall`, `precedingSetIndex`, `zones`, `numBlockers`, `rawCode`, `lineupBefore` ve zaman referansları mevcutsa eklenir, yoksa boş bırakılır. `precedingSetIndex` aynı rallide, aynı takım ve hücuma bağlanabilen pası göstermelidir. `lineupBefore` geldiğinde her takım için saha pozisyonundan oyuncu kimliğine eşlemedir. KDS daha kapsamlı kadro kararları uyguladığında servis sırasına ek olarak ralli öncesi mola, değişiklik ve libero olayları sıralı olarak aktarılmalıdır.

### Alarm ve KDS önerisi

```json
{
  "items": [
    {
      "schemaVersion": 1,
      "anomalyId": "sim-42-01:demo-v1:97:ROTATIONAL_BOTTLENECK:HOME:P4",
      "sequence": 3,
      "matchId": "sim-42-01",
      "rallyId": "sim-42-01:97",
      "rallySequence": 97,
      "detectorConfigId": "demo-v1",
      "source": "SIMULATOR",
      "type": "ROTATIONAL_BOTTLENECK",
      "subject": {"team": "HOME", "rotation": "P4"},
      "evidence": {
        "previousCusum": 2.5,
        "cusum": 3.0,
        "threshold": 2.5,
        "targetSideoutRate": 0.65,
        "slack": 0.15,
        "sideoutWon": false
      },
      "context": {"setNumber": 3, "scoreAfter": {"HOME": 21, "AWAY": 21}}
    }
  ],
  "nextAfter": 3
}
```

```json
{
  "anomalyId": "sim-42-01:demo-v1:97:ROTATIONAL_BOTTLENECK:HOME:P4",
  "rallySequence": 97,
  "ruleVersion": "demo-kds-v1",
  "status": "SUGGESTED",
  "action": "REVIEW_SIDEOUT_PLAN",
  "reason": "P4 rotasyonunda servis karşılama performansı hedefin altında. Karşılama ve ilk hücum düzenini gözden geçir."
}
```

Örnek CUSUM değeri, demoda seçilen hedef ve toleransla oluşabilecek bir model durumudur. Birim test önceki değeri açıkça kurar. Uçtan uca testte birikim önceki rallilerden gelmelidir. Öneri, alarm anındaki bağlama bağlıdır. KDS için tam karar verisi eksikse `status: INSUFFICIENT_CONTEXT`, `action: null` ve gerekçe döner. İlk prototipte öneriler antrenöre gösterilir.

## Dedektörlerin ilk sürüm davranışı

Aşağıdaki değerler demo konfigürasyonudur. Gerçek maç eşikleri antrenman ve doğrulama maçları ayrılarak kalibre edilmeli.

| Tip | Uygulama |
|---|---|
| `WORKLOAD_OVERLOAD` | Son 5 tamamlanmış ralli içinde oyuncunun kayıtlı temas ve sıçrama gerektirebilen aksiyonlarını say. Yük = temas + 1.5 × vekil aksiyon. Aynı tanımla hazırlanmış, mevcut pencereyi içermeyen oyuncu referansından Z hesapla. Örnek eşik > 2. |
| `EFFICIENCY_COLLAPSE` | Son 5 rallideki oyuncu hücumlarına `(kill-error-blocked)/attempts` uygula. Demo eşiği ≤ −0.40 ve pencere içinde en az 5 hücum. ePV-EWMA kolu model ve kalibrasyon sağlanınca açılır. |
| `SETTER_PREDICTABILITY` | Pasörün son 10 geçerli pas–hücum eşleşmesini, dosya sözlüğündeki gerçek kombinasyonlar üzerinden say. Örnek eşik < 1 bit. Örnek sayısını ve son gözlemler içindeki eşleşme kapsamını kanıta ekle. |
| `ROTATIONAL_BOTTLENECK` | Takım ve ralli başı rotasyon için ayrı durum. Yalnız karşılanan servislerde `C = max(0, C + target - won - slack)`. Demo hedef 0.65, tolerans 0.15, eşik > 2.5. Set geçişinde durum sıfırlanır. |
| `INDIRECT_FATIGUE_DRIFT` | İlk sürümde `UNAVAILABLE`. Plase ve bloklanma oranları mevcutsa ekranda gözlem metriği olarak sunulabilir. Isolation Forest için özellik sürümü, yeterli referans veri, model ve eşik gerekir. |

Beş ralli dolmadan pencere detektörleri `WARMING_UP`. Sıfır payda, düşük kapsama ve eksik referans verisi gerekçeyle raporlanır. Analiz servisi alarmı eşik ilk aşıldığında açar. Aynı dedektör ve özne için koşul sürdükçe tek alarm açık kalır. Yeniden tetiklenme için ölçümün normal aralığa dönmesi gerekir. Model, konfigürasyon ve hesaplanan kanıt alarm kimliğiyle izlenebilir.

## Akışın dayanıklılığı ve uygulama sırası

- Simülatör mevcut ralli listesini saklar. GET yalnız okur. Analiz artan sırada tüketir. Ralli kimliği tekrar gelirse yeniden metrik güncellemez. Cursor ancak ralli, dedektör durumu ve alarm kayıtları birlikte yazılabilince ilerler. KDS işi gerekiyorsa aynı işlemde alarm kimliğiyle kaydedilir ve tekrar denemede aynı öneri kimliğini kullanır.
- İlk sürümde dosya tabanlı SQLite ve zamanlayıcılı HTTP polling yeterli. Eksik sequence görülürse sonraki kayıt işlenmez. Geçici hatalar önceki cursor'dan yeniden denenir. Gerçek dosyanın düzeltilmiş sürümü yeni replay kimliğiyle işlenir.
- Önce normal ve rotasyon kaybı senaryoları için simülatör, sonra analiz ve alarm API'si, sonra KDS öneri modülü. Alternatif senaryolar aksiyon artışı, hücum verimliliği düşüşü ve dar kombinasyon dağılımı üretir. Sentetik test algoritmanın tetiklenmesini doğrular. Gerçek maç kalibrasyonu ayrı bir aşamadır.
- Kabul testi aynı seed ile aynı ralli dizisini, tekrar okuma ve yeniden başlatmada tek alarmı, servis atan takım için CUSUM'un güncellenmemesini, eksik alt türün boş kalmasını ve bir alarm için önerinin API'den alınmasını kapsar. Gerçek `.dvw` adaptörü eklenince örnek dosyadaki skor ve ralli sayısı kaynakla karşılaştırılır.
