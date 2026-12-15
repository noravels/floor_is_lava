# Tek karo: LDR / TCRT5000 sensör deneyi

Bu bağımsız Arduino deneyi tek sensörün değerini ve basıldı/bırakıldı durumunu gösterir. Freelancer'ın oyun koduna bağlanmaz; 135 karoluk nihai sistem değildir. Sensörün mevcut pleksi ve ayakkabı kombinasyonunda çalışacağını garanti etmez.

## Bağlantı

[ESP32-S3 N16R8 LDR şeması](../docs/ldr-n16r8.png) iki bacaklı LDR ve hazır AO modülünü ayrı gösterir. Çıplak LDR için 3V3 → LDR → GPIO1 ölçüm noktası → 10 kΩ → GND. Bu bağlantıda gölge değeri düşürür. Varsayılan `ACTIVE_LOW = true` ile başla ve gerçek ölçümle doğrula.
- Sensör modülünü üreticisinin voltaj bilgisine göre bağlayın. Modül 3,3 V'ta çalışıyorsa VCC → 3V3, GND → GND, AO → seçilen ADC özellikli GPIO. Sensör AO/DO çıkışının ESP girişinde 3,3 V'u aşmadığını ölçerek doğrulayın; 5 V çıkışı doğrudan bağlamayın. Sensör ve ESP ortak GND kullanır.
- GPIO1 sadece başlangıç örneğidir. Gerçek S2 Mini/S3 kartınızın pin şemasında GPIO1'in erişilebilir ve ADC girişine uygun olduğunu doğrulayın. GPIO numarası ile kart üzerindeki fiziksel pin sırası aynı değildir.
- Yalnız DO çıkışlı modül için `ANALOG_MODE = false`, sinyal kablosunu DO'ya bağlayın. Bu durumda eşik modüldeki potansiyometre ile ayarlanır; yazılımdaki analog eşik çalışmaz.
- LED şeridi ve güç kaynağı bu test için gerekli değildir.

## Yükleme ve ayarlama
1. Arduino IDE'ye ESP32 kart desteğini kurun, doğru kartı ve USB portunu seçin, `sensor_deneyi/sensor_deneyi.ino` dosyasını yükleyin. Seri monitör: 115200 baud; satır sonu: newline. ESP32-S2/S3 yerel USB'de gerekirse IDE'de USB CDC On Boot etkinleştirilir.
2. Sensörü yerleştirin; boşken ve farklı ayakkabılarla basarken seri monitörde `deger` değerlerini karşılaştırın. Işıklar açık/kapalı ve farklı renklerde de deneyin.
3. Basınca değer düşüyorsa `ACTIVE_LOW = true`, yükseliyorsa `false` seçin ve yeniden yükleyin. Analog modda başlangıç eşiğini bu iki ölçüm arasına koyun.
4. Seri monitöre `esik 1800` veya `histerezis 100` gibi komutlar yazıp gönderin. Değişiklik anında uygulanır, yeniden başlatınca başlangıç değerlerine döner. Denemeden sonra uygun değerleri kodda `threshold` ve `hysteresis` değişkenlerine yazın.
5. Basıldı/bırakıldı durumu 80 ms kararlı kalınca değişir; `DEBOUNCE_MS` ve ölçüm aralığı kod başında ayarlanabilir. Değerler örtüşüyorsa yalnız eşik değiştirmek yeterli olmaz; sensör yerleşimi veya türü denenmelidir.

Bu testte 8 mm pleksiden gerçek yansıma ve ışık geçişi bilinmiyor. İdeal olarak eldeki prototipin aynı levhası, farklı ayakkabılar, ortam ışığı ve komşu karolarla doğrulayın. Eşik ayarı yüzünden pleksi yokluğunda yapılan testin sonuçları son levhaya doğrudan taşınamaz.
