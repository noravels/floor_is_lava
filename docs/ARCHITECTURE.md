# Floor is Lava mimarisi

Her taşınabilir modülde bir ESP ve 3 × 3 bağımsız 30 × 30 cm karo bulunur. Zemin, fiziksel keşifle bulunan modüllerden oluşur. Modül sayısı, montaj sırası, global boyutlar ve koordinatlar çalışma zamanında belirlenir.

## Yazılım sınırları

Rust, ESP-IDF, std ve FreeRTOS üzerinde olay tabanlı hexagonal mimari. Planlanan Cargo workspace kökü `src/`. Aşağıdaki birimler 001 için hedef taslaktır. Paketleri ihtiyaç doğdukça oluştur.

| Birim | Tek sorumluluğu |
|---|---|
| crates/domain | Karo, modül kimliği, yön, koordinat, renk ve sensör durumu |
| crates/application | Olay işleme ve sensör, LED, saat, taşıma, depolama arayüzleri |
| crates/protocol | Sürümlü mesajlar, kodlama ve doğrulama |
| crates/drivers | ADC, RMT, GPIO, NVS ve ESP-IDF adaptörleri |
| crates/mesh | Resmi ESP-WIFI-MESH yaşam döngüsü ve mesaj aktarımı |
| crates/topology | Fiziksel komşuluk grafı, dönüşler, koordinatlar, BFS |
| crates/cluster | Lider rolü, zaman eşleme ve durum eşleme |
| crates/game | Kurallar, tur, skor ve oyun süresi |
| firmware | Kart eşlemesi, başlatma ve görevlerin bağlanması |
| simulator | Mac üzerinde sahte saat, sanal sensörler ve bağlantı olayları |

Domain ve oyun kuralları ESP-IDF olmadan test edilebilmeli. Donanım kaynaklarının tek sahibi olsun. Kuyruk kapasitesi, taşma davranışı ve görev frekansları 012'de ölçümle belirlenecek.

## Karo başına sensör profili

Tek firmware hem LDR hem TCRT5000 analog girişlerini destekler. Aynı modüldeki farklı karolar iki türü birlikte kullanabilir. GPIO yerel karo eşlemesinden gelir. Sensör türü BLE veya başlangıç yapılandırmasıyla seçilir. ADC değerinden sensör modeli tahmin edilmez.

- Sürücü ADC1 örneğini okur. Karo profili ölçüm yönü, basma/bırakma eşikleri ve kararlılık sürelerini belirler. Çıplak LDR bölücüsü ve hazır AO modülü aynı LDR profilinde farklı ölçüm yönleri kullanabilir.
- Kalibrasyonu modül kimliği, yerel karo ve sensör türüyle NVS'de sakla. Tür değişince yalnız ilgili karonun eski kalibrasyonunu geçersiz kıl. Geçerli ölçüm elde edilene kadar oyun girdisi üretme.
- BLE ve teşhis mesajlarında tür, ham ölçüm, yön, eşikler ve kalibrasyon durumu görünsün. Oyunlar iki türden de aynı basma/bırakma olayını alır. Duraklatma, dönüş ve yeniden katılım kuralları aynıdır.
- Simülatörde LDR gölgelenmesi, aydınlatma değişimi, ters yönlü AO, doygunluk ve karma modül senaryolarını tekrarla. TDD ile aynı adımların aynı oyun sonucunu verdiğini, ışık değişiminin tek başına puan üretmediğini ve profil değişiminde diğer karoların etkilenmediğini doğrula. Gerçek optik ölçüm ayrıca gerekir.

## Açılış ve fiziksel keşif

