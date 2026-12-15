# OpenVolleyFinal

Güncel OpenVolleyKDS ve OpenVolleyMonitor kaynakları aynı çalışma kökünde toplandı. [Ajan rehberi](AGENTS.md) · [Final iş planı](PROJECT_PLAN.md) · [Belgeler](docs/README.md) · [Raporlar](Reports/README.md)

## Çalıştırma

Bu klasörde bir terminal aç ve Java 25 kullandığını doğrula:

```sh
cd ProjectParts/OpenVolleyKDS
mvn package
java -jar target/openvolley-kds-0.1.0.jar --server.address=127.0.0.1 --server.port=8080
```

Proje kökünde ikinci bir terminalden:

```sh
cd ProjectParts/OpenVolleyMonitor
python3 server.py
```

Tarayıcıda <http://127.0.0.1:8090> aç. Ekran bu başlangıç sürümünde sentetik maç ve demo kurallarıyla çalışır. Gerçek maç ve öğrenilen analiz seçenekleri için [Python kullanım rehberi](ProjectParts/OpenVolleyKDS/analysis/README.md).

## Test

OpenVolleyKDS altından:

```sh
python3 -m unittest discover -s analysis -p test_detectors.py
python3 analysis/test_matches.py
```

Tam maç kabulü için simülatörün 8080 portunda çalışması gerekir. Öğrenilen JSON model dosyaları pakette. Ham DVW dosyalarının sürümlü kaynakları ve yeniden indirme komutları analiz rehberinde.
