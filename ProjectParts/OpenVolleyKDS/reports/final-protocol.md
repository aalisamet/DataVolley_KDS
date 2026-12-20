# v2.20 · Deney kuralları

[Kronolojik pilot](protocol.md) korunur. Arşivde geçmişin bitişi maç tarihinden kesin olarak öncedir. Aynı gün, gelecek, diğer takım kodları ve bilinmeyen payda dışarıda kalır. Uzman etiketi olmadığı için gerçek maçlarda saha F1'i hesaplanmaz.

Kontrollü deney birimi tek sette tek öznenin 120 adımlık dizisidir. 41–80 arası bozulma, 81–120 toparlanmadır. Kontrol dizisinde olay yoktur. Ayırdığımız 0–99 geliştirme tohumları testte kullanılmaz. Testte 1000–1099 sabittir. Yöntemler aynı girdiyi görür. Olay içindeki ilk yeni alarm TP, başka başlangıçlar FP, kaçan uygun olay FN olur. Önceden açık alarm başlangıç sayılmaz. Hiç uygun gözlem yoksa olay ayrı raporlanır.

Gecikme ilk işarete kadar geçen ralli ve ilk uygun gözlemden sonraki fırsat sayısıdır. Yalnız yakalananlarda hesaplanır. Son uygun gözlemde kapanmış alarm için toparlanma sıfır, aksi halde değişimin bitiminden ilk normal değerlendirmeye kadar geçen adım sayısıdır. Kapanmayanlar ayrı gösterilir. Yüzdelikler en yakın üst sıradan hesaplanır. Sıfır payda tanımsızdır.

## v2.21 · Kontrollü sonuçlar

İzleyicide `python3 controlled_study.py` [tam tabloyu](controlled.json) üretir. 2019 pilot ayarları kullanıldı. Rotasyonda her tek adım P4 fırsatı, başlangıç olasılığı %65. Hücumda üç adımın ikisinde 02 hücum eder. Sayı, hata, blok ve devam olasılıkları %45, %10, %8 ve %37. Düşüşte sayı olasılığından hataya pay aktarılır. Kademeli düşüş 40 adımda %25'e ulaşır. Bu diziler test girdileridir, voleybol maçlarını temsil etmez. 5 koşul × 100 ortak tohum × 5 yöntem = 2.500 çalıştırma.

| Yöntem | %25 düşüşte yakalanan / 100 | Medyan / p90 gecikme | Kontrolde alarm / 100 uygun gözlem |
|---|---:|---:|---:|
| Sabit rotasyon | 38 | 14 / 32 | 0,57 |
| Fark | 83 | 10 / 28 | 4,12 |
| Olabilirlik | 79 | 10 / 24 | 4,90 |
| Sabit hücum | 57 | 20 / 34 | 0,60 |
| Öğrenilmiş hücum | 93 | 10 / 27 | 3,17 |

Artan yakalamaya daha sık kontrol alarmı eşlik etti. Eşikler aynı yanlış alarm düzeyinde eşitlenmedi. Her olayda tek başlangıç eşleştiği için aynı olayda yeniden açılan alarmlar ek alarm sayılır. Kontrol koşulunda olay metrikleri tanımsızdır. Yakalama aralığı 500 koşu düzeyi bootstrap örneklemesinin %2,5 ve %97,5 yüzdelikleridir. Ek alarm oranı için koşular arası standart hata verilir. Gecikme birimi dizideki adım, opportunityDelay uygun gözlem sayısıdır. recovery.n ile tp farkı izlem bitiminde toparlanması ölçülemeyen sayıdır.