1. Modüller aynı firmware ile açılır. İlk mesh ve root seçimi 002'de doğrulanır. Harici oyun sunucusu gerekmez. Harici router gereksinimi ayrıca sınanır.
2. Keşif denemelerini sırala. Gönderen tek kenardan sinyal üretir. Diğer modüller dört kenarı da dinler. Soru her zaman “Herhangi bir portundan bu sinyali alan var mı, varsa hangi portundan aldı?” olur.
3. Alıcı kimliği, yerel portu ve deneme kimliğini Wi-Fi üzerinden bildirir. Geç, çelişkili veya birden çok cevabı komşuluk diye kaydetme. Tekrar ve zaman aşımı politikası 014'e ait.
4. Her kenarı iki uçtaki modül ve port ile sakla. Bir referans yönü seçip komşu portlarından göreli dönüşleri ve koordinatları çıkar. Aynı noktaya iki modül düşmesini ve farklı yollardan çelişen koordinatları raporla.
5. Mevcut liderden BFS ile erişilebilir modüllere en az atlamalı bir ağaç çıkar. Eşit adaylar için kararlı seçim kuralı tanımla. Fiziksel grafın bütün kenarlarını koru. Ağaç yeniden hesaplanabilen bir görünümdür.
6. Hedef, ilk lideri koruyarak her cihazın Wi-Fi üst düğümünü bir fiziksel komşuya taşımak. Geçiş, doğrulama ve geri dönüş 002/016 ile sınanacak. Kopuk graf için tek fiziksel ağaç mümkün değildir. Eksik yerleşimi sessizce hazır sayma.

Örnek olarak 5 × 3 tam ızgarada 22 fiziksel bağlantı, 14 aktif ağaç kenarı ve 8 yedek kenar vardır. Bu sayıların korunması simülatör kabul testi olabilir.

## Dinamik zemin ve oyunlar

Topoloji katmanı her doğrulanmış sürümde modül kimliklerini, konumlarını, dönüşlerini, mevcut karoları ve fiziksel komşuluklarını birlikte yayımlar. Oyun motoru, tüm oyunlar, simülatör ve BLE arayüzü aynı sürümü kullanır. Tam modüllerde N modül 9 × N fiziksel karo sağlar. Oyuna açık karo sayısı, geçerli ve etkin konumlar sayılarak bulunur.

- **Şekil** — Genişlik ve yükseklik yalnızca sınırları verir. L biçimli veya ortası boş bir zeminde boşluklara LED komutu, hedef veya basma olayı atanmaz. Hareketler gerçek karo komşuluklarını izler. Wi-Fi ağacında kullanılmayan fiziksel kenarlar da geçerlidir.
- **Oyunlar** — Başlangıç noktaları, lav, güvenli bölgeler, hedef sayıları ve kazanma koşulları mevcut alandan türetilir. Bir oyunun asgari alan veya erişilebilirlik koşulu varsa başlamadan doğrulanır. Uygun olmayan yerleşimin nedeni BLE üzerinden gösterilir.
- **Genişletme** — Yeni modüller eklendiğinde aynı firmware ve oyunlarla yeniden keşif yapılır. Eski koordinatlar korunur. Tur sırasında değişiklik olursa D12 uygulanır. Devamdan önce oyun yeni haritada hedefleri ve kuralları yeniden doğrular. Geçersiz hedef veya eksik zorunlu bölge varken devam etmez.
- **Kapasite** — Mesajlar, kayıtlar ve oyun verileri sabit kurulum boyutuna bağlı olamaz. Bellek, bağlantı ve gecikme sınırlarını ölç. Desteklenen kapasite aşılırsa sessizce modül atlamak yerine kurulumu eksik göster ve nedeni bildir.

Örnek kabul senaryosu: 5 × 3 modül (15 modül, 135 karo) sağa üç modüllük bir sütunla uzatılır. Sonuç 6 × 3 modül, 18 × 9 karo ve 162 bağımsız konumdur. Aynı 18 modülü farklı bir biçimde yerleştirerek oyunun yalnız sayıyı değil şekli de izlediğini doğrula.

## Dönüş ve sabit zemin koordinatları

Her modül 0°, 90°, 180° veya 270° saat yönünde takılabilir. Yerel karo kimliği ve kalibrasyon aynı sensörde kalır. Yerel (x,y) noktasının modül içindeki görünür konumu sırasıyla (x,y), (2−y,x), (2−x,2−y), (y,2−x) olur. Sensör bildirimi için buna modülün global karo başlangıcını ekle. LED komutunda ters dönüşümü uygula.

| Saat yönünde dönüş | 0° | 90° | 180° | 270° |
|---|---|---|---|---|
| Görünür sol üstteki yerel karo | 0 | 6 | 8 | 2 |

