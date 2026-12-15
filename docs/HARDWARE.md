# Modül donanımı

Referans kart ESP32-S3-DevKitC-1 N16R8 (16 MB flash, 8 MB PSRAM). Resmî v1.1 pin tablosu esas alındı. N16R8 üzerinde GPIO35–37 bellek için ayrılmıştır. Satın alındığı bildirilen S2 Mini ayrı bir karttır. Bu tabloyu S2'ye uygulama. Üretim kartı ve devre henüz doğrulanmadı.

[Yüksek çözünürlüklü PNG](pinout-n16r8.png) · [Vektörel SVG](pinout-n16r8.svg)

![N16R8 ön görünüm ve bağlantı planı](pinout-n16r8.png)

## Sensörler — kabul edilen yerel eşleme

Önden bakıldığında sol üst (0,0), sağa +x, aşağı +y. Eşleme derleme zamanında sabittir. Kalibrasyon karo başına çalışma zamanında yapılır.

| Karo | x,y | GPIO | ADC1 | Başlık |
|---|---|---|---|---|
| 0 | 0,0 | 1 | CH0 | J3-4 |
| 1 | 1,0 | 2 | CH1 | J3-5 |
| 2 | 2,0 | 4 | CH3 | J1-4 |
| 3 | 0,1 | 5 | CH4 | J1-5 |
| 4 | 1,1 | 6 | CH5 | J1-6 |
| 5 | 2,1 | 7 | CH6 | J1-7 |
| 6 | 0,2 | 8 | CH7 | J1-12 |
| 7 | 1,2 | 9 | CH8 | J1-15 |
| 8 | 2,2 | 10 | CH9 | J1-16 |

ADC1 analog giriş içindir. Wi-Fi ile ADC2 paylaşımından kaçınıyoruz. GPIO3 açılış konfigürasyonuna ayrıldı. LDR ve TCRT5000 aynı ADC1 eşlemesini kullanır. Her girişe tek sensör bağlanır. Gerçek pleksi, farklı ayakkabılar, ortam ışığı, komşu karo ve LED renkleriyle boş/basılı dağılımlarını ölç. Analog çıkışın kart giriş sınırlarına uygunluğunu doğrula.

## LDR bağlantısı

[PNG bağlantı şeması](ldr-n16r8.png) · [Vektörel SVG](ldr-n16r8.svg)

- İki bacaklı LDR için her karoda ayrı bölücü kur. 3V3 → LDR → ölçüm noktası → 10 kΩ → GND. Ölçüm noktasını tablodaki ADC1 pinine bağla. Karo 0 için J1-1, J3-4 ve J3-1 sırasıyla 3V3, GPIO1 ve GND'dir. Karanlıkta okuma düşer. 10 kΩ deneme değeridir. [Gerilim bölücü ilkesi](https://learn.adafruit.com/photocells/using-a-photocell)
- 3,3 V destekli analog modülde VCC → 3V3, GND → GND, AO → aynı ADC1 girişi. DO boş kalır. Hazır bölücüye ikinci bir 10 kΩ ekleme. AO yönünü ölçerek belirle. Yalnız DO sunan kartlar bu analog profilin dışında.
- Ortak GND ve 3V3 kullanılabilir. Ölçüm noktaları ayrı kalmalı. GPIO'ya 5 V uygulama. Gerilim sınırını ve ADC doygunluğunu kontrol et.
- LDR ışığı ölçer. Pleksi altında oda ışığı, komşu gölgesi, LED kapalı, farklı renkler ve parlaklık geçişleriyle boş/basılı örnekler al. Basma olmadan LED değişimi olay üretmemeli. Ayırt edilebilir sinyal yoksa kalibrasyonu reddet ve nedeni göster.

## Çıkışlar ve yönler — 003 için öneri

| İşlev | GPIO | Başlık | Bağlantı |
|---|---|---|---|
| Üst satır | 15 | J1-8 | Karo 0 → 1 → 2 |
| Orta satır | 16 | J1-9 | Karo 3 → 4 → 5 |
| Alt satır | 17 | J1-10 | Karo 6 → 7 → 8 |
| Kuzey | 11 | J1-17 | Çift yönlü açık drenaj |
| Doğu | 12 | J1-18 | Çift yönlü açık drenaj |
| Güney | 13 | J1-19 | Çift yönlü açık drenaj |
| Batı | 14 | J1-20 | Çift yönlü açık drenaj |

WS2812B için üç dijital RMT hattı önerildi. LED sayısı yapılandırılabilir. Karo başına 16 zorunluluğu yok. Test deseni aynı anda 0 kapalı, 1 mavi, 2 yeşil, 3 kırmızı, 4 beyaz olmalı. Tek karoyu değiştirirken diğer sekizinin rengini koru.

Yön kontakları yalnız keşif içindir. Ortak referans, pull-up, temas sıçraması, ESD ve enerjisiz komşuya ters besleme test edilecek. Serbest HIGH tek başına bağlantı kanıtı sayılmaz.

## Çalışırken bağlantı değişimi

Dört dönüşte karşılıklı kenarların sinyal, referans ve varsa güç kontakları uyumlu olmalı. 003 kapsamında konnektörün yük altında takma ve ayırma uygunluğunu, ilk akım darbesini, temas sırasını ve ters beslemeyi değerlendir. Yazılımın yeniden keşif yapması enerjili sök-tak uygunluğunu kanıtlamaz. Elektriksel uygunluk doğrulanana kadar değişimi simülatörde veya modülün beslemesi ayrılmışken sına.

## Kaynaklar ve açık kontroller

- 16 GPIO planlandı. 18, 21 ve 47 yedek. USB 19/20, UART 43/44, harici JTAG 39–42 için alan bırak. Kart revizyonuna göre RGB LED 38 veya 48 olabilir. Bellek ve açılış pinlerini varyanta göre doğrula.
- 5 V besleme kapasitesi, gerilim düşümü, veri seviye uyumu ve güç dağıtımı LED adedi ve parlaklığa göre ayrıca boyutlandırılacak. Eldeki kaynağın yeterliliği doğrulanmadı.
- Üç RMT çıkışı, DMA kullanılabilirliği, aktif Wi-Fi altında LED bütünlüğü ve ADC gürültüsü birlikte ölçülecek.

[DevKitC pinleri](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html) · [ADC](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/adc/adc_oneshot.html) · [LED Strip](https://components.espressif.com/components/espressif/led_strip)
