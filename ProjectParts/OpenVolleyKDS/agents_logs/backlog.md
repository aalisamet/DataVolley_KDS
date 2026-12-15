# Yarım kalan ve bekleyen işler

Yarım kalan, bekletilen veya engellenen işler burada yer alır. Projenin planlanan sonraki adımları [ilerleme kaydında](../progression.md).

<!-- Kayıt alanları: İş kimliği, hedef, son doğrulanan durum, engel veya erteleme nedeni, sonraki adım, kaynak bağlantısı. -->

## Final geliştirme işleri

Ayrıntılı kapsam ve kabul koşulları [final ekip isterlerinde](../docs/bitirme-projesi/final-ekip-isterleri.md). Bu tablo açık durumun ve devir sırasının özetidir.

| Kimlik | Öncelik | Hedef | Son doğrulanan durum veya engel | Sonraki adım |
|---|---|---|---|---|
| OV-01 | P0 | DVW envanteri ve kalite | Beş pilot dosya var | Alan doluluğunu çıkar, aynı ligden daha geniş veri adaylarını belirle |
| OV-02 | P0 | DVW olay eşlemesi | CLI okuyucusu var | İzleme için kaynak, kadro, skor ve kod eşlemesini doğrula |
| OV-03 | P0 | DVW yeniden oynatma | Ekran sentetik REST akışıyla çalışıyor | Yerel DVW bağlantı ve tüketim akışını belirle |
| OV-04 | P0 | Deney protokolü | Kronolojik iki pilot karşılaştırma var | Veri ayrımını ve ortak test ölçütlerini sabitle |
| OV-05 | P0 | Olabilirlik oranlı CUSUM | Mevcut CUSUM toplamsal sapma kullanıyor | Sınanacak düşüşü ve kalibrasyon kuralını tanımla |
| OV-06 | P0 | Yöntem ve eşik kıyası | Birlikte değişen p ve h pilotu var | Ortak olasılık ve bütçeyle deney matrisi kur |
| OV-07 | P0 | Öğrenilmiş hücum alarmı entegrasyonu | Model CLI’da çalışıyor | DVW akışında kanıt ve pencereyi ekrana taşı |
| OV-08 | P0 | Uzman ve sentetik doğrulama | Sentetik kabul var, uzman etiketi yok | DVW olayları için değerlendirme ölçütünü hazırla |
| OV-09 | P1 | Manşet bağlamı | Kapsama bilinmiyor | OV-01 sonrasında pilotu aç veya ertele |
| OV-10 | P0 | İzleme ve gerekçeli KDS | Simülatör alarm ekranı var | Gerçek olay, model seçimi ve alarm açıklamasını bağla |
| OV-11 | P1 | DVW bölge görünümü | Sentetik hücum çıkış grafiği var | Gerçek bölge doluluğunu OV-01 ile ölç |
| OV-12 | P0 | Uçtan uca kabul | Bileşen testleri mevcut | Tam gerçek maç ve sentetik regresyonla final testini çalıştır |
| OV-13 | P0 | Final raporu, sunum ve demo | Ara rapor 3 ve literatür notu var | Deney sonuçlarını ve demo vakasını bağla |
| OV-14 | P2 | Maç galibi tahmini | Seçmeli, aktif yürütme yok | Çekirdek teslimden sonra kapsamı değerlendir |
