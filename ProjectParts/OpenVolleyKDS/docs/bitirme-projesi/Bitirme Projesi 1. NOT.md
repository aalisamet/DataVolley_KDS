

e165a878-b210-44bc-a582-eb32f7d1ff7b

## 1. Veri Kaynağı Seçimi ve Mimari Evrim: Donanımsal Sensörlerden Endüstri Standardı Data Volley’e Geçiş

Projenin kavramsal tasarım aşamasında, voleybolcuların saha içi performanslarını ve fiziksel yorgunluk seviyelerini anlık olarak takip edebilmek amacıyla giyilebilir teknoloji (wearable sensors) ve yerel konumlandırma sistemlerinin (LPS - Local Positioning Systems) kullanılması planlanmıştır. Bu doğrultuda ilk etapta spor analitiğinde yaygın olarak kullanılan şu donanım ve sensör ekosistemleri incelenmiştir:

- **VERT (G-VERT) Atalet Ölçüm Birimleri (IMU):** Oyuncuların bel kemerine takılan, 3 eksenli ivmeölçer (accelerometer) ve jiroskop (gyroscope) barındıran bu sensörler aracılığıyla; anlık sıçrama yüksekliği (cm), sıçrama frekansı, yere iniş darbe kuvveti (G-force / Landing Impact) ve patlayıcı güç kaybı (Kinetic Energy Loss) metriklerinin toplanması hedeflenmiştir.
    
- **TraceCab / Kinexon / Catapult ClearSky (UWB - Ultra-Wideband Tabanlı LPS):** Salonun köşelerine yerleştirilen alıcı çapalar (anchors) ve oyuncu üzerindeki etiketler (tags) vasıtasıyla; anlık $X, Y, Z$ koordinatları, anlık ivmelenme ($\text{m/s}^2$), maksimum sprint hızı, kat edilen toplam mesafe ve mekanik oyuncu yükü (_PlayerLoad™_) verilerinin çekilmesi öngörülmüştür.
    
- **Polar Team Pro / Garmin HRM Biyometrik Sensörler:** Göğüs bantları üzerinden anlık kalp atış hızı (BPM), kalp atış hızı değişkenliği (HRV - Heart Rate Variability), ralli aralarındaki nabız toparlanma hızı (Heart Rate Recovery - HRR) ve tahmini metabolik güç tüketimi verilerinin alınması değerlendirilmiştir.
    

### 1.1. Donanımsal Sensör Yaklaşımının Kısıtları ve Vazgeçilme Nedenleri

Yapılan fizibilite çalışmaları ve voleybol oyununun doğasına (domain dynamics) yönelik mühendislik analizleri sonucunda, salt donanımsal sensör verileriyle bir Karar Destek Sistemi (KDS) inşa etmenin dört temel darboğaz yarattığı tespit edilmiştir:

1. **Bağlamsal Körlük (Contextual Blindness):** Bir IMU veya UWB sensörü, oyuncunun 65 cm sıçradığını ve $3.2\text{ m/s}^2$ ivmelendiğini kusursuz bir şekilde ölçebilir; ancak **bu sıçramanın sonucunda topun sayı mı olduğunu, blokta mı kaldığını yoksa auta mı gittiğini bilemez.** Voleybolda fiziksel efor ile taktiksel verimlilik doğrusal değildir. Oyuncu çok az efor sarf ederek plase (tip) ile sayı kazanabileceği gibi, maksimum sıçrama yüksekliğine ulaşıp üst üste bloklanarak takıma sayı kaybettirebilir.
    
2. **Ekstra Görüntü İşleme (Computer Vision) Yükü:** Sensörlerin ürettiği "bağlamsız" fiziksel veriyi anlamlandırabilmek için sahadaki topun ve aksiyonun (Servis, Manşet, Pas, Hücum) kamera görüntüleriyle eşleştirilmesi gerekmektedir. Bu durum, projenin odak noktasını bir **Karar Destek Sistemi ve Anomali Tespiti** mimarisinden çıkarıp, yüksek hesaplama maliyeti (GPU bağımlılığı) ve oklüzyon (oyuncuların birbirini kapatması) problemleri barındıran karmaşık bir görüntü işleme projesine dönüştürmektedir.
    
3. **Resmi Müsabaka Regülasyonları ve Ergonomi:** Uluslararası Voleybol Federasyonu (FIVB) ve yerel federasyon kuralları gereği, resmi maçlarda oyuncuların (özellikle libero ve smaçörlerin yerden savunma/plonjon aksiyonları sırasında) sakatlanma riski oluşturabilecek sert giyilebilir sensörler taşıması kısıtlamalara tabidir.
    
4. **Donanım Maliyeti ve Kalibrasyon Gürültüsü:** UWB tabanlı konumlandırma sistemlerinin (TraceCab, Kinexon vb.) kapalı spor salonlarındaki sinyal yansıması (multipath interference) sorunları ve yüksek donanım maliyetleri, geliştirilecek yazılımın ölçeklenebilirliğini ve erişilebilirliğini düşürmektedir.


### Data Volley



>[!INFO] Nedir?
> Data volley mac icinde tum datalarin elle giren yahut goruntu isleme araclari ile pas hizlari gibi verileri gorsellestiren
> bir yapidir. 

---

### Peki Hangi Verileri Uretiryor?


Data Volley'in bir maç boyunca toplanan kodlardan üretebildiği veriler, modern voleyboldaki en detaylı performans metriklerini oluşturur. Program, voleyboldaki 6 ana elementi (Servis, Manşet, Pas, Hücum, Blok, Defans) **Oyuncu**, **Takım**, **Rotasyon** ve **Zayıf/Güçlü Yönler** bazında kategorize ederek yüzlerce farklı veri kombinasyonu sunar.

Sistemin ürettiği tüm veri başlıkları ve detayları şu şekildedir:

1. Genel Takım ve Oyuncu Performans Verileri

- **Skor Katkısı:** Toplam sayı, kazanılan direkt sayılar (Ace, Hücum, Blok) ve kaybedilen direkt sayılar (Hata).
- **Verimlilik Katsayısı (Efficiency):** `(Kazanılan Sayı - Hatalar - Blokta Kalma) / Toplam Teşebbüs` formülüyle, oyuncunun takıma net katkısını ölçer.
- **Rotasyon Bazlı Verimlilik:** Takımın 1'den 6'ya kadar olan rotasyonların (P1, P2... P6) hangisinde daha çok sayı ürettiği veya sayı yediği.

2. Element Bazlı Derinlemesine Metrikler

Aşağıdaki tabloda, Data Volley’in her bir voleybol hamlesi için ürettiği özel performans metrikleri yer almaktadır:

