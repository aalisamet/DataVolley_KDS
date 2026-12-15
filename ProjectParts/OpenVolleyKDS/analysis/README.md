# Python anomali analizi

Python 3 standart kütüphanesiyle çalışır. Analiz yalnız REST üzerinden aldığı gözlemleri kullanır. Senaryo etiketi dedektörün girdisi değildir.

- Rotasyon: alıcı takıma ve set içindeki pasör pozisyonuna göre tek taraflı CUSUM. Başlangıç 0, hedef 0,65, tolerans 0,15, tetikleme > 2,50.
- Oyuncu: set içindeki son beş rallide en az beş geçerli hücum. (Sayı − hata − bloklanma) / deneme ≤ −0,40 ise tetiklenir.
- İlk eşik geçişi `alerts` listesinde. Hesaplanan koşul `assessments[].conditionMet` alanında. Aynı alarm devam ederken yeni alarm üretilmez. Set değişince sayaç, pencere ve aktif alarm durumu sıfırlanır.
- Dış veri bu demo için gerekmiyor. Eşikler gerçek maç verisine kalibre edilmedi. Alarm kanıtı maçın neden kaybedildiğini veya fiziksel yorgunluğu göstermez.

Simülatörü başlattıktan sonra proje kökünden:

```sh
python3 analysis/analyze.py MATCH_ID
python3 analysis/test_matches.py
python3 -m unittest discover -s analysis -p test_detectors.py
```

## Gerçek maçlardan öğrenilen deneysel hücum modeli

Modeli kullanmak için `--attack-model analysis/attack_model_v1.json` ekleyin. Varsayılan demo kuralları aynı şekilde çalışır. Model yalnız hücum dedektörünün alarm hesabını etkiler.

```sh
python3 analysis/analyze.py MATCH_ID --attack-model analysis/attack_model_v1.json
python3 analysis/analyze.py --dvw /path/to/match.dvw --attack-model analysis/attack_model_v1.json
```

Beş gerçek maçla eğitimi ve karşılaştırmayı yeniden yapmak için:

```sh
python3 analysis/train_attack.py --download --data /tmp/openvolley-dvw \
  --model /tmp/openvolley-attack-model.json --results /tmp/openvolley-attack-results.json
```

[Deney tasarımı ve sonuçları](../reports/ogrenilen-hucum-modeli.md).

## Gerçek maçlardan öğrenilen rotasyon CUSUM

Varsayılan rotasyon kuralı korunur. İsteğe bağlı öğrenilen modeli gerçek DVW ya da simülatör akışında çalıştırmak için:

```sh
python3 analysis/analyze.py --dvw /path/to/match.dvw --rotation-model analysis/rotation_model_v1.json
python3 analysis/analyze.py MATCH_ID --rotation-model analysis/rotation_model_v1.json
```

Aynı komutta `--attack-model` da kullanılabilir. Sonuçta `expectedSideoutProbability`, CUSUM ve eşik görülür. Öğrenilen modeli ve karşılaştırmayı yeniden üretmek için:

```sh
python3 analysis/train_rotation.py --download --data /tmp/openvolley-dvw \
  --model /tmp/openvolley-rotation-model.json --results /tmp/openvolley-rotation-results.json
```

[Karşılaştırma ve literatür](../reports/ogrenilen-rotasyon-cusum.md).
