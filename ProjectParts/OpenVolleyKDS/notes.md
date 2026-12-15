# OpenVolleyKDS proje notları

## Amaç

Sentetik maç olaylarını bağımsız analiz servisinin tüketebileceği bir REST API üzerinden sunmak. Projenin kapsamı ve katman sınırları [requirements.md](requirements.md) içinde.

## Kesin kısıtlar

- Java 25, Spring Boot MVC ve Maven.
- Simülatör N katmanlıdır. Analiz ve KDS mantığı simülatörün dışındadır. Ayrıntılar için [çalışma kuralları](AGENTS.md).

## Açık sorular

## Karar bekleyen konular

## Kullanıcı notları

## Final kapsam kararı

Gerçek maç verisi ve model girdileri yalnızca DataVolley (.dvw). Pasör hareketi ve birinci tempo imkânı aktif kapsam dışı. [Ayrıntılı ekip isterleri](docs/bitirme-projesi/final-ekip-isterleri.md) planlanan geliştirmelerin kaynağıdır.

## OV-03 · Feo onayıyla uygulandı

Mevcut Python izleyicisi yalnız envanterde doğrulanan yerel dosyaları kimlik üzerinden listelesin. GET /dvw-matches ile mevcut maçlar, POST /matches ile seçilen kaynak ve maç kimliği alınsın. Sunucu istekte dosya yolu kabul etmesin. Oturum başına ayrı analiz, bellekte sıralı geçmiş ve mevcut after imleci korunsun. Java değişmez. Bu seçenek serbest yüklemeyi erteler ve dosyaların önceden indirilmesini gerektirir. Alternatif yükleme için boyut sınırı, profil denetimi ve geçici dosya yönetimi gerekir.

## OV-07 / OV-11 · Onaylanmış öneri

İzleyiciye seçim ve kanıt alanlarını ekleyip Java sözleşmesini aynı tutmak. Amaç karşılaştırma için yeni servis kurmadan oturum başına ayrı Python dedektörü çalıştırmak.
