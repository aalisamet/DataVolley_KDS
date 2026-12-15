# OV-06 · Aynı maçlarda beş rotasyon ayarı

[Protokol](protocol.md) · [Tüm alarmlar ve ralli kanıtı](rotation_comparison.json)

KDS kökünde `python3 analysis/compare_rotation.py /tmp/openvolley-dvw > /tmp/comparison.json && cmp /tmp/comparison.json reports/rotation_comparison.json` çalıştırılır. Gerçek dosya özetleri önce kontrol edilir.

| Test | Olasılık ve yöntem | h | Kalibrasyonda işaretli | Brier | Testte işaretli | Alarm |
|---|---|---:|---:|---:|---:|---:|
| 2019 | %65 demo | 2,5000 | 0/213 | 0,23597 | 0/193 | 0 |
| 2019 | %65 fark | 1,5000 | 10/213 | 0,23597 | 6/193 | 4 |
| 2019 | Genel fark | 0,8816 | 20/213 | 0,24762 | 11/193 | 7 |
| 2019 | Rotasyon fark | 0,8752 | 21/213 | 0,25039 | 12/193 | 7 |
| 2019 | Rotasyon olabilirlik | 0,6419 | 21/213 | 0,25039 | 10/193 | 5 |
| 2020 | %65 demo | 2,5000 | 0/193 | 0,24792 | 0/177 | 0 |
| 2020 | %65 fark | 1,0000 | 18/193 | 0,24792 | 18/177 | 7 |
| 2020 | Genel fark | 0,7524 | 17/193 | 0,24639 | 17/177 | 7 |
| 2020 | Rotasyon fark | 0,9073 | 18/193 | 0,24658 | 16/177 | 10 |
| 2020 | Rotasyon olabilirlik | 0,7106 | 19/193 | 0,24658 | 10/177 | 7 |

Demo tarihsel referanstır. Diğer dört ayar en fazla %10 kalibrasyon bütçesi kullanır. Eşiğe eşit skorlar işaretlenmediğinden gerçekleşen oranlar farklıdır. Eşikler tablodaki yuvarlanmış değerlerle uygulanmaz.

- Yalnız eşik değişince %65 modelinin toplam alarmı 0’dan 11’e çıktı. Önceki kıyasta artışın tamamını öğrenilen olasılığa bağlamak hatalı olurdu.
- Genel oran iki testte de rotasyon oranından daha düşük Brier verdi. Bu pilotta rotasyon ayrımının tahmine faydası gösterilemedi.
- Aynı rotasyon olasılığıyla fark yöntemi 17, olabilirlik yöntemi 12 alarm üretti. İki yöntemin Brier değeri tanım gereği aynı. Uzman etiketi olmadan beş alarmın gereksiz olduğuna karar verilemez.
- 2019 ikinci set 72. rallide HOME P5 kaybıyla olabilirlik skoru 0,4514’ten 0,6771’e çıktı ve 0,6419 eşiğini geçti. 2020 ilk set 28. rallide HOME P5 skoru 0,7490 ile 0,7106 eşiğini geçti. P5 takımın rotasyonudur. Bu kanıt tek bir oyuncuya sorumluluk yüklemez.
