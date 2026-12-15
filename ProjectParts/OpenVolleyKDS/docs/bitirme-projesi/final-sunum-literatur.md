# Final sunumu için literatür ve uygulama eşlemesi

**Karar:** Feo, final sunumunun kurgusunda bu makalelerin kullanılmasını ve kaynakların kalıcı olarak saklanmasını istedi.

## Konuya en yakın çalışmalar

| Kaynak | Çalışmanın katkısı | OpenVolleyKDS’deki karşılığı | Henüz uygulanmadı |
|---|---|---|---|
| [Quantitative Analysis of the Importance of Rotation Based on Sideout and Break Phases in Volleyball](https://doi.org/10.24685/jsvr.27.1_1), 2025 | 262 Japon erkek ligi maçında rotasyon ve servis/karşılama kombinasyonlarını maç galibiyetiyle ilişkilendirir. | Takımın servis karşıladığı ralliler P1–P6’ya ayrılıyor. Her rotasyon için gerçek maçlardan side-out olasılığı hesaplanıyor. | Makalenin maç galibi tahmini, lojistik regresyon, LDA ve LightGBM modelleri uygulanmadı. Projenin çıktısı maç içi rotasyon alarmı. |
| [Ability to Predict Side-Out Performance by the Setter’s Action Range with First Tempo Availability in Top European Male and Female Teams](https://doi.org/10.3390/ijerph17176326), 2020 | Manşet kalitesi, pasörün konumu ve hareketi, birinci tempo seçeneği ve diğer değişkenlerin side-out başarısıyla ilişkisini karar ağaçlarıyla inceler. | Mevcut model pasörün başlangıç rotasyonunu kullanıyor. Ralli kazanımı aynı side-out sorusuna hizmet ediyor. | Pasör hareketinin ölçümü ve birinci tempo imkânı kapsam dışında. Manşet kodları [çevrimdışı pilotta](../../reports/reception.md) sınandı. Makalenin karar ağacı uygulanmadı. |
| [Monitoring Surgical Performance Using Risk-Adjusted Cumulative Sum Charts](https://doi.org/10.1093/biostatistics/1.4.441), Steiner ve arkadaşları, 2000 | Bağlama koşullu beklenen ikili sonuç olasılığıyla ardışık izleme yapar. Kullanılan CUSUM olabilirlik oranına dayanır. | Rotasyona göre öğrenilen beklenen kazanma olasılığı, gerçekleşen sonuçla karşılaştırılır. Tek taraflı CUSUM sapmayı biriktirir ve sınır ayrı maçta kalibre edilir. | Bernoulli olabilirlik oranı [ayrı bir seçenek](../../reports/likelihood.md) olarak uygulandı. Makalenin klinik modeli aktarılmadı. |

## Sunumda kullanılacak anlatı

1. **Spor bilimi dayanağı.** Servis karşılama performansını rotasyonlara göre ayırmak verinin yorumlanmasını iyileştirir. İlk makale bu ayrımı destekler. İkinci makale gelecekte eklenecek maç bağlamı değişkenleri için dayanak sağlar.
2. **İstatistiksel dayanak.** Her ralliyi sabit bir beklentiye göre değerlendirmek yerine rotasyona göre öğrenilen beklentiyi kullanıyoruz. Steiner ve arkadaşları bağlama koşullu beklentiyle ardışık izlemenin yöntemsel referansıdır. Projede fark ve olabilirlik CUSUM’u aynı rotasyon beklentisiyle karşılaştırıldı.
3. **Projemizin yaptığı.** DVW gözlemlerinden side-out olasılığı öğreniliyor, eşik ayrı maçta kalibre ediliyor ve sabit CUSUM ile aynı iki test maçında kıyaslanıyor.
4. **Ne söylenebilir?** Öğrenilen CUSUM iki testte sırasıyla 7 ve 10 alarm, sabit sistem 0 alarm üretti. Etiketli doğrulama olmadığı için daha fazla alarmın daha yüksek doğruluk gösterdiği söylenemez. İlk deneyde birlikte değişen etkiler [beşli kıyasta](../../reports/comparison.md) ayrıldı.

Makale yöntemlerinin doğrudan projeye aktarıldığını veya prototipin makalelerdeki modellerle doğrulandığını ileri sürme. Bunlar uygulamadaki benzer kararları temellendirmek ve sonraki karşılaştırmaları tasarlamak için kaynaklardır. Pilot verileri OpenVolley DVW maçlarından alındı. Makalelerin araştırma veri setleri bu pilotun eğitim girdisi değildi.

## Yerel doğrulama kaynakları

- [Rotasyon olasılığı ve DVW model kodu](../../analysis/rotation_model.py)
- [CUSUM uygulaması](../../analysis/detectors.py)
- [Eğitim ve eşik kalibrasyonu](../../analysis/train_rotation.py)
- [Deney raporu](../../reports/ogrenilen-rotasyon-cusum.md)
