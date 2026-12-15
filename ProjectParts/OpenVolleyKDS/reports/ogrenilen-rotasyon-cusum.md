# Gerçek maçtan öğrenilen rotasyon CUSUM

## Veri ve yöntem

Önceki hücum deneyindeki beş tam [OpenVolley DVW maçı](https://ovdata.openvolley.org/reference/ovdata_example.html) kullanıldı. Kaynak adresleri ve SHA-256 özetleri [deney çıktısında](rotation_model_results.json). Okuyucu servis satırındaki tarafı ve pasör pozisyonlarını, ayrıca puan satırındaki ralli galibini kullanır. Eksik veya çelişkili servis bağlamı tahmin edilmez. 828 rallinin 826'sı uygundu. 2012 ve 2015 dosyalarında birer ralli dışarıda kaldı. [Ayrıştırıcı alan sözlüğü](https://datavolley.openvolley.org/reference/dv_read.html)

Ralliyi karşılayan taraf kazanırsa sonuç 1, kaybederse 0. Her rotasyonun kazanma olasılığı geçmiş maçlardaki galibiyetlerden öğrenilir. Küçük örneklere karşı rotasyon tahmini, tüm eğitim rallilerinden öğrenilen genel orana doğru 20 gözlem ağırlığıyla yumuşatılır. Takımın kendi geçmişiyle kişiselleştirme bu pilotun dışında. Son dağıtılan modelde P1–P6 oranları sırasıyla %49,6, %46,8, %50,6, %63,8, %53,1 ve %54,0. P4 için eğitim sayımı 38 galibiyet / 56 gözlem. Bu oranlar karışık örneklemdeki model beklentileridir.

CUSUM = max(0, önceki CUSUM + öğrenilen side-out olasılığı − ralli sonucu − 0,15). Tolerans iki yöntemde ortak tutulur. Sayaç takım ve rotasyona göre tutulur ve set başında sıfırlanır. Kalibrasyon maçında skorlar sıralanır. Uygun rallilerin en fazla %10'unda skorun kesin olarak aşacağı sınır öğrenilir. %10 bir kalibrasyon bütçesidir. Etiketli yanlış alarm oranı anlamına gelmez. Koşul sürdüğü süre boyunca tek yeni alarm kaydedilir.

## Karşılaştırma

İlk turda 2012 ve 2015 eğitim, 2018 kalibrasyon, 2019 test. İkinci turda 2012, 2015 ve 2018 eğitim, 2019 kalibrasyon, 2020 test. Aynı turda test maçı eğitim veya kalibrasyona girmez.

| Test | Uygun ralli | Öğrenilen eşik | Sabit işaretli / yeni alarm | Öğrenilen işaretli / yeni alarm | Brier sabit → öğrenilen |
|---|---:|---:|---:|---:|---:|
| Katowice–Będzin, 2019 | 193 | 0,875 | 0 / 0 | 12 / 7 | 0,2360 → 0,2504 |
| Hartberg–UVC Graz, 2020 | 177 | 0,907 | 0 / 0 | 16 / 10 | 0,2479 → 0,2466 |

Sabit yöntemde olasılık 0,65, tolerans 0,15 ve eşik 2,50 idi. Karşılaştırma olasılık ve alarm sınırını birlikte değiştirir. Farkın ne kadarının her bileşenden geldiği bu deneyle ayrıştırılamaz. Brier skoru ralli galibiyeti olasılık hatasıdır ve düşük olması tercih edilir. Alarm kalitesini ölçmez. Müdahale gerektiren düşüş etiketleri bulunmadığından 17 alarmın doğruluğu veya sabit yönteme üstünlük doğrulanmadı. Ayrı liglerden iki test maçı genelleme için yetersizdir.

## Bağlantılı araştırmalar

- **Quantitative Analysis of the Importance of Rotation Based on Sideout and Break Phases in Volleyball** (2025). Japonya erkekler V1 ve V2 toplam 262 maçla servis/karşılama ve rotasyon durumlarının maç galibiyetiyle ilişkisini inceliyor. Rotasyonları faza göre ayırmaya kaynak sağlar. Bizim araştırma sorumuz maç galibini tahmin etmek yerine aynı rotasyonda maç içindeki performans sapmasını işaretlemek. [Makale ve DOI](https://doi.org/10.24685/jsvr.27.1_1)
- **Ability to Predict Side-Out Performance by the Setter’s Action Range with First Tempo Availability in Top European Male and Female Teams** (2020). Side-out başarısı için manşet kalitesi, pasör konumu ve birinci tempo olanaklarını ağaç modelleriyle inceliyor. Bu değişkenler, yalnız tahmin anına kadar biliniyorlarsa, rotasyonla sınırlı referans modelin genişletilmesine adaydır. [Makale ve DOI](https://doi.org/10.3390/ijerph17176326)
- **Monitoring surgical performance using risk-adjusted cumulative sum charts** (Steiner ve arkadaşları, 2000). Voleybol dışında, her ikili gözleme kendi beklenen olasılığını veren ardışık izleme yaklaşımının yöntemsel örneğidir. Bu makale olabilirlik oranı temelli CUSUM geliştirir. Mevcut prototip ise gözlenen ve beklenen arasındaki farkı biriktirir. Bir sonraki karşılaştırmada bağlama koşullu Bernoulli olabilirlik oranlı CUSUM da sınanabilir. [Makale ve DOI](https://doi.org/10.1093/biostatistics/1.4.441)

Önerilen genişletme, tek ligden kronolojik maç arşivinde **genel oran**, **rotasyon oranı** ve **takım/bağlam koşullu model** karşılaştırmasıdır. Alarm eşiği ayrı maçlarda, kabul edilen uyarı yüküyle kalibre edilir. Uzmanların işaretlediği düşüşler veya önceden tanımlanmış kontrollü bozulmalarla yakalama oranı, uyarı gecikmesi ve maç başına gereksiz alarm ölçülür.
