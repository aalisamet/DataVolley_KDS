# OpenVolley v2.29 · Final teslimi

[Sunum](V2-Final.html) · [Üç görevli taslak](V2-Prototip.html) · [İzleyici kurulumu](../ProjectParts/OpenVolleyMonitor/README.md) · [Tüm sonuçlar](../ProjectParts/OpenVolleyKDS/reports/controlled.json)

## Dört adımlık gösterim

1. **P4**. Simülatörde P4 düşüşünü açın. Altıncı rallide birikim 3,00 ile 2,50 sınırını geçer. Toparlanma senaryosunda bu rotasyondaki alarm açılmaz. Başka bir oyuncunun alarmı gelebilir.
2. **2019, #66**. Maç seç menüsündeki örneği açın. Maç son skoru üstte, seçili skor öneride kalır. Ev sahibi 02 için 1/5 → 5/7 artışı +51,43 yüzde puandır. #65 ile #66 iki hatayı, #58 ve #63 karşılaştırma temaslarını gösterir. Blok kaybı 0/5. [Kaynak açıklaması](V2-Rapor.md). #65’e gidince #66’daki yeni alarm henüz görünmemelidir.
3. **Nebraska**. Tam arşivde takım geçmişinde P5 seçin. 22/234 ile diğer konumlardaki 54/1.076 oranını karşılaştırın. 13/22 maçta P5 daha yüksek. Bölge haritası tüm rotasyonları içerir. B5’te 17/179, B3’te 1/1 var. 20 altındaki paydalar için oran vurgulanmaz. [Takım geçmişi](../ProjectParts/OpenVolleyKDS/reports/v2-team-history.md).
4. **Yöntem**. Düşüş şiddetini değiştirin. Yakalama ile kontroldeki alarm sıklığını birlikte okuyun. Olaylar 120 adımlık yapay dizilerde tanımlı. 2.500 çalıştırma 2.500 gerçek maç anlamına gelmez. [Yöntem ve sonuçlar](../ProjectParts/OpenVolleyKDS/reports/final-protocol.md).

## Değişiklikler ve kabul

| Sürüm | Denetlenebilir çıktı |
|---|---|
| v2.20–21 | Zaman kesiti, olay eşleştirme, beş yöntem ve beş koşul. Kabul komutu deney JSON çıktısını referansla karşılaştırır. |
| v2.22–23 | Servis bölgeleri, manşet hataları, son beş ve tüm geçmiş. Aynı tarih dışlanır. |
| v2.24–26 | KDS durumu, ralli bağlantıları, mobil gezinme, klavye testi. Son durum ile seçili an ayrı. |
| v2.27–28 | İki faz × altı konum, seçili takıma ait aynı sette iki tam on rallilik hücum yoğunlaşması penceresi. |
| v2.29 | Grafik, sunum ve birleşik kabul. Eski sunum ve raporlar korundu. |

Proje kökünde `bash ProjectParts/OpenVolleyKDS/acceptance.sh` çalıştırın. Java paketleme, Python birim testleri, pilot tekrarı, HTTP üzerinden beş maç ve Chrome denetlenir. Arşivsiz kullanımda isteğe bağlı arşiv testleri atlanır. Klavye ve ekran boyutu testi ayrıca izleyici rehberinde yer alıyor.

Eşit alarm bütçesi kurulmadığı için servis EWMA deneyi ertelendi. Arşiv betimsel amaçlı kaldı. Yeni eğitim, taktik fayda iddiası, SRE veya Java API değişikliği yok.
