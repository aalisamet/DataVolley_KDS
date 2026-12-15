# OV-02 · Kaynak olayını doğrulama

KDS kökünde `python3 analysis/check_mapping.py /tmp/openvolley-dvw` ile beş dosyayı denetle. Bu çevrimdışı kontrol izleyicinin HTTP sözleşmesini değiştirmez.

| DVW kaydı | Eşleme ve sınır |
|---|---|
| Dosya içeriği | SHA-256 matchId, sıra eklenince rallyId. Düzenlenmiş dosya ayrı sürüm sayılır. |
| * ve a | HOME ve AWAY. Oyuncu anahtarı maç özeti, takım ve iki haneli forma. Kadro doğrulanmazsa kimlik boş, hücum karşılaştırmasında uyuşmazlık hatası. |
| p ve set sonu | sequence maçta artar, rallyNumberInSet ve skor sette sıfırlanır. winnerTeam ile artan skor her puanda kaynakla, set ve maç özetiyle ayrıca karşılaştırılır. |
| S | Servis tarafı ve servis satırındaki 10–11. alanlar setterPositionBefore. Belirsiz servis veya bilinmeyen alıcı rotasyonu yalnız side-out hesabından çıkar. |
| S/R/E/A/B/D/F | Sırayla servis, manşet, pas, hücum, blok, savunma ve serbest top. Altıncı karakter ham değerlendirmedir. Hücum dışı kodlara hücum ağırlığı verilmez. |

2012 ilk puanında Java ile ortak alanlar sequence=1, setNumber=1, servingTeam=AWAY, winnerTeam=AWAY, scoreBefore=0–0, scoreAfter=0–1, setterPositionBefore HOME=2 ve AWAY=1. Kaynak DATAVOLLEY. Diziliş, kesin zaman ve pas bağlantısı üretilmez.

Beş maçta sırasıyla 118, 127, 213, 193 ve 177 puan ile 419, 739, 1219, 1124 ve 587 kodlu temas eşlendi. 2012/95 ve 2015/33 için servis sorunu [envanterde](quality.md) kayıtlı. Hücum sırası ve kodları okuyucu ile karşılaştırılır. Regresyon için train_attack.py çıktısını [önceki deneyle](attack_model_results.json) ve üretilen modeli attack_model_v1.json ile byte düzeyinde karşılaştır.
