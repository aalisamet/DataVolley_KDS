# v2.20 · Deney kuralları

[Kronolojik pilot](protocol.md) korunur. Arşivde geçmişin bitişi maç tarihinden kesin olarak öncedir. Aynı gün, gelecek, diğer takım kodları ve bilinmeyen payda dışarıda kalır. Uzman etiketi olmadığı için gerçek maçlarda saha F1'i hesaplanmaz.

Kontrollü deney birimi tek sette tek öznenin 120 adımlık dizisidir. 41–80 arası bozulma, 81–120 toparlanmadır. Kontrol dizisinde olay yoktur. Ayırdığımız 0–99 geliştirme tohumları testte kullanılmaz. Testte 1000–1099 sabittir. Yöntemler aynı girdiyi görür. Olay içindeki ilk yeni alarm TP, başka başlangıçlar FP, kaçan uygun olay FN olur. Önceden açık alarm başlangıç sayılmaz. Hiç uygun gözlem yoksa olay ayrı raporlanır.

Gecikme ilk işarete kadar geçen ralli ve ilk uygun gözlemden sonraki fırsat sayısıdır. Yalnız yakalananlarda hesaplanır. Son uygun gözlemde kapanmış alarm için toparlanma sıfır, aksi halde değişimin bitiminden ilk normal değerlendirmeye kadar geçen adım sayısıdır. Kapanmayanlar ayrı gösterilir. Yüzdelikler en yakın üst sıradan hesaplanır. Sıfır payda tanımsızdır.
