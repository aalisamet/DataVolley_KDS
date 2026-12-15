# v2.13 · Alarm açıklamalarının denetimi

[Dokuz çalıştırmanın sonucu](v2-validation.json) · [Denetim kodu](../../OpenVolleyMonitor/validate_context.py) · [Uzman protokolü](validation.md)

Her satır ayrı maç ve yöntem çalıştırmasıdır. Aynı maçtaki yöntemlerin alarmları bağımsız örnek sayılmaz.

| Maç | Yöntem | Rotasyon | Oyuncu | Açıklanan / alarm | Bağ gösterimi |
|---|---|---:|---:|---:|---:|
| 2012 | Sabit | 2 | 0 | 2/2 | 0 |
| 2015 | Sabit | 2 | 0 | 2/2 | 0 |
| 2018 | Sabit | 0 | 0 | 0/0 | 0 |
| 2019 | Sabit | 0 | 4 | 4/4 | 0 |
| 2019 | Öğrenilmiş fark | 7 | 5 | 12/12 | 22 |
| 2019 | Olabilirlik | 5 | 5 | 10/10 | 18 |
| 2020 | Sabit | 0 | 0 | 0/0 | 0 |
| 2020 | Öğrenilmiş fark | 10 | 0 | 10/10 | 0 |
| 2020 | Olabilirlik | 7 | 0 | 7/7 | 0 |

Açıklama için inceleme önerisi ve aynı sette o ana kadar gözlenen kaynak ralliler arandı. Sıfır alarmda kapsama yüzdesi tanımsız. Bir bağ, aktif değerlendirmede başka türdeki alarmın bir kez gösterilmesidir. Aynı alarm sonraki rallilerde yeniden görünebilir. Aynı takım, aynı set, son on ralli ve kaynak kesişimi denetlendi.

Dokuz çalıştırmada açıklamasız alarm, tekrarlanan alarm kimliği, kurala aykırı bağ ve bağlam eklenince değişen analiz sonucu ayrı ayrı sıfır. Karşılaştırma aynı dedektörün bağlamsız örneğiyle yapıldı. 2019 ve 2020 için öğrenilmiş alarm adetleri ayrıca sabit beklentilerle sınandı. Kontrollü testlerde yük sabit tutulup alarm kapatıldığında öneri ve ilişkiler kayboldu. Ayrık ralliler ve farklı takımlar bağlanmadı.

Bu ölçüm yazılım tutarlılığını sınar. Uzman etiketi bulunmadığı için öneri yararı ve saha doğruluğu ölçülmedi. Yeniden üretmek için OpenVolleyMonitor içinde `python3 validate_context.py` çalıştırın.
