# OV-05 · Tek yönlü Bernoulli CUSUM

Deney seçeneği train_rotation.calibrate ve replay çağrılarında likelihood=True ile açılır. Önce kalibrasyon maçında bu yöntemin h eşiğini hesaplayıp model kopyasına koy. Varsayılan fark yöntemi korunur. Java ve ekran değişmez.

Hipotez, aynı takım ve rotasyonda side-out olasılığının normal p₀ değerinin %75’ine gerilemesidir. Bu göreli %25 düşüş pilot için test sonuçlarına göre ayarlanmadan seçildi. Örneğin %60’tan %45’e inişi temsil eder. Saha doğrulaması yoktur.

Kazanımda log(p₁/p₀), kayıpta log((1−p₁)/(1−p₀)) eklenir. S = max(0, önceki S + ek). S > h koşuluna giriş alarm üretir. Toparlanma birikimi sıfıra doğru indirir. Her sette takım ve rotasyon geçmişi temizlenir. Eksik rotasyon atlanır. Fark yönteminin 0,15 toleransı bu istatistiğe eklenmez. İki yöntem de kendi skor dağılımında en fazla %10 işaretli kalibrasyon rallisi hedefler.

KDS kökünde `python3 -m unittest discover -s analysis -p test_likelihood.py` ile sınırlar, toparlanma, ayrım, sıfırlama ve bütçe denenir.
