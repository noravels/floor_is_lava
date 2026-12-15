# Mimari karar kaydı

15 Aralık 2026 · “Kabul” tasarım yönünü belirtir. Donanım doğrulaması için [paket kanıtlarına](STATUS.md) bak. Karar değişirse tarih, gerekçe ve yerine geçen kararın kimliğini ekle.

| ID | Durum | Karar ve gerekçe |
|---|---|---|
| D01 | Kabul | Modül başına 3 × 3 karo sabittir. 15 modül ve 135 karo ilk kurulum örneğidir. Ölçek için D13 geçerlidir. |
| D02 | Kabul | Rust + ESP-IDF, FreeRTOS, Cargo Workspace ve olay tabanlı hexagonal mimari. Donanımsız test için domain bağımsız kalır. |
| D03 | Kabul | Her modülde aynı firmware. Yerel dokuz karo sabit eşlemeli, kalibrasyon ve global konum değişken. Her karo bağımsız algılar ve renk gösterir. |
| D04 | Kabul | ESP-WIFI-MESH oyun trafiğini taşır. Dört yönlü GPIO yalnız komşuluk keşfi yapar. RS-485, CAN ve özel mesh yönlendirmesi kapsam dışı. |
| D05 | Kabul | Fiziksel graf tüm kenarları korur. İlk lider kök kalır. BFS ile fiziksel komşulardan aktif ağaç hedeflenir. LLDP/RSTP uygulanmayacak. GPIO bağlantılarında Ethernet trafiği yok. |
| D06 | Kabul | Lider oyunun tek otoritesidir. Her cihaz görsel tepkiyi yerelde verir. Telefon BLE ile yapılandırma ve tur kontrolü sağlar. Ayrı oyun sunucusu gerekmez. |
| D07 | Doğrulama 002 | Mesh-Lite yerine ESP-WIFI-MESH seçildi. Manuel parent API'si mevcut. Routersız otomatik kök seçimi, çalışan ağın geçişi ve toparlanma henüz kanıtlanmadı. |
| D08 | Doğrulama 003 | ADC1 pinleri kabul edildi. S3 kart varyantı, LDR ve TCRT5000, LED sayısı, üç RMT hattı, yön pinleri, konnektör ve besleme prototipte doğrulanacak. |
| D09 | Açık | 004/018 için TSF aday. 014 için tek darbe veya token, 017 için lider kaybında tur davranışı ve 022 için BLE erişim politikası seçilecek. |

## 15 Aralık 2026 · Kapsam güncellemesi

| ID | Durum | Karar ve gerekçe |
|---|---|---|
| D10 | Kabul | Dört çeyrek dönüşte LED ve sensör aynı global karoyu göstermeli. Sök-tak ve lider değişimi zemin referansını kaydırmamalı. |
| D11 | Kabul | Sistem çalışırken modül ekleme, çıkarma ve döndürme algılanır. Fiziksel graf, aktif ağaç ve modül durumları otomatik onarılır. Enerjili bağlantı için 003 donanım doğrulaması açık. |
| D12 | Kabul | BLE ile duraklatma ve kaldığı yerden devam desteklenir. Oyun alanı değişince tur duraklar. Onarım tamamlandıktan sonra operatör devam ettirir. |
| D13 | Kabul | Modül sayısı ve yerleşim keşiften gelir. Tüm oyunlar, protokol, simülatör ve BLE aynı dinamik haritayı kullanır. Üç modül ekleyerek 15’ten 18’e geçiş yeniden derleme gerektirmemeli. Üst kapasite ölçümle belirlenecek. |
| D14 | Kabul | LDR ve TCRT5000 eşit desteklenen analog sensör profilleridir. Karo başına seçim, kalibrasyon, kayıt, simülasyon ve BLE teşhisi ortak firmware içinde çalışacak. Gerçek donanım uygunluğu 003'te ölçülecek. |

## Resmi başvuru noktaları

- [ESP-WIFI-MESH API](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/network/esp-wifi-mesh.html) — otomatik organizasyon ve TSF
- [Manuel parent örneği](https://github.com/espressif/esp-idf/tree/master/examples/mesh/manual_networking) — seçilen IDF sürümünde ayrıca kontrol et
- [Espressif Mesh FAQ](https://docs.espressif.com/projects/esp-faq/en/latest/application-solution/wifi-mesh-development-framework.html) — router ve kök seçimi senaryoları
- [Donanım dayanakları](HARDWARE.md) — kart ve sürücü belgeleri
