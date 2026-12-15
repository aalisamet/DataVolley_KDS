# v2.02 · Ayrıntılı DataVolley kayıtları

**15 Aralık 2026** · [Dosya bazında kaynaklar ve ölçümler](v2-candidates.json) · [Yeniden doğrulama](audit_candidates.py) · [V2 iş planı](../../../docs/V2-PLAN.md)

İlk öneri pas ve hücum ilişkisi için ABD üniversite maçlarını, bölge doğrulaması için Alman erkekler ligi kayıtlarını incelemek. Grupları ayrı tut. İki arşivin ham maçları için açık bir yeniden kullanım lisansı doğrulanamadı. İnternetten erişim, eğitim ve yeniden dağıtım yetkisini tek başına kanıtlamaz. Eğitim, ürün izin listesi ve V1 deneyleri değişmedi.

```mermaid
flowchart TD
  A[199 DVW dosyası] --> B[189 yapısal kontrolden geçti]
  A --> C[10 kayıt dışlandı]
  C --> D[8 set kapanış sorunu]
  C --> E[2 skor sıçraması]
  B --> F[182 geçiş uyarısı yok]
  B --> G[7 maçta 14 geçiş incelenecek]
```

## Kaynak sıralaması

| Kaynak | Geçen / toplam | Ralli | Hücum | Doğrudan pasla eşleşen | Kapsama |
|---|---:|---:|---:|---:|---:|
| [ABD üniversite kayıtları](https://github.com/bzx24/markov-volleyball/tree/d0374a04843d55ba0a6a7c17cbb5ab73aba6325f/dvw_files) | 177/185 | 27.721 | 44.121 | 41.993 | %95,18 |
| [Almanya erkekler](https://github.com/openvolley/R_workshop_2022/tree/b834d58bc2b4068f047bd5c2a55b6f394566417e/example_data/DE%20Men%202019) | 9/10 | 1.469 | 1.808 | 1.732 | %95,80 |
| [Almanya kadınlar](https://github.com/openvolley/R_workshop_2022/tree/b834d58bc2b4068f047bd5c2a55b6f394566417e/example_data/DE%20Women%202020) | 2/3 | 399 | 557 | 520 | %93,36 |
| [İran ve Japonya](https://github.com/openvolley/R_workshop_2022/tree/b834d58bc2b4068f047bd5c2a55b6f394566417e/example_data) | 1/1 | 201 | 250 | 238 | %95,20 |
| **Toplam** | **189/199** | **29.790** | **46.736** | **44.483** | **%95,18** |

Bütün ölçümler 189 yapısal aday üzerinden hesaplandı. Bunlar kesin eğitim kümesi veya bağımsız 189 örnek iddiası değildir. Pas kapsaması tanımı aynı ralli içinde A’dan hemen önce aynı takımın kimliği bilinen E teması bulunmasıdır. Bu ölçüm pas kalitesini veya niyeti doğrulamaz.

### En yararlı iki örnek

- [APSU ve TSU, 18 Ekim 2019](https://raw.githubusercontent.com/bzx24/markov-volleyball/d0374a04843d55ba0a6a7c17cbb5ab73aba6325f/dvw_files/_2019-10-18%20133155%20APSU-TSU%28VM%29.dvw) 113 rallide 210 hücumun 207’sini pasla eşleştiriyor. İlk dört teması servis, manşet, pas ve hücum olan 98 zincir var. Önce yük ve pas dağılımını burada sınayın.
- [GIE ve BRV, 13 Ekim 2018](https://raw.githubusercontent.com/openvolley/R_workshop_2022/b834d58bc2b4068f047bd5c2a55b6f394566417e/example_data/DE%20Men%202019/%26DE_181013_01_GIE-BRV.dvw) 153 hücumun 149’unda pas eşleşmesi, 153’ünde varış bölgesi kodu var. Gözlenen rotasyon geçişlerinde uyarı yok. İlk bölge ve rotasyon kabulüne uygun aday.

### Veri kalitesi ve sınırlar

| İnceleme | Gözlem | Karar |
|---|---|---|
| Puan ve set | ABD grubunda 8 geçersiz set kapanışı, Alman grubunda 2 puan sıçraması | Eksik puan ekleme, bu 10 kaydı dışarıda tut |
| Tekrar | İçerik SHA-256, taraf ters çevrilmiş puan dizisi ve aynı tarih ile takım çifti kontrollerinde adaylar arasında tekrar bulunmadı | Yazım farkı ve yeniden kodlama için ikinci kontrol gerekli |
| Rotasyon | 29.787 uygun ralli. Aynı sette ardışık 58.202 takım geçişinin 14’ü basit dönüş kuralıyla uyuşmuyor | 5 Alman erkek ve 2 Alman kadın maçında oyuncu değişimi ve pasör değişimini ayrıca denetle |
| Manşet | 26.849 R kaydı, 23.080 doğrudan S-R-E-A zinciri | Zincirde ilk dört temas ve taraflar kontrol edildi. Zincir sayısı pozitif manşet oranı değildir |
| Blok | 17.581 B kaydı. 3.134 eğik çizgi kodlu hücumun hepsinden hemen sonra rakip B teması var | Blok olayını sonuç kodundan ayrı tut. Scout sözlüğünü doğrula |
| Bölge | 29.771 servis bölgesi, 2.349 açık hücum bölgesi, 233 hücum konisi | 177 ABD maçında profil çözülmeden hücum varış bölgesi üretme |

**Başlık sorunu.** ABD arşivindeki 185 kaydın tamamında maç tarihi 2019, sezon alanı 2015/2016, lig alanı boş. 3MATCH satırında V1 okuyucusunun beklediği 11. alan boş, sonraki alan Z. Bu yüzden ABD’deki sıfır hücum bölgesi sayısı okuyucu sınırlamasıdır. Ham koddaki rakamı otomatik bölgeye dönüştürme. Aynı lig veya sezon bütünlüğü ileri sürme. Alman örneklerinde de [atölyenin klasör yılları](https://github.com/openvolley/R_workshop_2022/tree/b834d58bc2b4068f047bd5c2a55b6f394566417e) ile maç tarihleri farklı. Yerel tarih biçimleri ABD için ay/gün/yıl, atölye için gün/ay/yıl olarak okundu.

## Alternatif kaynaklar

- [Accornero ve arkadaşları, 2025](https://link.springer.com/article/10.1186/s40537-025-01284-6) İtalya kadınlar Serie A2 2023–24 sezonunda 180 maçlık çalışmayı anlatıyor. Makaledeki veri erişimi talebe bağlı. Ham DVW, kullanım ve paylaşım izni teyit edilmeden bu maçlar sayılmadı. Kimseyle iletişime geçilmedi.
- [Kore V-League çalışması](https://github.com/choiseongbeen123/setter-decision-index-volleyball) anonimleştirilmiş CSV sunuyor. [UCLA öğrenci çalışmasının](https://github.com/Bruin-Sports-Analytics/Volleymetrics-Spring-2026) açık depo ağacında ham DVW dosyası bulunamadı. İkisi yöntem incelemesinde kullanılabilir.
- [OpenVolley örnekleri](https://github.com/openvolley/ovdata/tree/4b9cb9794d5520f24bb828763233e9bd3c8614cb/inst/extdata/scout) mevcut V1 grubudur. Aynı maçın klibi veya başka paketteki kopyası yeni maç sayılmadı.

## Tekrar üretim

Araştırmada iki sabit Git ağacındaki DVW içerikleri Git blob kimlikleriyle karşılaştırıldı. Aday listesinde URL, SHA-256, tarih, profil, sayımlar veya dışlama gerekçesi var. Ham dosyalar Git’e dahil edilmedi. Uygun erişimi olan inceleyici iki kaynağın dosyalarını yerel bir dizinde, dosya adlarını koruyarak sırasıyla `markov-volleyball/` ve `R_workshop_2022/` altına koyar. Dosya adında URL kodlaması çözülmüş olmalı. KDS kökünden çalıştırın.

```sh
PYTHONPATH=analysis python3 reports/audit_candidates.py /yerel/adaylar
```

Başarılı koşu 199 kaydı karşılaştırır. Betik indirme yapmaz, modeli ve izin listesini değiştirmez. Ölçüm referansı V1 okuyucusu 84fd2ae’dir. Yeni okuyucu sonuçları değiştirirse önce sürüm farkını araştırın.

**v2.03 için sıra** Önce beş izinli dosyayla kalite ölçümünü geliştir. Ardından hakları doğrulanan yeni kayıtlar için profil alanlarını, takım kimliklerini, geçiş uyarılarını ve aynı maçın farklı sürümlerini denetle. Bağımsız eğitim ve test grupları oluşmadan çok değişkenli modeli açma.
