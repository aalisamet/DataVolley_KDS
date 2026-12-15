# Tam maç senaryoları ve anomali kabulü

Seed 42, varsayılan takımlar ve 1 ms yayın aralığı kullanıldı. HTTP istemcisi tüm maçları küçük sayfalarla okudu ve skor, servis, bitiş, sıra ve tekrar okuma kontrollerinden geçirdi.

| Senaryo | Ralli | Rotasyon alarmı | Hücum alarmı | Kontrollü sonuç |
|---|---:|---:|---:|---|
| ROTATION_SIDEOUT_SLUMP | 181 | 2 | 3 | HOME P4, ralli 6, CUSUM 3 |
| P2_SIDEOUT_SLUMP | 176 | 1 | 1 | HOME P2, ralli 6, CUSUM 3 |
| P4_RECOVERY | 188 | 0 | 1 | İlk 5 kayıpta 2,5, sonraki galibiyette 2,0. İlk altı rallide rotasyon alarmı yok |
| ATTACK_EFFICIENCY_SLUMP | 181 | 3 | 4 | MAVI-2, ralli 5, 5 bloklanma / 5 deneme, verim −1 |
| NORMAL | 177 | 2 | 2 | Zorunlu olay yok, rastgele dizide demo eşikleri aşıldı |

Normal maçta alarm çıkması, rastgele oyunun eşikleri aşabildiğini gösterir. Normal senaryo etiketli negatif kontrol değildir. Bu sayılar gerçek maç duyarlılığı, kesinliği veya yanlış alarm oranı için ölçüm sayılmaz. Birim testlerinde hücum eşiğinde −0,40 eşitliği, CUSUM eşiğinde 2,50 eşitliği, tekrar okuma, sıra boşluğu ve set sıfırlaması doğrulandı.

Ayrı izleme uygulaması P2 maçının 176 rallisini analiz sonuçlarıyla birleştirdi. HTTP arayüzü ralli ve alarm kanıtlarını döndürdü. Saha grafiği kombinasyon kodlarıyla tanımlanmış sentetik hücum çıkış bölgelerinin sayımını gösterir.
