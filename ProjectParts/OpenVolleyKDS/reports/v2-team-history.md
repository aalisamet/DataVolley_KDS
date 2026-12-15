# v2.18 · Takım geçmişinden tekrarlayan hata incelemesi

[Kaynak ve dışlamalar](v2-dvw-research.md) · [Dosya bazında kaynak adresleri](v2-candidates.json) · [Hesap](../../OpenVolleyMonitor/archive.py) · [Kontrol](../../OpenVolleyMonitor/test_archive.py)

**İnceleme adayı** Nebraska–Lincoln'ün manşet hataları. Yerel arşivde bu takımın 22 maçı var. Wisconsin–Madison için 20, Pittsburgh için 19, Louisville için 18 maç doğrulandı. ABD takım kodu 98, 20 maçta ev sahibi, iki maçta konuk. Tarihler 1 Eylül–14 Aralık 2019. Aynı gün farklı rakiplerle oynanan maçlar içerik özetiyle ayrıldı.

## Maç başına ve toplam karşılaştırma

| Ölçüm | Nebraska | Aynı maçlardaki rakipler | Oranın rakipten yüksek olduğu maç |
|---|---:|---:|---:|
| Manşet hatası | 76/1.310 (%5,80) | 69/1.638 (%4,21) | 16/22 |
| Servis hatası | 151/1.788 (%8,45) | 181/1.493 (%12,12) | 6/22 |
| Hücum hatası | 207/2.598 (%7,97) | 255/2.735 (%9,32) | 9/22 |
| Blokta kalan hücum | 146/2.598 (%5,62) | 201/2.735 (%7,35) | 8/22 |

R, S ve A için eşittir sembolü hatayı, A için eğik çizgi blokta kalmayı gösterir. Payda ilgili beceride geçerli kod taşıyan temas sayısıdır. Nebraska'nın 76 manşet hatasının tamamında rakip servisinde ace kodu ve kaybedilen ralli doğrulandı. Aynı olay iki hata olarak toplanmadı. Toplam oran temaslarla ağırlıklı, tekrar sayısı ise her maçta iki oranı ayrı karşılaştırır. Eşitlik artış sayılmaz. Sıfır paydalı maçlar iki tarafta da karşılaştırma dışıdır.

## Hangi rotasyon incelenmeli?

| Dönem | P5 manşet hatası | Diğer rotasyonlar | P5 oranı daha yüksek |
|---|---:|---:|---:|
| İlk 11 maç | 12/123 (%9,76) | 26/530 (%4,91) | 7/11 |
| Son 11 maç | 10/111 (%9,01) | 28/546 (%5,13) | 6/11 |
| Toplam | 22/234 (%9,40) | 54/1.076 (%5,02) | 13/22 |

P5 pasörün ralli başındaki rotasyon konumudur. Sadece karşılama tarafındaki bilinen rotasyonlar kullanıldı. P5 toplamda 4,38 yüzde puan yukarıda. 13/22 maçlık fark sınırlıdır. Altı rotasyon tarandıktan sonra seçilen bu örnek keşif amaçlıdır. İki dönem aynı arşivde incelendiği için bağımsız doğrulama sayılmaz. Rakip servis kalitesi, maç seviyesi ve kadro değişimi kontrol edilmedi. ABD sezon etiketi maç yılıyla çelişiyor. Kalıcı zayıflık veya oyuncu kusuru sonucu çıkarılamaz.

**Antrenör incelemesi** Takım geçmişinde Nebraska'yı, manşet hatasını ve P5'i seçin. Numaralı hata rallilerinde karşılayan formayı ve servis bölgesini kontrol edin. Toplam karşılaştırmaya dönmek için Tümü'nü seçin. 14 Aralık Wisconsin maçında #13, #15, #20, #37 ve #40 manşet hataları var. Bu beş ralli tüm rotasyonları kapsayan seçimden gelir.

Tarih filtresi seçilen günü dışlar. İlk 11 maçı tekrarlamak için 2 Kasım 2019 öncesini seçin. Bu geçmiş görünümü maç içi karar motorundan bağımsızdır. Model eğitimi, eşikler ve beş pilotun tarih sırası değişmedi.