Tur boyunca zeminin başlangıç noktasını ve yönünü koru. Köşe modülü çıkınca diğer karoları yeniden numaralandırma. Lider değiştiğinde de aynı referansı aktar. Portlar yalnız göreli yön verir. Eski haritayla güvenilir eşleşme kurulamıyorsa yeniden referans belirlenene kadar oyunu beklet.

## Çalışırken sök-tak ve otomatik toparlanma

1. Fiziksel teması oyun sırasında da doğrula. Wi-Fi erişimi ve fiziksel komşuluk ayrı izlenir. Wi-Fi bağlı kalan bir modül yerinden çıkabilir. Temas sıçraması ile kalıcı değişimi ayır.
2. Aktif oyun alanını etkileyen sökme, ekleme veya yön değişiminde turu duraklat. Kurulum sırasında haritayı otomatik güncelle. Lider çıkarılırsa 017 kurtarma akışını işlet.
3. Etkilenen portları yeniden keşfet. Dönüşü, bağlantıları, kalibrasyonu ve tur için gerekli karoları doğrula. Eksik alanı veya çelişkiyi operatöre göster. Ulaşılabilir yedek yollarla ağacı onar.
4. Doğrulanan haritayı yeni bir topoloji sürümüyle yayınla. Eski sürümden kalan olay ve zamanlanmış LED komutlarını uygulama. Yeniden katılan modüle güncel harita, saat ve tur durumunu aktar.
5. İlgili modüller güncel durumu doğrulayınca toparlanma engelini kaldır. Mevcut tur operatör devam komutu verene kadar duraklatılmış kalır. Lider kaybında güvenilir tur kaydı yoksa devamı engelle.

## Oyun ve zaman

İlk lider kendi dokuz karosunu da yönetir. Oyun kuralları, puan, süre ve kazanma kararları yalnız liderde çalışır. Telefon BLE üzerinden ayar ve oyun kontrolü sağlar. Telefonun ayrılması tur durumunu değiştirmez.

- Yerel sensör → filtrelenmiş basma/bırakma → anlık görsel geri bildirim → lidere olay. Olayda modül, yerel karo, sıra, ölçüm zamanı ve görülen oyun durumu sürümü önerilir.
- Lider → hedef renk veya efekt, durum sürümü ve gerekiyorsa uygulama zamanı → yerel LED sürücüsü. Aynı satırdaki karolar bağımsızdır.
- Geleceğe zamanlanmış komutlar ortak saat gerektirir. TSF doğruluğu, geç komutlar ve saat sapması 004/018 kapsamında ölçülür. Lider kaybında devam veya yeniden başlama kararı 017'de verilir.

## Bluetooth LE ile oyun kontrolü

Yetkili operatör komutu lidere iletir. Telefon liderin onayladığı tur durumunu ve varsa devamı engelleyen nedeni gösterir. Yeniden bağlanınca güncel durumu okur.

| Komut | Liderin davranışı |
|---|---|
| Duraklat | Çalışan turda oyun saatini ve kuralları dondur. Skoru, canları, hedefleri ve kalan süreyi koru. |
| Devam et | Aynı tur duraklatılmışsa ve tüm engeller kalkmışsa ortak bir zamanda sürdür. Bekleme süresini oyun süresinden düşme. Hazır değilse gerekçeyi bildir ve komutu sıraya alma. |
| Turu bitir | Ayrı bir sonlandırma işlemidir. Biten tur devam komutuyla açılamaz. BLE üzerinden ayrı bir bitirme düğmesi bu aşamada kapsam dışıdır. |

Duraklamada keşif ve teşhis çalışır. Sensör olayları puan veya can değiştirmez, sonradan oynatılmaz. Bekleyen oyun efektlerini askıya al ve devamda kalan süreye göre yeniden zamanla. Mesajları tur kimliği, komut kimliği ve durum sürümüyle denetle. Yinelenen istek aynı sonucu döndürür. Eski bir devam isteği yeni duraklamayı kaldıramaz.

[Kararlar ve kanıt sınırları](DECISIONS.md) · [Pin tablosu](HARDWARE.md) · [İş paketleri](ROADMAP.md)
