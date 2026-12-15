# OV-09 · Manşet sonrası pilot

[Deney çıktısı](reception.json) · [Maç ayrımı](protocol.md)

KDS kökünde `python3 analysis/reception.py ~/.local/share/openvolley/dvw` çalıştırılır. Tahmin anı manşetten sonraki temasın başladığı andır. Bu temasın türü, kodu ve sonrasındaki bilgiler kullanılmaz. Bu yüzden sonuç ralli başındaki tahminle doğrudan kıyaslanamaz.

Beş sabit 3SCOUT profilinde ilk iki temas rakip servisi ve alıcı takımın R kaydı olmalı. Ace, servis hatası, manşet hatası ve devamı kaydedilmeyen diziler bağlama girmez. #, +, !, − ve / ayrı kategorilerdir. Anlamların farklı scoutlar arasında birebir örtüştüğü varsayımı sınanamadı. Her rotasyon ve kod çiftinde p = (kazanım + 20 × rotasyon olasılığı) / (gözlem + 20). Önceki turlarla aynı 20 ağırlığı küçük grupların etkisini sınırlar.

| Test | Ortak ralli | Bağlam yok / eğitimde görülmeyen | Brier rotasyon → manşet | Alarm rotasyon → manşet |
|---|---:|---:|---:|---:|
| 2019 | 147 | 46 / 1 | 0,25143 → 0,25586 | 7 → 9 |
| 2020 | 140 | 37 / 0 | 0,24509 → 0,24828 | 7 → 6 |

Tam akış olasılığında bağlam yoksa veya eğitimde görülmediyse rotasyon oranına dönülür. Eşleştirilmiş karşılaştırmada iki CUSUM da yalnız ortak alt kümede güncellenir ve kalibrasyon maçında ayrı %10 bütçesi kullanır. Her iki maçta da Brier arttı. Manşet seçeneği çevrimdışı deney olarak kaldı. Bu sonuç manşetin spordaki önemini ölçmez.
