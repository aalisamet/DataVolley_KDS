# OV-01 · Beş maçın veri kalitesi

[Dosya bazında SHA-256, kaynak, tarih, organizasyon, skor ve sayımlar](inventory.json) önceki rotasyon deneyindeki sabit kaynaklarla doğrulandı. [OpenVolley örnekleri](https://github.com/openvolley/ovdata/tree/4b9cb9794d5520f24bb828763233e9bd3c8614cb/inst/extdata/scout) açık indirme ile edinildi. Ham kayıtlar ve isimler depoya eklenmedi. Yeniden dağıtım hakkı varsayılmadı. Aynı ligden yeterli sayıda ilave tam ve doğrulanmış dosya bu sürümde bulunamadı. Farklı turnuvalardan bu pilotla lig geneli için başarı iddiası kurulamaz.

| Yıl | Set | Puan | Servis ve alıcı rotasyonu geçerli | Hücum | Manşetli ralli | Hücum başlangıç / bitiş kodu |
|---|---:|---:|---:|---:|---:|---:|
| 2012 | 3 | 118 | 117 | 120 | 96 | 0 / 0 |
| 2015 | 3 | 127 | 126 | 210 | 109 | 210 / 191 |
| 2018 | 5 | 213 | 213 | 342 | 196 | 0 / 0 |
| 2019 | 5 | 193 | 193 | 254 | 160 | 254 / 242 |
| 2020 | 4 | 177 | 177 | 215 | 154 | 0 / 0 |
| Toplam | 20 | 828 | 826 | 1141 | 715 | 464 / 433 |

Beş benzersiz dosyada tüm puanlar, set sonuçları ve maç galipleri tutarlı. 2012 ralli 95 servis kayıtsız, 2015 ralli 33 servis bağlamı çelişkili. Yalnız rotasyonda dışlandı. 1141 hücum ve 716 manşetin tümü takım kadrosuna ve tanınan değerlendirme sembolüne eşleşti. Hücum dışlaması sıfır. 113 rallide manşet görülmedi, bu tek başına kayıt hatası göstermez.

Profil sınırı 3SCOUT içindeki iki basamaklı forma, A/R becerisi ve altıncı karakterdeki ham değerlendirme kodudur. A/R sayıları temas, reception_rallies ralli sayar. start/end onuncu ve on birinci karakterlerde 1–9 doluluğunu ölçer. Bitiş kodu fiziksel iniş kanıtı sağlamaz. OV-11 yalnız kodlu alt kümede düşünülebilir. OV-09 için manşet sonrası tahmin anı ve sonuç sızıntısı ayrıca doğrulanmalı.

KDS kökünde [indirme yönergesi](../analysis/README.md) sonrasında çalıştırın.

```sh
python3 analysis/inventory.py /tmp/openvolley-dvw > /tmp/quality.json && diff -u reports/inventory.json /tmp/quality.json
```
