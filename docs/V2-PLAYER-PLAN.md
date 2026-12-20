# Takımdan oyuncuya · v2.30–32

Mevcut maç analizini koru. Maç seçimi ve geçmiş incelemesi aynı takım kimliğini kullanır. Takım seçmeden toplu oyuncu listesi açılmaz. Maç değiştirmeden geçmiş incelemek mümkündür.

1. **v2.30 · Kadro ve hesaplar.** Yalnız doğrulanmış dosyalardan, takım ve veri grubu içinde DVW oyuncu kodu ile ad-soyad birlikte eşleştiğinde kayıtları birleştir. Forma yalnız o maçın temas anahtarıdır. Kimlik eksikse maçla sınırla. Çakışan numaraya temas atama. Arşivde 189 maçın 6.456 kadro satırında 2.309 takım-kod çifti var. Nebraska'da 22 maç, 352 kadro satırı, 16 oyuncu kodu ve 17 farklı forma var. Bu bir dosya tutarlılığı kontrolüdür. Pilotları arşivle birleştirme.
2. **v2.31 · Takım seçimi.** Gerçek kayıtta önce takım, sonra yalnız o takımın maçları. Ev ve konuk yönünü otomatik seç. Örnek #66, tarihli kaynaklar ve eski tüm maçlar yolu kalsın. Simülasyonda Java kataloğundan iki farklı takım seç. Eksik seçimde eski Mavi–Kırmızı varsayılanını koru.
3. **v2.32 · Oyuncu merkezi.** Takıma özel kadro, tarih sınırı, maç başına verim ve hücum payı, servis ve manşet hataları, kaynak maç ve ralli. Kadroda bulunmak oynama süresi değildir. Tek maçta ham değerleri göster. Deneme yoksa çizgi kullan. Fark için en az iki ayrı tarihli ölçüm iste. Geriye dönük grafik maç içi alarmları değiştirmez.

**Kabul** · Tam arşiv ve beş pilotla önceki kabul, forma değişimi ve çakışma, takım ve tarih izolasyonu, kaynak bağlantıları, tek maç ve sıfır payda, iki ekran genişliği ve gerçek simülatörde takım seçimi. Ham kadroları depoya yazma.

**Sınır** · Önceki önerideki kişisel eşik, yeniden eğitim ve otomatik KDS müdahalesi bu sürümlerin dışında. Arşiv betimsel kalır. Java sözleşmesi, model girdileri ve kayıtlı sonuçlar korunur.

## Kabul kaydı

Nebraska 16 profil, 22 maç, 2.598 hücum ve 76 manşet hatasıyla takım toplamlarına bağlandı. Tarih sınırı 14 Aralık iken 21 kayıt, ilk maç tarihi seçildiğinde sıfır kayıt kaldı. 390 ve 1366 pikselde takım seçimi, kadro, tarih, hata rallisi ve takım geçmişi geçişleri denetlendi. [Çalıştırma](../ProjectParts/OpenVolleyMonitor/README.md).
