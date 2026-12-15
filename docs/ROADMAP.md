# Geliştirme sırası

Her satır ayrı bir iş paketi. Akış araştırma → spec → kullanıcı onayı → plan → kullanıcı onayı → uygulama → doğrulama → inceleme → [durum güncellemesi](STATUS.md). Önkoşullar ilgili çıktının doğrulanması için gereken paketlerdir. Kart beklerken bağımsız simülasyon işleri ilerleyebilir.

| ID | Faz ve paket | Önkoşul | Beklenen kanıt |
|---|---|---|---|
| 001 | 1 · Project Foundation | — | Sürümleri sabitlenmiş Rust workspace, Mac testi ve S3 derlemesi |
| 002 | 1 · Mesh Feasibility | 001 | ESP-EMU açılış ve Mesh destek incelemesi. Kartta routerlı ve routersız açılış, root koruma, parent değişimi ve geri dönüş deney kaydı |
| 003 | 1 · Hardware Feasibility | 001 | Gerçek sensör dağılımları, bağımsız LED testi, dört GPIO ve kaynak ölçümü. Konnektör ve enerjili sök-tak uygunluğu. LDR ve TCRT5000 ile pleksi, gölge ve LED etkisi |
| 004 | 1 · Time Synchronization | 002 | Birden fazla atlamada TSF farkı, sapma ve gecikme dağılımı |
| 005 | 2 · Domain | 001 | Karo, renk, yön, konum ve kimlik sınır testleri. Dört dönüşte 9 karonun çift yönlü eşlemesi. Değişken boyutlu, boşluklu karo kümesi. Karo başına LDR ve TCRT5000 türleri |
| 006 | 2 · Application Ports | 005 | Sahte adaptörlerle olay ve hata akışları |
| 007 | 2 · Protocol | 005, 006 | Sürümlü mesajlar, kodlama turu ve bozuk paket testleri. Topoloji sürümü ve yinelenen BLE komutları. Farklı modül sayılarında harita aktarımı ve kapasite hatası. Sensör profili ve teşhis mesajları |
| 008 | 2 · Simulator Foundation | 006, 007 | Mac üzerinde tekrarlanabilir sanal saat ve modül senaryosu. Çalışırken ekleme, sökme ve döndürme. Aynı yazılımla 15 → 18 → 15 modül ve L biçimi. LDR, TCRT5000 ve karma modül izleri |
| 009 | 3 · Sensor Driver | 003, 006 | ADC ölçümü ve filtreleme kayıtları. Her iki analog profil ve ölçüm yönü |
| 010 | 3 · Calibration | 009 | Karo başına eşik, histerezis, durum kararlılığı ve NVS geri yükleme. LDR ve TCRT5000 için NVS, ayrışmayan sinyal ve tür değişiminde yeniden kalibrasyon |
| 011 | 3 · LED Driver | 003, 006 | Aynı anda dokuz bağımsız renk ve parlaklık testi |
| 012 | 3 · Module Controller | 010, 011 | Bir modülde eşzamanlı sensör ve LED yük testi. Aynı modülde LDR ve TCRT5000 ile LED geçişleri |
| 013 | 4 · Mesh Transport | 002, 007 | Rust üzerinden ESP-WIFI-MESH mesajı ve yeniden bağlantı |
| 014 | 4 · Physical Discovery | 003, 013 | Dört yönde karşı port doğrulaması, boş port ve yanlış eşleşme testi. Wi-Fi bağlıyken fiziksel ayrılma ve temas sıçraması |
| 015 | 4 · Physical Topology | 008, 014 | Döndürülmüş, eksik ve çelişkili yerleşim testleri. Sabit referans ve topoloji sürümü. Aynı sayıda iki farklı şekil ve boş konumlar |
| 016 | 4 · Mesh Reorganization | 013, 015 | Lider korunarak parent geçişi, alternatif kenarlar ve geri dönüş. Bağlantı değişiminde otomatik ağaç onarımı |
| 017 | 5 · Leader Management | 016 | Lider kaybı ve yeniden katılma politikası için arıza testi. Lider fiziksel olarak çıkarıldığında referansın korunması |
| 018 | 5 · Clock Synchronization | 004, 013 | Ortak zaman ve geç komut davranışının ölçümü |
| 019 | 5 · State Management | 012, 017, 018 | Tek yetkili skor, yinelenen olay ve durum eşleme testleri. Yeniden katılım ve eski sürüm olaylarının reddi. Genişlemede harita sürümü ve mevcut koordinatların korunması |
| 020 | 6 · Game Engine | 019 | Tekrar oynatılabilir tur, süre, skor ve bitiş testleri. Duraklamada süre, skor, can ve efektlerin korunması. Tüm oyunlarda etkin karo seçimi ve yerleşim uygunluğu. Aynı basma dizisinde sensörden bağımsız oyun sonucu |
| 021 | 6 · Floor Is Lava | 020 | İlk oyunun baştan sona oynanması. Lav ve güvenli bölgeler boşluklara taşmadan farklı zeminlerde çalışır |
| 022 | 6 · BLE Configuration & Game Control | 017, 019, 020 | Telefondan ayar, teşhis ve telefon ayrılınca tur durumunun korunması. BLE ile duraklatma, devam, engel bildirimi ve yeniden bağlanma. Canlı modül ve karo sayıları, şekil ve uygunluk durumu. Karo başına LDR veya TCRT5000 seçimi, ham ölçüm ve kalibrasyon |
| 023 | 7 · Reliability | 021, 022 | Watchdog, günlükler ve hata kurtarma deneyleri. Sök-tak sonrası otomatik onarım ve operatör onayına kadar bekleme |
| 024 | 7 · System Validation | 023 | Değişken boyutlarda dayanıklılık ve kapasite raporu. Aynı firmware ile 15 → 18 modül (135 → 162 karo). Dört yönde rastgele sök-tak, BLE duraklatma ve kaldığı yerden devam. Her iki tür ve karma kurulumda yanlış tetikleme ölçümü |

## Karar noktaları

- 002 ve 004 sonrası ağın uygulanabilirliği ve saat beklentileri gözden geçirilir. Başarısız deney de kayıtlı bir sonuçtur. 013 ve 018 planları kanıta dayanır.
- 012 sonrasında tek modül, 016 sonrasında otomatik yerleşim, 019 sonrasında sunucusuz zemin, 022 sonrasında telefondan yönetilen oyun gösterilir.
- 024 için eksik cihazlar, test süresi ve ölçülmeyen koşullar ayrı raporlanır.
