

# OpenVolleyKDS çalışma mantığı

Simülatör Java 25 ve Spring Boot ile çalışıyor. Anomali servisi için ilk iki aday **rotasyon bazlı side-out düşüşü** ve **oyuncu bazlı hücum verimliliği düşüşü**. Aşağıdaki formüller ve alarm davranışı bu servisin tasarımını tarif ediyor. Simülatörde bugün normal maç ve P4 düşüş senaryosu çalışıyor. Oyuncu verimliliği için kontrollü senaryo geliştirme aşamasında eklenecek.

## 1. Simülatör

1. `POST /v1/simulations` iki takım, senaryo, `seed`, yayın aralığı ve demo kural setiyle maç oluşturur. Aynı seed, takımlar, senaryo ve yazılım sürümü aynı oyun dizisini üretir. Her çalıştırmanın maç kimliği ayrıdır.

2. Maçın tamamı bellekte üretilir. Normal rallide karşılayan tarafın kazanma olasılığı %58, servis atan tarafınki %42 olarak örneklenir. Bunlar sentetik üretim parametreleridir. Sonuçtan hareketle servis, manşet, pas, hücum, defans ve bloktan oluşabilen bir temas zinciri kurulur. Ace veya servis hatası ralliyi ilk temasta bitirebilir.

3. Ralli galibi bir puan alır ve sonraki rallinin servisini atar. Servis karşılayan taraf kazanırsa oyuncuları bir pozisyon döner. Her ralli için **ralli başındaki** diziliş kaydedilir. İlk dört sette hedef 25, beşincide 15 ve en az iki farktır. Üç set alan maçı bitirir. Demo süresini sınırlamak için 40 puan seviyesinde skor eşitliği bozulduğunda öndeki tarafa öncelik veren sentetik bitiş kuralı vardır.

4. `NORMAL` olağan sentetik maçı üretir. `ROTATION_SIDEOUT_SLUMP` ilk sette AWAY servis atarken HOME takımı P4 rotasyonunda altı kez art arda kaybeder. HOME servis hakkını kazanmadığı için bu altı ralli boyunca aynı rotasyonda kalır.

5. API, her `intervalMs` aralığı geçtikçe bir ralli daha gösterir. Görünür ralli sayısı `min(toplam ralli, floor(geçen milisaniye / intervalMs))`. İlk aralık dolmadan boş sayfa beklenir. GET çağrısı maç üretmez veya maç durumunu değiştirmez.

| İstek                                                | Analiz açısından kullanılan veri                                                                              |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `POST /v1/simulations`                               | Maç oluşturur ve `matchId` döndürür.                                                                          |
| `GET /v1/matches/{matchId}`                          | Takım ve oyuncu kimlikleri, kadrolar, kombinasyon sözlüğü ve maç durumu.                                      |
| `GET /v1/matches/{matchId}/rallies?after=0&limit=50` | Ralli sayfası, `nextAfter` ve `status`. Her olayda skor, servis, galip, diziliş ve indeksli temaslar bulunur. |

Veri kaynağı `SIMULATOR`. Gerçek ralli zamanı ve ePV bu akışta mevcut değil. Bellek deposu sunucu yeniden başlarsa temizlenir. Kod referansları [gereksinimler](../../requirements.md), [maç üreticisi](../../src/main/java/dev/openvolley/domain/MatchGenerator.java) ve [yayın hesabı](../../src/main/java/dev/openvolley/application/SimulationStore.java).

## 2. Rotasyon bazlı side-out düşüşü

**Alarm tipi** `ROTATIONAL_BOTTLENECK`. Takım servis karşılarken kazandığı ralliler hedefin altına düştüğünde biriken sapmayı yakalar.

- `servingTeam` alanından karşılayan takımı bul. `setterPositionBefore[karşılayan takım]` ralli başındaki rotasyonu verir. Pasör pozisyonu 4 ise P4.
- Karşılayan takım aynı zamanda `winnerTeam` ise gözlem 1, kaybettiyse 0. Her maç, set, takım ve rotasyon için ayrı sayaç tutulur. Takım servis atarken o takımın sayacı güncellenmez.
- Gözlenen side-out oranı `kazanılan karşılama rallisi / tüm karşılama rallileri`. Alarmın hesabı için tek taraflı CUSUM kullanılır.

$$
C_t = \max\left(0, C_{t-1} + (p_0 - x_t) - k\right)
$$

