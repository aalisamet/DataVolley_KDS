# Açık işler

[Uygulama ve kabul ayrıntıları](../../../docs/V2-PLAN.md)

[Final planı](../../../docs/V2-FINAL-PLAN.md) · v2.18 çalışan uygulama, v2.19 plan. Aşağıdaki işler henüz geliştirilmedi. SRE ve uzman incelemesi teslim dışında.

| Sürüm | Öncelik ve bağımlılık | Çıktı | Kapanış koşulu |
|---|---|---|---|
| v2.20 | P0 · 19 | Deney kuralları, veri uygunluğu ve zaman kesiti | Aynı gün ve gelecek dışlanır. Eksik kayıt başarıya dönüşmez. Beş pilot sonuçları korunur. |
| v2.21 | P0 · 20 | Bilinen değişimlerle dedektör karşılaştırması | Aynı girdide sabit, fark ve olabilirlik CUSUM ile iki hücum yöntemi tekrarlanabilir. Kontrol ve kaçırılan olaylar raporlanır. |
| v2.22 | P0 · 20 | Servis bölgesi ve manşet hata haritası | Hacim ve hata oranı ayrı. Hücreden kaynak ralliye gidilir. Nebraska örnekleri tutar. |
| v2.23 | P0 · 20, 22 | Geçmiş maçla karşılaştırma ve tekrar | Ev/deplasman değişimi kimliği bozmaz. P5 ve B5 ayrı, referans ve tarih ekranda görünür. |
| v2.24 | P0 · 21–23 | KDS açıklama kartları | Gözlem, geçmiş, karşı bulgu, örneklem ve inceleme eylemi kaynaklarla gösterilir. |
| v2.25 | P0 · 24 | Ekran prototipi ve kullanıcı anlatımı | Üç görev masaüstü ve mobil taslakta çalışır. Görsel yön değerlendirilir. |
| v2.26 | P0 · 25, tasarım kararı | Mevcut JavaScript panelinin düzenlenmesi | Klavye, 390 ve 1366 piksel, kaynak ve takım geçişi, yetersiz veri testleri geçer. Mevcut tasarım korunursa aynı görevler mevcut ekranda iyileştirilir. |
| v2.27 | P1 · 20 | Servis ve karşılama fazları için 12 hücre | İki fazın paydası, kapsamı ve P1–P6 kaynakları doğrulanır. |
| v2.28 | P1 · 20–21 | Hücum yoğunlaşması veya servis hatası EWMA deneyi | Önce HHI. EWMA yalnız eşit alarm bütçesiyle ek fayda incelenebiliyorsa. Varsayılan alarm açılmaz. |
| v2.29 | P0 · 20–26 | Final kabulü ve güncel sunum | Tek komutla regresyon, iki gerçek vaka, kontrollü deney grafiği ve açık sınırlılıklar |

## V1 seçmeli iş



Ayrıntılı kapsam ve kabul koşulları [final ekip isterlerinde](../docs/bitirme-projesi/final-ekip-isterleri.md). Bu tablo açık durumun ve devir sırasının özetidir.

| Kimlik | Öncelik | Hedef | Son doğrulanan durum veya engel | Sonraki adım |
|---|---|---|---|---|
| OV-14 | P2 | Maç galibi tahmini | Seçmeli, aktif yürütme yok | Çekirdek teslimden sonra kapsamı değerlendir |