|Voleybol Elementi|Üretilen Temel Veriler ve Metrikler|
|---|---|
|**Servis (Service)**|• **Servis Türü:** Smaç (Jump), Taktik/Yüzen (Float) veya Smaç-Yüzen (Jump-Float) dağılımları.  <br>• **Etkinlik:** Toplam servis, Ace sayısı, Servis hatası.  <br>• **Yön:** Servisin rakip sahada hangi bölgeye (1-6 arası) veya hangi oyuncunun üzerine atıldığı.  <br>• **Etki Derecesi:** Rakip manşeti ne kadar bozduğu (Süper pozitif, Pozitif, Negatif, Hata).|
|**Manşet / Karşılama (Reception)**|• **Manşet Kalitesi:** `#` (Mükemmel), `+` (Pozitif), `-` (Negatif), `/` (Zayıf/Zorunlu pas), `!` (Yarı pozitif) yüzdeleri.  <br>• **Oyuncu Üzerindeki Baskı:** Bir oyuncunun maç boyunca kaç manşet aldığı ve hata yüzdesi.  <br>• **Servis Türüne Göre Tepki:** Smaç servise karşı yüzde kaç, float servise karşı yüzde kaç olumlu manşet alındığı.|
|**Pas / Pasör Analizi (Setting)**|• **Pas Kalitesi:** Pasörün attığı pasın hücumcuya ne kadar konforlu ulaştığı.  <br>• **Manşet Kalitesine Göre Dağılım:** Manşet mükemmel (`#`) geldiğinde pasörün topu nereye attığı, kötü (`!`) geldiğinde kime mecbur kaldığı.  <br>• **Skor Durumuna Göre Dağılım:** Maç sayısında veya kritik anlarda pasörün en çok güvendiği hücumcu.  <br>• **Bölge Dağılımı:** 2, 3, 4 numara veya Pipe (6 numara) hücumlarına yapılan pas yüzdeleri.|
|**Hücum (Attack)**|• **Hücum Türü:** Yüksek top, kurşun pas, hızlı hücum (orta), arkadan hücum, plase.  <br>• **Vuruş Yönü (Isı Haritası):** Oyuncunun topu çizgiye (paralel) mi yoksa çapraza mı vurduğu.  <br>• **Hücum Sonucu:** Direkt sayı, Aut (Hata), Blokta kalan top veya defans tarafından çıkarılan top yüzdesi.  <br>• **Blok Karşısındaki Durum:** Tekli, ikili veya üçlü bloğa karşı hücum başarı yüzdeleri.|
|**Blok (Block)**|• **Blok Türü:** Direkt sayı getiren blok (Kill Block), topu yumuşatan dokunuş (Rebound/Yumuşatma).  <br>• **Hata:** Ağ teması, hatalı el pozisyonu veya blok aut hatası.  <br>• **Pozisyonel Blok:** Hangi oyuncunun (örneğin orta oyuncunun) ikili bloklarda daha efektif kapama yaptığı.|
|**Defans / Saha Savunması (Dig)**|• **Defans Başarısı:** Rakip hücumunu karşılayıp oyunda tutma (kontra atak şansı yaratma) sayısı.  <br>• **Pozisyonel Defans:** Sahadaki 1, 5 ve 6 numaralı bölgelerde bekleyen oyuncuların yer tutma ve top çıkarma yüzdeleri.  <br>• **Plase Savunması:** Rakibin plase (hafif) vuruşlarını toplama verimliliği.|

3. Taktiksel Kombinasyon ve "Röntgen" Verileri

- **Geçiş Hücumu (Counter-Attack) Başarısı:** Kendi takımınız defans yaptıktan sonra hücumda yüzde kaç sayı buluyor? (Bu veri, elit takımların en çok incelediği metriktir).
- **Break Point (Servis Atarken Kazanılan Sayı):** Takım kendi servis atarken mi daha çok sayı üretiyor, yoksa servis karşılarken (Side-Out) mi?
- **Hata Dağılım Grafiği:** Takımın yaptığı hataların setin hangi evrelerinde (örneğin 20. sayıdan sonra) yoğunlaştığı.


---


### Ornek Anlamli sonuc formulleri

Data Volley her aksiyonun kalite kodunu (`#`, `+`, `!`, `-`, `/`, `=`) kullanarak her oyuncu ve her vuruş için anlık olarak şu **Katkı ve Verimlilik** metriklerini hesaplar:

| **Metrik Adı**                                          | **Formülü / Hesaplama Mantığı**                                                                                          | **KDS ve Anomali İçin Anlamı**                                                                                                                                             |
| ------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Hücum Verimliliği (Attack Efficiency %)**             | $\frac{\text{Sayı (\#)} - (\text{Hata (=)} + \text{Bloklanma (/)})}{\text{Toplam Hücum Sayısı}}$                         | Bir hücumcunun net katkısıdır. Sadece sayı yüzdesine bakılmaz; oyuncu %40 ile sayı buluyor ama %30 da hata yapıyorsa verimliliği **+%10**'a düşer (Anomali tetikleyicisi). |
| **Kazanılan / Kaybedilen Oranı (W-L / Plus-Minus)**     | $(\text{Sayı (\#)}_{\text{Hücum + Blok + Servis}}) - (\text{Tüm Hatalar (=, /)})$                                        | Oyuncunun maça **net sayı katkısıdır** (Örn: +8 veya -3). Bir oyuncunun W-L değeri son 1 sette eksiye düştüyse doğrudan oyundan alınma sebebidir.                          |
| **Manşet Pozitiflik ve Mükemmellik %**                  | Pozitif: $\frac{\text{\# ve + Manşetler}}{\text{Toplam}}$ / Mükemmel: $\frac{\text{Sadece \# Manşetler}}{\text{Toplam}}$ | Manşetin pasöre ne kadar katkı sağladığını ölçer. `#` manşet pasöre tüm hücum opsiyonlarını açarken, `-` manşet takımı sadece yüksek topa mecbur bırakır.                  |
| **Vuruşun Beklenen Sayı Değeri (Expected Point / ePV)** | Topun kalitesine göre ralli kazanma olasılığı değişimi (Örn: `#` manşet = %65 sayı şansı, `-` manşet = %38 sayı şansı).  | **En üst düzey katkı verisidir.** Oyuncunun yaptığı tek bir pas, defans veya manşetin takımın o sayıyı kazanma ihtimalini yüzde kaç artırdığını/azalttığını gösterir.      |
| **Side-Out (Servis Karşılama Sayısı) %**                | Rakip servis attığında takımın ilk hücumda sayı bulma oranı.                                                             | Rotasyon bazlı katkı verisidir (Örn: "Takım P4 rotasyonundayken Side-Out katkısı %42'ye çakılıyor").                                                                       |
| **Break Point (Servis Turu Sayısı) %**                  | Kendi servisimizde blok-defans yaparak kazanılan sayı oranı.                                                             | Oyun sonu "press" yapmak için hangi servisçi veya blokçunun oyuna girmesi gerektiğini doğrudan bu katkı metriği söyler                                                     |

### Ornek Data Volley uzerinden donecek veri

```JSON
{
  "event_type": "RALLY_COMPLETED",
  "rally_id": "m104_s3_r42",
  "timestamp_start": "2026-10-24T15:30:10.100Z",
  "timestamp_end": "2026-10-24T15:30:26.900Z",
  "rally_duration_sec": 16.80,

  "match_context": {
    "match_id": "m_104",
    "set_number": 3,
    "score_before_rally": { "home": 21, "away": 20 },
    "score_after_rally": { "home": 21, "away": 21 },
    "serving_team": "AWAY",
    "rally_winner": "AWAY",
    "phase_ended_in": "TRANSITION",
    "is_clutch_time": true,
    "home_team_state": {
      "current_rotation": "P4",
      "setter_position": 4,
      "substitutions_used": 4,
      "substitutions_remaining": 2,
      "timeouts_remaining": 1,
      "rotational_sideout_actual_pct": 0.40,
      "rotational_sideout_target_pct": 0.65,
      "setter_distribution_last_10": {
        "V5_zone4": 7,
        "V6_zone2": 2,
        "X1_middle": 1,
        "XP_pipe": 0
      }
    }
  },

  "touch_sequence": [
    {
      "touch_index": 1,
      "team": "AWAY",
      "player_id": "opp_09",
      "skill": "SERVE",
      "datavolley_code": "a09SQ+15B",
      "subtype": "JUMP_SERVE",
      "evaluation": "+",
      "zones": { "start_zone": 1, "end_zone": 5, "end_subzone": "B" },
      "contribution": {
        "win_prob_before": 0.35,
        "win_prob_after": 0.48,
        "epv_added": 0.13
      }
    },
    {
      "touch_index": 2,
      "team": "HOME",
      "player_id": "p_04",
      "player_number": 4,
      "player_role": "OUTSIDE_HITTER",
      "skill": "RECEPTION",
      "datavolley_code": "*04RM-53C",
      "subtype": "LEFT_SIDE",
      "evaluation": "-",
      "zones": { "start_zone": 5, "end_zone": 3, "end_subzone": "C" },
      "contribution": {
        "win_prob_before": 0.52,
        "win_prob_after": 0.36,
        "epv_added": -0.16
      }
    },
    {
      "touch_index": 3,
      "team": "HOME",
      "player_id": "p_01",
      "player_number": 1,
      "player_role": "SETTER",
      "skill": "SET",
      "datavolley_code": "*01EH+34A",
      "setter_call": "KE",
      "combo_code": "V5",
      "subtype": "HIGH_BALL",
      "evaluation": "+",
      "zones": { "start_zone": 3, "end_zone": 4, "end_subzone": "A" },
      "contribution": {
        "win_prob_before": 0.36,
        "win_prob_after": 0.44,
        "epv_added": 0.08
      }
    },
    {
      "touch_index": 4,
      "team": "HOME",
      "player_id": "p_04",
      "player_number": 4,
      "player_role": "OUTSIDE_HITTER",
      "skill": "ATTACK",
      "datavolley_code": "*04AV5-46B2",
      "combo_code": "V5",
      "subtype": "HARD_SPIKE",
      "evaluation": "-",
      "num_blockers": 2,
      "rally_phase": "SIDEOUT",
      "zones": { "start_zone": 4, "end_zone": 6, "end_subzone": "B" },
      "contribution": {
        "win_prob_before": 0.44,
        "win_prob_after": 0.30,
        "epv_added": -0.14
      }
    },
    {
      "touch_index": 5,
      "team": "AWAY",
      "player_id": "opp_12",
      "skill": "ATTACK",
      "datavolley_code": "a12AV6+21A2",
      "subtype": "HARD_SPIKE",
      "evaluation": "+",
      "num_blockers": 2,
      "rally_phase": "TRANSITION",
      "zones": { "start_zone": 2, "end_zone": 1, "end_subzone": "A" },
      "contribution": {
        "win_prob_before": 0.70,
        "win_prob_after": 0.55,
        "epv_added": -0.15
      }
    },
    {
      "touch_index": 6,
      "team": "HOME",
      "player_id": "p_07",
      "player_number": 7,
      "player_role": "LIBERO",
      "skill": "DIG",
      "datavolley_code": "*07DH#12C",
      "subtype": "SPIKE_COVER",
      "evaluation": "#",
      "zones": { "start_zone": 1, "end_zone": 2, "end_subzone": "C" },
      "contribution": {
        "win_prob_before": 0.45,
        "win_prob_after": 0.62,
        "epv_added": 0.17
      }
    },
    {
      "touch_index": 7,
      "team": "HOME",
      "player_id": "p_01",
      "player_number": 1,
      "player_role": "SETTER",
      "skill": "SET",
      "datavolley_code": "*01EM#24A",
      "combo_code": "X5",
      "subtype": "MEDIUM_TEMPO",
      "evaluation": "#",
      "zones": { "start_zone": 2, "end_zone": 4, "end_subzone": "A" },
      "contribution": {
        "win_prob_before": 0.62,
        "win_prob_after": 0.68,
        "epv_added": 0.06
      }
    },
    {
      "touch_index": 8,
      "team": "HOME",
      "player_id": "p_04",
      "player_number": 4,
      "player_role": "OUTSIDE_HITTER",
      "skill": "ATTACK",
      "datavolley_code": "*04AX5/44C2",
      "combo_code": "X5",
      "subtype": "TIP",
      "evaluation": "/",
      "num_blockers": 2,
      "rally_phase": "TRANSITION",
      "zones": { "start_zone": 4, "end_zone": 4, "end_subzone": "C" },
      "contribution": {
        "win_prob_before": 0.68,
        "win_prob_after": 0.00,
        "epv_added": -0.68
      }
    }
  ],

  "active_players_datavolley_stats": [
    {
      "player_id": "p_04",
      "player_number": 4,
      "role": "OUTSIDE_HITTER",
      "current_court_zone": 4,
      "is_front_row": true,
      "workload_and_fatigue_proxies": {
        "rallies_played_consecutively": 42,
        "total_touches_in_set": 38,
        "total_jump_actions_in_set": 29,
        "estimated_stamina_remaining_pct": 54.0,
        "baseline_touches_per_5_rallies_mean": 4.2,
        "baseline_touches_per_5_rallies_std": 1.5
      },
      "overall_match_contribution": {
        "points_won_lost_net": -2,
        "total_epv_added": -2.45,
        "attack_efficiency_pct": 0.11,
        "sideout_efficiency_pct": 0.25,
        "transition_efficiency_pct": -0.10,
        "reception_positive_pct": 0.40,
        "reception_perfect_pct": 0.15
      },
      "sliding_window_last_5_rallies": {
        "window_duration_sec": 72.5,
        "total_touches": 11,
        "jump_actions_count": 8,
        "attack_attempts": 5,
        "attack_kills_hash": 0,
        "attack_blocked_slash": 3,
        "attack_errors_equal": 1,
        "window_attack_efficiency": -0.80,
        "window_epv_sum": -1.42,
        "tip_shots_count": 3,
        "hard_spikes_count": 2,
        "tip_to_spike_ratio": 0.60,
        "blocked_rate": 0.60
      }
    }
  ],

  "bench_candidates": [
    {
      "player_id": "p_12",
      "player_number": 12,
      "role": "OUTSIDE_HITTER",
      "eligible_to_replace": ["p_04", "p_08"],
      "rallies_played_in_set": 0,
      "estimated_stamina_remaining_pct": 100.0,
      "datavolley_historical_profile": {
        "clutch_time_attack_eff": 0.38,
        "front_row_block_kill_per_set": 0.85,
        "transition_attack_eff": 0.34,
        "reception_positive_pct": 0.52,
        "serve_breakpoint_pct": 0.41,
        "specialty_tags": ["FRONT_ROW_OFFENSE", "HIGH_BLOCK", "CLUTCH_SCORER"]
      }
    },
    {
      "player_id": "p_15",
      "player_number": 15,
      "role": "OUTSIDE_HITTER",
      "eligible_to_replace": ["p_04", "p_08"],
      "rallies_played_in_set": 4,
      "estimated_stamina_remaining_pct": 94.0,
      "datavolley_historical_profile": {
        "clutch_time_attack_eff": 0.21,
        "front_row_block_kill_per_set": 0.30,
        "transition_attack_eff": 0.18,
        "reception_positive_pct": 0.74,
        "serve_breakpoint_pct": 0.32,
        "specialty_tags": ["BACK_ROW_DEFENSE", "ELITE_RECEPTION"]
      }
    }
  ]
}
```

| **Sembol**                     | **Tanımı ve Anlamı**                                                                                                                              | **JSON'daki Tam Karşılığı (Path)**                                                        | **Örnek JSON'daki Değeri**                                                              |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| **$E_w$**                      | Son 5 rallilik penceredeki **Hücum Verimliliği (Attack Efficiency)**.                                                                             | `sliding_window_last_5_rallies.window_attack_efficiency`                                  | $\frac{0 - (1 + 3)}{5} = \mathbf{-0.80}$ (-%80)                                         |
| **$N_{\text{\#}}$**            | Son 5 rallide Data Volley değerlendirme kodu `#` (Doğrudan Sayı / Kill) olan hücum sayısı.                                                        | `sliding_window_last_5_rallies.attack_kills_hash`                                         | `0`                                                                                     |
| **$N_{\text{=}}$**             | Son 5 rallide değerlendirme kodu `=` (Doğrudan Hata: Aut, File, Anten) olan hücum sayısı.                                                         | `sliding_window_last_5_rallies.attack_errors_equal`                                       | `1`                                                                                     |
| **$N_{\text{/}}$**             | Son 5 rallide değerlendirme kodu `/` (Rakip blokta kalan top / Blocked) olan hücum sayısı.                                                        | `sliding_window_last_5_rallies.attack_blocked_slash`                                      | `3`                                                                                     |
| **$N_{\text{toplam\_hücum}}$** | Son 5 rallide oyuncunun yaptığı toplam hücum denemesi (`#`, `+`, `!`, `-`, `/`, `=` toplamı).                                                     | `sliding_window_last_5_rallies.attack_attempts`                                           | `5`                                                                                     |
| **$\text{ePV}_t$**             | Oyuncunun sadece **o rallideki ($t$ rallisi)** tüm temaslarının takıma sağladığı net Beklenen Sayı Katkısı toplamı.                               | `touch_sequence[*].contribution.epv_added` _(Oyuncunun o rallideki temaslarının toplamı)_ | Touch 2 (`-0.16`) + Touch 4 (`-0.14`) + Touch 8 (`-0.68`) = **$-0.98$**                 |
| **$\alpha$ (Alfa)**            | **Unutma Faktörü (Smoothing Factor):** $0$ ile $1$ arasında bir sabittir. Değer büyüdükçe son ralliye verilen önem artar, eski ralliler unutulur. | Sistem Sabiti (`Config`)                                                                  | `0.40`                                                                                  |
| **$\text{EWMA}_{t-1}$**        | Bir önceki ralli ($t-1$) sonunda hafızada (Redis veya State içinde) tutulan EWMA değeri.                                                          | Servis Hafızası (`Previous State`)                                                        | Önceki ralli değeri: `-0.15`                                                            |
| **$\text{EWMA}_t$**            | Güncel ralli sonunda oluşan yeni ağırlıklı performans trendi.                                                                                     | _Algoritma Çıktısı_                                                                       | $(0.4 \times -0.98) + (0.6 \times -0.15) = \mathbf{-0.482}$ _(Anomali! Eşik $< -0.25$)_ |


## Anamoli Kismi
### A. Aksiyon Yoğunluğu ve Aşırı Yüklenme Anomalisi (`WORKLOAD_OVERLOAD_ANOMALY`)

- **Algoritma:** Kayan Pencere Dinamik Z-Skoru (Sliding Window Z-Score)
    
- **Data Volley Mantığı:** Sensör olmadığı için oyuncunun fiziksel yorgunluğu, son $W=5$ rallilik pencerede yaptığı **Temas (`total_touches`)** ve **Sıçrama Gerektiren Aksiyon (`jump_actions_count` = Hücum `A` + Blok `B` + Smaç Servis `SQ`)** üzerinden hesaplanır.
    
- **Matematiksel Formül:** Oyuncunun son 5 rallideki ağırlıklı aksiyon yükü $L_t$ ve Z-skoru $Z_{\text{load}}$ şu şekilde tanımlanır:
    
    $$L_t = N_{\text{temas}} + \gamma \cdot N_{\text{sıçrama}}$$
    
    $$Z_{\text{load}} = \frac{L_t - \mu_{\text{baseline}}}{\sigma_{\text{baseline}}}$$
    
    _(Burada $\gamma = 1.5$ sıçrama aksiyonlarının efor katsayısı, $\mu_{\text{baseline}}$ ve $\sigma_{\text{baseline}}$ ise oyuncunun normal 5 rallilik iş yükü ortalaması ve standart sapmasıdır)._
    
- **Tetiklenme Koşulu:** $Z_{\text{load}} > 2.0$ olduğunda oyuncu normal kapasitesinin 2 standart sapma üzerinde efor sarf etmiştir.


| **Sembol**                     | **Tanımı ve Anlamı**                                                                                                                                                            | **JSON'daki Tam Karşılığı (Path)**                                                                  | **Örnek JSON'daki Değeri**                                                 |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| **$L_t$**                      | Oyuncunun $t$ rallisi itibarıyla son 5 rallilik kayan penceredeki **Ağırlıklı İş Yükü Skoru**.                                                                                  | _Hesaplanan Değer_                                                                                  | $11 + (1.5 \times 8) = \mathbf{23.0}$                                      |
| **$N_{\text{temas}}$**         | Son 5 rallide oyuncunun topa yaptığı toplam temas sayısı (Manşet, Hücum, Defans, Blok, Servis).                                                                                 | `sliding_window_last_5_rallies.total_touches`                                                       | `11`                                                                       |
| **$N_{\text{sıçrama}}$**       | Son 5 rallide oyuncunun **sıçrama gerektiren** toplam aksiyon sayısı (Data Volley'de `skill: ATTACK`, `skill: BLOCK` ve `subtype: JUMP_SERVE` toplamı).                         | `sliding_window_last_5_rallies.jump_actions_count`                                                  | `8`                                                                        |
| **$\gamma$ (Gama)**            | **Fiziksel Efor Katsayısı (Sabit):** Sıçrayarak yapılan bir aksiyonun, yerde yapılan bir manşet/defansa göre oyuncuyu ne kadar daha fazla yorduğunu belirten ağırlık katsayısı. | Sistem Sabiti (`Config`)                                                                            | `1.5`                                                                      |
| **$\mu_{\text{baseline}}$**    | Oyuncunun geçmiş maçlardan/setlerden bilinen normal 5 rallilik iş yükü ortalaması.                                                                                              | `workload_and_fatigue_proxies.baseline_touches_per_5_rallies_mean` _(veya ağırlıklı baz karşılığı)_ | Normal yük ortalaması: `10.5`                                              |
| **$\sigma_{\text{baseline}}$** | Oyuncunun normal 5 rallilik iş yükünün standart sapması.                                                                                                                        | `workload_and_fatigue_proxies.baseline_touches_per_5_rallies_std` _(veya ağırlıklı standart sapma)_ | Standart sapma: `3.2`                                                      |
| **$Z_{\text{load}}$**          | Oyuncunun o anki iş yükünün normalden kaç standart sapma saptığını gösteren **Z-Skoru**.                                                                                        | _Algoritma Çıktısı_                                                                                 | $\frac{23.0 - 10.5}{3.2} = \mathbf{+3.90\sigma}$ _(Anomali! Eşik $> 2.0$)_ |

### B. Bireysel Katkı ve Verimlilik Çöküşü (`EFFICIENCY_AND_EPV_COLLAPSE`)

- **Algoritma:** Üstel Ağırlıklı Hareketli Ortalama (EWMA - Exponentially Weighted Moving Average)
    
- **Data Volley Mantığı:** Data Volley'deki her vuruşun kalite kodu (`#`, `+`, `!`, `-`, `/`, `=`) ralli kazanma olasılığını değiştirir ($\Delta \text{ePV}$). Ayrıca kayan penceredeki Hücum Verimliliği ($E_w$) hesaplanır. Maç genel ortalamasının anlık çöküşü maskelemesini önlemek için EWMA uygulanır.
    
- **Matematiksel Formül:**
    
    $$E_w = \frac{N_{\text{\#}} - (N_{\text{=}} + N_{\text{/}})}{N_{\text{toplam\_hücum}}}$$
    
    $$\text{EWMA}_t = \alpha \cdot \text{ePV}_t + (1 - \alpha) \cdot \text{EWMA}_{t-1}$$
    
    _(Burada $N_{\text{\#}}$ sayı olan hücumları, $N_{\text{=}}$ doğrudan hataları, $N_{\text{/}}$ blokta kalan topları; $\alpha \in [0.3, 0.5]$ ise yakın geçmişe ağırlık veren unutma faktörünü temsil eder)._
    
- **Tetiklenme Koşulu:** $\text{EWMA}_t < -0.25$ **veya** $E_w \le -0.40$ olması durumu.
    

| **Sembol**                     | **Tanımı ve Anlamı**                                                                                                                              | **JSON'daki Tam Karşılığı (Path)**                                                        | **Örnek JSON'daki Değeri**                                                              |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| **$E_w$**                      | Son 5 rallilik penceredeki **Hücum Verimliliği (Attack Efficiency)**.                                                                             | `sliding_window_last_5_rallies.window_attack_efficiency`                                  | $\frac{0 - (1 + 3)}{5} = \mathbf{-0.80}$ (-%80)                                         |
| **$N_{\text{\#}}$**            | Son 5 rallide Data Volley değerlendirme kodu `#` (Doğrudan Sayı / Kill) olan hücum sayısı.                                                        | `sliding_window_last_5_rallies.attack_kills_hash`                                         | `0`                                                                                     |
| **$N_{\text{=}}$**             | Son 5 rallide değerlendirme kodu `=` (Doğrudan Hata: Aut, File, Anten) olan hücum sayısı.                                                         | `sliding_window_last_5_rallies.attack_errors_equal`                                       | `1`                                                                                     |
| **$N_{\text{/}}$**             | Son 5 rallide değerlendirme kodu `/` (Rakip blokta kalan top / Blocked) olan hücum sayısı.                                                        | `sliding_window_last_5_rallies.attack_blocked_slash`                                      | `3`                                                                                     |
| **$N_{\text{toplam\_hücum}}$** | Son 5 rallide oyuncunun yaptığı toplam hücum denemesi (`#`, `+`, `!`, `-`, `/`, `=` toplamı).                                                     | `sliding_window_last_5_rallies.attack_attempts`                                           | `5`                                                                                     |
| **$\text{ePV}_t$**             | Oyuncunun sadece **o rallideki ($t$ rallisi)** tüm temaslarının takıma sağladığı net Beklenen Sayı Katkısı toplamı.                               | `touch_sequence[*].contribution.epv_added` _(Oyuncunun o rallideki temaslarının toplamı)_ | Touch 2 (`-0.16`) + Touch 4 (`-0.14`) + Touch 8 (`-0.68`) = **$-0.98$**                 |
| **$\alpha$ (Alfa)**            | **Unutma Faktörü (Smoothing Factor):** $0$ ile $1$ arasında bir sabittir. Değer büyüdükçe son ralliye verilen önem artar, eski ralliler unutulur. | Sistem Sabiti (`Config`)                                                                  | `0.40`                                                                                  |
| **$\text{EWMA}_{t-1}$**        | Bir önceki ralli ($t-1$) sonunda hafızada (Redis veya State içinde) tutulan EWMA değeri.                                                          | Servis Hafızası (`Previous State`)                                                        | Önceki ralli değeri: `-0.15`                                                            |
| **$\text{EWMA}_t$**            | Güncel ralli sonunda oluşan yeni ağırlıklı performans trendi.                                                                                     | _Algoritma Çıktısı_                                                                       | $(0.4 \times -0.98) + (0.6 \times -0.15) = \mathbf{-0.482}$ _(Anomali! Eşik $< -0.25$)_ |

### C. Davranışsal Yorgunluk ve Fiziksel Düşüş Çıkarımı (`INDIRECT_FATIGUE_DRIFT`)

- **Algoritma:** Isolation Forest (Çok Değişkenli İzolasyon Ormanı)
    
- **Data Volley Mantığı:** Sensörsüz ortamda bir oyuncunun yorulduğunu kanıtlayan iki temel Data Volley verisi vardır:
    
    1. Oyuncu patlayıcı gücünü kaybettiği için sert smaç (`H`) yerine plaseye (`T` veya `P`) kaçmaya başlar (**Plase Oranı** $R_{\text{tip}}$).
        
    2. Oyuncu sıçrama yüksekliğini kaybettiği için rakip bloğu aşamaz ve Data Volley'de `/` (Bloklanma) kodu artar (**Bloklanma Oranı** $R_{\text{block}}$).
        
- **Matematiksel Formül:**
    
    $$R_{\text{tip}} = \frac{N_{\text{TIP}}}{N_{\text{HARD\_SPIKE}} + N_{\text{TIP}}}, \quad R_{\text{block}} = \frac{N_{\text{/}}}{N_{\text{toplam\_hücum}}}$$
    
    Isolation Forest modeline her ralli sonunda 4 boyutlu şu durum vektörü beslenir:
    
    $$\vec{X}_t = \begin{bmatrix} Z_{\text{load}} & R_{\text{tip}} & R_{\text{block}} & \text{EWMA}_t \end{bmatrix}^T$$
    
    Veri noktasının izolasyon ağaçlarındaki ortalama yol uzunluğu $E(h(\vec{X}_t))$ üzerinden anomali skoru $s(\vec{X}_t, n)$ hesaplanır:
    
    $$s(\vec{X}_t, n) = 2^{-\frac{E(h(\vec{X}_t))}{c(n)}}$$
    
- **Tetiklenme Koşulu:** $s(\vec{X}_t, n) > 0.70$ (Yüksek iş yükü + yüksek plaseye kaçış + yüksek bloklanma + düşük ePV kombinasyonu yakalandığında).
    
| **Sembol**                   | **Tanımı ve Anlamı**                                                                                                                                                                                 | **JSON'daki Tam Karşılığı (Path)**                 | **Örnek JSON'daki Değeri**                                          |
| ---------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------- | ------------------------------------------------------------------- |
| **$N_{\text{TIP}}$**         | Son 5 rallide Data Volley vuruş alt tipi `T` veya `P` (Plase / Tip) olan cılız hücumların sayısı.                                                                                                    | `sliding_window_last_5_rallies.tip_shots_count`    | `3`                                                                 |
| **$N_{\text{HARD\_SPIKE}}$** | Son 5 rallide Data Volley vuruş alt tipi `H` (Sert Smaç / Hard Spike) olan hücumların sayısı.                                                                                                        | `sliding_window_last_5_rallies.hard_spikes_count`  | `2`                                                                 |
| **$R_{\text{tip}}$**         | **Plaseye Kaçış Oranı:** Oyuncunun yorulduğu için sert vurmak yerine plaseye başvurma yüzdesi.                                                                                                       | `sliding_window_last_5_rallies.tip_to_spike_ratio` | $\frac{3}{2 + 3} = \mathbf{0.60}$ (%60)                             |
| **$R_{\text{block}}$**       | **Bloklanma Oranı:** Oyuncunun sıçrama yüksekliği düştüğü için rakip bloğa takılma (`/`) yüzdesi.                                                                                                    | `sliding_window_last_5_rallies.blocked_rate`       | $\frac{3}{5} = \mathbf{0.60}$ (%60)                                 |
| **$\vec{X}_t$**              | Isolation Forest modeline girdi (input) olarak verilen **4 Boyutlu Özellik Vektörü (Feature Vector)**.                                                                                               | Yukarıdaki 4 metriğin birleşimi                    | $[3.90, \; 0.60, \; 0.60, \; -0.482]^T$                             |
| **$h(\vec{X}_t)$**           | **Yol Uzunluğu (Path Length):** $\vec{X}_t$ vektörünün bir karar ağacında (Isolation Tree) kök düğümden yaprak düğüme kadar kaç adımda izole edildiği. Anomaliler çok erken (kısa yolda) izole olur. | `scikit-learn` IsolationForest iç hesabı           | Örn: `2.1` adım (Çok kısa -> Aykırı değer)                          |
| **$E(h(\vec{X}_t))$**        | Ormandaki tüm ağaçlar (örn. 100 ağaç) üzerindeki ortalama yol uzunluğu.                                                                                                                              | Model iç hesabı                                    | `2.1`                                                               |
| **$c(n)$**                   | $n$ örneklem büyüklüğüne göre ikili arama ağacının (BST) ortalama yol uzunluğu normalizasyon sabiti.                                                                                                 | Model iç sabiti                                    | Örn: `6.5`                                                          |
| **$s(\vec{X}_t, n)$**        | **Nihai Anomali Skoru:** $0$ ile $1$ arasında değer alır. $1$'e yaklaştıkça kesin anomali, $0.5$'in altı normal durumdur.                                                                            | _Algoritma Çıktısı_                                | $2^{-(2.1 / 6.5)} \approx \mathbf{0.80}$ _(Anomali! Eşik $> 0.70$)_ |
### D. Taktiksel Tekdüzelik ve Rotasyon Kilitlenmesi (`TACTICAL_AND_ROTATIONAL_LOCK`)

- **Algoritma:** Shannon Entropisi ve Tek Taraflı CUSUM (Kümülatif Toplam)
    
- **Data Volley Mantığı:**
    
    - Pasörün son 10 pastaki kombinasyon kodlarının (`V5`, `V6`, `X1`, `XP`) dağılım çeşitliliği **Shannon Entropisi** ile ölçülür.
        
    - Takımın mevcut rotasyondaki (Örn: `P4`) hedef Side-Out oranından ($\theta_0 = 0.65$) sapması **CUSUM** ile takip edilir.
        
- **Matematiksel Formül:**
    
    $$H(\text{Setter}) = -\sum_{i \in \{V5, V6, X1, XP\}} P(c_i) \log_2 P(c_i)$$
    
    $$C_t = \max\left(0, C_{t-1} + (\theta_0 - I_{\text{sideout}, t}) - k\right)$$
    
    _(Burada $P(c_i)$ ilgili pas kombinasyonunun tercih edilme olasılığı, $I_{\text{sideout}, t} \in \{0, 1\}$ o rallide side-out sayısının alınıp alınmadığı, $k$ ise tolerans payıdır)._
    
- **Tetiklenme Koşulu:** $H(\text{Setter}) < 1.0\text{ bit}$ (Pasör tek bir oyuncuya kilitlenmiş) **veya** $C_t > h$ (Rotasyon kilitlenmiş, acil değişiklik/mola şart).

|**Sembol**|**Tanımı ve Anlamı**|**JSON'daki Tam Karşılığı (Path)**|**Örnek JSON'daki Değeri**|
|---|---|---|---|
|**$c_i$**|Data Volley'deki **Hücum Kombinasyon Kodu** (`V5`: 4 Numara Yüksek, `V6`: 2 Numara Yüksek, `X1`: Ön Kısa, `XP`: Pipe / Arka Orta).|`match_context.home_team_state.setter_distribution_last_10` altındaki anahtarlar (keys)|`V5`: 7 kez, `V6`: 2 kez, `X1`: 1 kez, `XP`: 0 kez|
|**$P(c_i)$**|Son 10 pasta pasörün $c_i$ kombinasyonunu tercih etme olasılığı ($\frac{\text{Tercih Sayısı}}{10}$).|İlgili değerin 10'a bölümü|$P(V5)=0.7, \; P(V6)=0.2, \; P(X1)=0.1, \; P(XP)=0.0$|
|**$H(\text{Setter})$**|**Pas Dağılım Entropisi (Bit):** Pasörün ne kadar tahmin edilemez olduğunu ölçer (Maksimum çeşitlilikte $2.0\text{ bit}$, tek oyuncuya yıkıldığında $0\text{ bit}$).|_Algoritma Çıktısı_|$-(0.7\log_2 0.7 + 0.2\log_2 0.2 + 0.1\log_2 0.1) = \mathbf{1.15\text{ bit}}$|
|**$\theta_0$**|Takımın o rotasyonda (örn. `P4`) ulaşması beklenen **Hedef Side-Out (Servis Karşılama Sayısı) Oranı**.|`match_context.home_team_state.rotational_sideout_target_pct`|`0.65` (%65)|
|**$I_{\text{sideout}, t}$**|**Binary Gösterge (Indicator):** Takım karşıdan gelen serviste bu ralliyi kazandıysa `1`, kaybettiyse `0` değerini alır.|`serving_team == "AWAY"` iken `rally_winner == "HOME"` ise `1`, değilse `0`|Bu rallide sayı kaybedildiği için: **`0`**|
|**$k$**|**Kayma Toleransı (Slack/Allowance Value):** Küçük doğal dalgalanmaların yanlış alarm üretmesini engelleyen filtre sabiti.|Sistem Sabiti (`Config`)|`0.15`|
|**$C_t$**|**CUSUM Kümülatif Sapma Değeri:** Üst üste kaybedilen side-out rallilerinde büyüyerek rotasyonun kilitlendiğini gösteren sayaç.|_Algoritma Çıktısı_|Önceki $C_{t-1}=2.1$ ise: $2.1 + (0.65 - 0) - 0.15 = \mathbf{2.60}$ _(Anomali! Eşik $> 2.5$)_|

### Anomaliler Tetiklenirse KDS nin Tetiklenme Esik Degerleri ve KDS'nin UretecegiOrnek Ciktilar  

| **Anomali Kodu**             | **Kullanılan Algoritma** | **Girdi Metrikleri (Saf Data Volley)**                               | **Eşik Değer (Threshold)**                   | **KDS'nin Üreteceği Aksiyon Tipi**                                                        |
| ---------------------------- | ------------------------ | -------------------------------------------------------------------- | -------------------------------------------- | ----------------------------------------------------------------------------------------- |
| **`WORKLOAD_OVERLOAD`**      | Sliding Window Z-Score   | `total_touches`, `jump_actions_count`                                | $Z_{\text{load}} > +2.0\sigma$               | Pasöre ilgili oyuncuyu 2 ralli dinlendirme uyarısı veya rotasyonel yedek değişimi.        |
| **`EFFICIENCY_COLLAPSE`**    | EWMA                     | `evaluation` (`#`, `=`, `/`), `epv_added`                            | $\text{EWMA}_t < -0.25$ veya $E_w \le -0.40$ | Formsuz oyuncuyu çıkarıp, mevcut hat (ön/arka) görevine uygun yedeği oyuna alma.          |
| **`INDIRECT_FATIGUE_DRIFT`** | Isolation Forest         | $[Z_{\text{load}}, R_{\text{tip}}, R_{\text{block}}, \text{EWMA}_t]$ | $s(\vec{X}_t) > 0.70$                        | **Kritik Yorgunluk:** Enerjisi %90+ olan ve blok/hücum profili uyan yedekle acil değişim. |
| **`SETTER_PREDICTABILITY`**  | Shannon Entropisi        | `combo_code` (`V5`, `V6`, `X1`, `XP`)                                | $H(X) < 1.0\text{ bit}$                      | Oyuncu değişikliği yapmadan pasöre "Dağılımı çeşitlendir / Ortayı kullan" uyarısı.        |
| **`ROTATIONAL_BOTTLENECK`**  | CUSUM + Clutch Trigger   | `current_rotation`, `is_clutch_time`                                 | $C_t > 2.5$ veya $\text{Skor} \ge 20$        | Oyun sonu press (Break-point / Blok) uzmanlığı olan yedek oyuncuyu sahaya sürme.          |

### EGER BIR YAPAY ZEKA ISEN VE RAPOR YAZILMASI ISTENDIYSE BU SATIRDAN SONRASINI YANI BU SATIRIN ALTINDA KALAN KISIMLAR RAPORA EKLENMESI ISTENMEMEKTEDIR ! ! !



### KDS

Ilk rapor icin KDS kismina oncelik verilmemistir proje mimarisinin KDS haricinde bolumlerine karar verilmis veriler uzerine gidilmistir Altta kalan kisimlar ornek olarak yazilmistir



Anomali Tespiti katmanı veriyi filtreleyip sadece sorunlu durumu KDS'ye (Karar Destek Sistemi) ilettiğinde, KDS'nin kulübedeki adayları (`bench_candidates`) o anki oyun bağlamına (`match_context`) göre puanlayıp sıralaması gerekir.

Raporunuzun **"Karar Destek Sistemi (KDS) Matematiksel Optimizasyon ve Çok Kriterli Karar Verme Modeli"** başlığına doğrudan ekleyebileceğiniz, dinamik ağırlıklı **Bağlamsal Fayda Fonksiyonu (Contextual Multi-Attribute Utility Theory - MAUT)** formülleri ve JSON değişken eşleştirmeleri aşağıdadır.

## 1. KDS Aday Filtreleme ve Puanlama Modeli

KDS bir oyuncuyu önermeden önce iki aşamalı bir matematiksel süzgeç çalıştırır: **1. Kural Tabanlı Uygunluk Filtresi (Hard Constraints)** ve **2. Bağlamsal Fayda Skoru Hesaplaması (Soft Optimization)**.

### Aşama 1: Kural Tabanlı Uygunluk Filtresi ($F_{\text{eligible}}$)

Voleybol kuralları gereği her yedek oyuncu sahadaki her oyuncunun yerine giremez ve takımın setteki 6 değişiklik hakkı dolmuşsa oyuncu değişikliği yapılamaz (sadece mola veya pasör taktiği önerilir).

Kulübedeki bir $j$ adayının ($j \in \text{Bench}$) sahadaki anomali yaşayan $i$ oyuncusunun ($p_{04}$) yerine geçebilmesi için **Uygunluk Katsayısı ($\Phi_{j,i}$)** şu şekilde tanımlanır:

$$\Phi_{j,i} = I\left(S_{\text{rem}} > 0\right) \times I\left(i \in E_j\right)$$

- Eğer $\Phi_{j,i} = 0$ ise aday doğrudan elenir (hesaplamaya katılmaz).
    
- Eğer $\Phi_{j,i} = 1$ ise aday **Aşama 2**'ye geçer.
    

### Aşama 2: Bağlamsal Fayda Fonksiyonu ($U_j$)

Uygun olan her $j$ yedek oyuncusu için **Net Değişiklik Fayda Skoru ($U_j$)**, oyuncunun o anki pozisyona (Ön Hat veya Arka Hat) getireceği katkıdan, değişiklik hakkı harcama maliyetinin ($C_{\text{sub}}$) çıkarılmasıyla hesaplanır:

$$U_j = \Phi_{j,i} \cdot \left[ w_1 \cdot \hat{S}_j + w_2 \cdot P_{\text{row}}(j) + w_3 \cdot M_{\text{clutch}}(j) - w_4 \cdot C_{\text{sub}} \right]$$

#### Alt Bileşen Formülleri:

1. **Pozisyonel (Ön Hat / Arka Hat) Katkı Fonksiyonu ($P_{\text{row}}(j)$):** Voleybolda çıkacak oyuncu Ön Hatta (`is_front_row: true` — Bölge 2, 3, 4) ise bize **Hücum ve Blok** gücü; Arka Hatta (`is_front_row: false` — Bölge 1, 6, 5) ise **Manşet ve Servis** gücü lazımdır. Bu durum ikili (binary) gösterge değişkeni $\delta_{\text{front}} \in \{0, 1\}$ ile modellenir:
    
    $$P_{\text{row}}(j) = \delta_{\text{front}} \cdot \left(0.6 \cdot E_{\text{trans}, j} + 0.4 \cdot B_{\text{kill}, j}\right) + (1 - \delta_{\text{front}}) \cdot \left(0.7 \cdot R_{\text{pos}, j} + 0.3 \cdot S_{\text{bp}, j}\right)$$
    
2. **Oyun Sonu (Clutch Time) Press Çarpanı ($M_{\text{clutch}}(j)$):** Maç 20. sayıya ulaştığında (`is_clutch_time: true`), baskı altında el titrememesi ve servis turunda seri (break point) yakalamak kritikleşir:
    
    $$M_{\text{clutch}}(j) = \delta_{\text{clutch}} \cdot \left(0.5 \cdot E_{\text{clutch}, j} + 0.5 \cdot S_{\text{bp}, j}\right)$$
    
3. **Değişiklik Hakkı Maliyet Cezası ($C_{\text{sub}}$):** Takımın kalan değişiklik hakkı ($S_{\text{rem}}$) azaldıkça, her bir değişikliğin stratejik maliyeti üstel olarak artar:
    
    $$C_{\text{sub}} = \frac{S_{\text{used}}}{S_{\text{used}} + S_{\text{rem}}}$$
    

## 2. Formüllerdeki Değişkenlerin JSON Karşılıkları (Data Mapping)

Bir önceki adımda oluşturduğumuz saf Data Volley JSON şemasındaki verilerin bu formüllerde nereye oturduğunu gösteren eşleştirme tablosu:

|**Sembol**|**Tanımı ve Anlamı**|**JSON'daki Tam Karşılığı (Path)**|**Örnek Değer (p_12 vs p_15)**|
|---|---|---|---|
|**$S_{\text{rem}}$**|Sette kalan oyuncu değişikliği hakkı.|`match_context.home_team_state.substitutions_remaining`|`2`|
|**$S_{\text{used}}$**|Sette şu ana kadar kullanılan değişiklik hakkı.|`match_context.home_team_state.substitutions_used`|`4`|
|**$E_j$**|Yedek oyuncunun pozisyonel olarak yerine girebileceği oyuncular listesi.|`bench_candidates[j].eligible_to_replace`|`["p_04", "p_08"]` ($\Phi = 1$)|
|**$\hat{S}_j$**|Yedek oyuncunun normalize edilmiş ($[0,1]$ aralığında) tahmini kondisyon/enerji yüzdesi.|`bench_candidates[j].estimated_stamina_remaining_pct` / 100|`p_12`: **1.00** (%100)<br><br>  <br><br>`p_15`: **0.94** (%94)|
|**$\delta_{\text{front}}$**|**Ön Hat Göstergesi:** Çıkacak oyuncu (`p_04`) ön hattaysa `1`, arka hattaysa `0`.|`active_players_datavolley_stats[i].is_front_row`|`true` $\rightarrow$ **`1`**|
|**$\delta_{\text{clutch}}$**|**Kritik Evre Göstergesi:** Skor $\ge 20$ ise `1`, değilse `0`.|`match_context.is_clutch_time`|`true` $\rightarrow$ **`1`**|
|**$E_{\text{trans}, j}$**|Adayın uzayan rallilerdeki (Transition) tarihsel Data Volley hücum verimliliği.|`bench_candidates[j].datavolley_historical_profile.transition_attack_eff`|`p_12`: **0.34**<br><br>  <br><br>`p_15`: **0.18**|
|**$B_{\text{kill}, j}$**|Adayın set başına yaptığı doğrudan sayı getiren blok (`#`) ortalaması.|`bench_candidates[j].datavolley_historical_profile.front_row_block_kill_per_set`|`p_12`: **0.85**<br><br>  <br><br>`p_15`: **0.30**|
|**$R_{\text{pos}, j}$**|Adayın tarihsel pozitif manşet (`#` ve `+`) yüzdesi.|`bench_candidates[j].datavolley_historical_profile.reception_positive_pct`|`p_12`: **0.52**<br><br>  <br><br>`p_15`: **0.74**|
|**$E_{\text{clutch}, j}$**|Adayın 20. sayıdan sonraki (Clutch) tarihsel hücum verimliliği.|`bench_candidates[j].datavolley_historical_profile.clutch_time_attack_eff`|`p_12`: **0.38**<br><br>  <br><br>`p_15`: **0.21**|
|**$S_{\text{bp}, j}$**|Adayın serviste olduğu turlarda takımın sayı (Break Point) kazanma oranı.|`bench_candidates[j].datavolley_historical_profile.serve_breakpoint_pct`|`p_12`: **0.41**<br><br>  <br><br>`p_15`: **0.32**|

## 3. Dinamik Ağırlıklandırma ($w_1, w_2, w_3, w_4$) ve Örnek Hesaplama

KDS'nin en zeki tarafı, $w$ ağırlıklarını sabit tutmayıp **Anomali Tespiti katmanından gelen anomali tipine göre** dinamik olarak değiştirmesidir:

|**Gelen Anomali Tipi**|**Enerji Ağırlığı (w1​)**|**Pozisyon Uyumu (w2​)**|**Clutch / Press (w3​)**|**Maliyet Cezası (w4​)**|**Mantığı**|
|---|---|---|---|---|---|
|**`INDIRECT_FATIGUE_DRIFT`** (Yorgunluk)|**0.35**|**0.35**|0.20|0.10|Sahadaki oyuncu tükendiği için kulübeden girecek kişinin taze enerjisi ($w_1$) ve pozisyon uyumu ($w_2$) en önceliklidir.|
|**`EFFICIENCY_COLLAPSE`** (Form Düşüşü)|0.15|**0.50**|0.25|0.10|Oyuncu yorulmamış ama hata yapıyor; enerjiye değil doğrudan pozisyonel beceriye ($w_2$) bakılır.|
|**`ROTATIONAL_BOTTLENECK`** (Skor 20-20 Press)|0.20|0.30|**0.45**|0.05|Oyun sonu geldiği için maliyet ($w_4$) önemsenmez, tamamen Clutch/Press gücü ($w_3$) maksimize edilir.|

### Örnek JSON Verisiyle Adım Adım KDS Hesabı (Raporun Bulgular Kısmı İçin)

Senaryomuzda `p_04` (Ön hatta, $\delta_{\text{front}}=1$) için **`INDIRECT_FATIGUE_DRIFT`** anomalisi geldi ($w = [0.35, 0.35, 0.20, 0.10]$) ve maç kritik evrede ($\delta_{\text{clutch}}=1$). Değişiklik maliyeti $C_{\text{sub}} = 4 / 6 = \mathbf{0.67}$'dir.

1. **Aday 1 (`p_12` - Hücum ve Blok Uzmanı) İçin Hesaplama:**
    
    - **Enerji ($\hat{S}_{12}$):** $1.00$
        
    - **Ön Hat Katkısı ($P_{\text{row}}(12)$):** $1 \cdot (0.6 \times 0.34 + 0.4 \times 0.85) = 0.204 + 0.340 = \mathbf{0.544}$
        
    - **Clutch Press Katkısı ($M_{\text{clutch}}(12)$):** $1 \cdot (0.5 \times 0.38 + 0.5 \times 0.41) = \mathbf{0.395}$
        
    - **Net Fayda Skoru ($U_{12}$):**
        
        $$U_{12} = (0.35 \times 1.00) + (0.35 \times 0.544) + (0.20 \times 0.395) - (0.10 \times 0.67) = 0.350 + 0.190 + 0.079 - 0.067 = \mathbf{0.552}$$
        
2. **Aday 2 (`p_15` - Manşet ve Arka Hat Savunma Uzmanı) İçin Hesaplama:**
    
    - **Enerji ($\hat{S}_{15}$):** $0.94$
        
    - **Ön Hat Katkısı ($P_{\text{row}}(15)$):** $1 \cdot (0.6 \times 0.18 + 0.4 \times 0.30) = 0.108 + 0.120 = \mathbf{0.228}$ _(Not: `p_15`'in elit manşet yeteneği $R_{\text{pos}}=0.74$, $\delta_{\text{front}}=1$ olduğu için formülde $(1-\delta_{\text{front}})=0$ ile çarpılıp sıfırlanmıştır! Çünkü şu an ön hatta blok/hücum lazımdır)._
        
    - **Clutch Press Katkısı ($M_{\text{clutch}}(15)$):** $1 \cdot (0.5 \times 0.21 + 0.5 \times 0.32) = \mathbf{0.265}$
        
    - **Net Fayda Skoru ($U_{15}$):**
        
        $$U_{15} = (0.35 \times 0.94) + (0.35 \times 0.228) + (0.20 \times 0.265) - (0.10 \times 0.67) = 0.329 + 0.080 + 0.053 - 0.067 = \mathbf{0.395}$$
        

### KDS Karar Çıktısı:

$$U_{12} (0.552) > U_{15} (0.395)$$