| Sembol | Tanım                                             | Demo                 |
| ------ | ------------------------------------------------- | -------------------- |
| $C_t$  | Aynı takım ve rotasyonun güncel kümülatif sapması | Set başında 0        |
| $p_0$  | Hedef side-out oranı                              | 0,65                 |
| $x_t$  | Karşılayan takımın ralli sonucu                   | Galibiyet 1, kayıp 0 |
| $k$    | Küçük sapmaları süzen tolerans                    | 0,15                 |
| $h$    | Alarm eşiği. Alarm koşulu $C_t > h$               | 2,5                  |

**P4 örneği.** Her kayıp sayacı 0,5 artırır. Altı kayıp sonunda değerler 0,5 → 1,0 → 1,5 → 2,0 → 2,5 → 3,0. Eşik kesin büyüktür, dolayısıyla alarm **altıncı** kayıpta açılır. Bir side-out galibiyeti sayacı 0,5 düşürür ve sayaç sıfırın altına inmez.

**KDS'ye kanıt.** Takım, P4, set, ralli sırası, önceki ve güncel CUSUM, hedef, tolerans ve eşik. Yorum, P4'te servis karşılama performansının hedefin altında kaldığıdır. KDS karşılama ve ilk hücum düzeninin incelenmesini önerebilir. Sorunun nedenini belirlemek için temasların ayrıca incelenmesi gerekir.

## 3. Oyuncu bazlı hücum verimliliği düşüşü

**Alarm tipi** `EFFICIENCY_COLLAPSE`. Bir oyuncunun yakın dönemdeki net hücum sonucunu ölçer.

- Set içinde son beş tamamlanan ralliyi kayan pencere olarak kullan. Bu pencerenin tamamındaki `touches` listesinden `skill = ATTACK` olanları takım ve `playerId` bazında say. Bir rallide birden fazla hücum olabilir.

- Varsayılan hücum değerlendirmesinde `#` doğrudan sayı, `=` doğrudan hata, `/` rakip blokla kaybedilen hücum. `+`, `!` ve `-` paydada kalır ve paya doğrudan puan eklemez.

- İlk beş ralli dolana kadar pencere ısınır. En az beş değerlendirilmiş hücum varsa skor hesaplanır. Az örnekte alarm açılmaz. Set geçişinde pencere sıfırlanır.

$$
E_w = \frac{N_{\#} - N_{=} - N_{/}}{N_{\mathrm{attempts}}}
$$

**Demo alarm koşulu** $N_{\mathrm{attempts}} \ge 5$ ve $E_w \le -0{,}40$. Hesap, oyuncunun kendi geçmişine göre değişim yerine, son pencerenin sabit demo eşiğini ölçer.

**Örnek.** Aynı oyuncu beş rallide 1 sayı, 1 hata, 2 bloklanma ve 1 oyunda kalan hücum yaptığında $(1-1-2)/5 = -0{,}40$. Eşik bu kez eşitliği de kapsar. Kontrollü simülasyon senaryosu hedef oyuncuya bu dağılımı ve sonuçlarla tutarlı temas zincirini üretmeli. Mevcut P4 senaryosunda bloklanan hücumlar birden fazla oyuncuya dağılabilir.

**KDS'ye kanıt.** Takım, oyuncu, set, pencerenin ralli aralığı, hücum adedi, sayı, hata, bloklanma, verim ve eşik. KDS oyuncunun hücum tercihleri ve karşılaştığı bloğun incelenmesini önerebilir. ePV veya EWMA bu ilk alarm hesabına dahil edilmez. [DataVolley kodlarının proje yorumu](datavolley-dogrulama.md)

## 4. Analiz servisinin çalışma sırası

1. Maç metadatasını al, ralli akışına `after=0` ile başla.
2. Aynı maçtaki olayları artan `sequence` ile işle. `rallyId` tekrar geldiyse aynı olay dedektör durumunu ikinci kez güncellemesin. Cursor, ilgili durum ve alarm kaydedildikten sonra ilerlesin.
3. Her ralliden iki dedektörü de besle. Algoritmalar senaryo etiketine bakmadan skor, galip, diziliş ve temaslardan hesap yapar.
4. Koşul ilk kez gerçekleştiğinde kanıtla birlikte alarm aç. Aynı özne için koşul devam ederken aynı alarmı çoğaltma. Geçerli ölçüm normal aralığa dönerse yeniden alarm açılabilir.
5. `FINISHED` geldiğinde kalan sayfaları tüket. Durum `FINISHED` ve sayfa boş olduğunda maçı kapat.

Demo kabulünde P4 alarmı altıncı rallide, hücum alarmı ise yeterli denemenin toplandığı ilk uygun pencerede beklenir. Bu eşikler sentetik uçtan uca doğrulamayı sağlar. Gerçek maçta uygulanacak hedef ve eşikler ayrıca kalibre edilir. [Mimari ve API](mimari-ve-api.md) · [İlerleme kaydı](progression.md)
