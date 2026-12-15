# 002 — Mesh Feasibility · Uygulama planı

[Onaylı spec](../specs/002-mesh-feasibility.md) · 15 Aralık 2026 | Plan durumu: T01–T04 incelemesi tamamlandı, fiziksel deney bekleniyor | Kullanıcı onayı: 15 Aralık 2026

## Başlangıç koşulları

- [001 tamamlandı](../STATUS.md). [Mevcut derleme ortamını](../../src/README.md) koru. Mac arm64, Rust 1.98.0, Xtensa 1.98.1.0, ESP-IDF v5.5.5 ve esp-idf-sys 0.38.1 ile aynı bağlamaları kullan. ESP-EMU 1.5.0 ve esptool 4.14.0 ile önce 001 ön deneyini tekrarla.
- T01–T04 kart beklemez. T05–T07 için üç ayrı beslemeli S3, kart revizyonları, üç seri port ve kontrol edilebilir 2,4 GHz router gerekiyor. T08’in fiziksel değerlendirmesi bu kayıtları bekler. K09 belirsiz kalsa da kart deneyleri ilerleyebilir.
- Komutlar gerçek proje yolunda `src/` içinden çalışır. Aşağıdaki `mesh002.py` komutları oluşturulacak aracın arayüzüdür. Python 3.11.15 ile ESP-IDF ortamındaki seri port ve paketleme araçlarını kullan. Yeni bir simülatör, oyun protokolü veya üretim taşıma katmanı kurma.

## Dosya haritası

| Yol | Oluştur / değiştir | Sorumluluk |
|---|---|---|
| `src/firmware/Cargo.toml`, `src/firmware/src/main.rs` | Değiştir | İsteğe bağlı `mesh002` özelliğiyle deney başlatma, varsayılan 001 davranışını koruma |
| `src/firmware/src/mesh002/{mod,radio,probe,uart}.rs` | Oluştur | Deney komutları, ESP-IDF çağrıları ve olaylar, istek/yanıt trafiği |
| `src/firmware/src/mesh002/decision.rs` | Oluştur | ESP-IDF bağımlılığı olmayan Rust karar mantığı ve aynı dosyada `#[cfg(test)]` birim testleri |
| `src/tools/mesh002.py`, `src/tools/test_mesh002.py`, `src/tools/test_baseline.py`, `src/tools/test_radio.py` | Oluştur | Paketleme, emülatör ve seri kayıt, olay değerlendirme ve Mac testleri |
| `src/tools/mesh002-emu.csv`, `src/README.md` | Oluştur / değiştir | Yalnız emülatör için bölüm tablosu, çalıştırma ve fiziksel imaj kontrolü |
| `src/target/mesh002/<ortam>/<koşu>/` | Yerel üret | İmajlar ve geçici çıktılar. Kalıcı kanıtı temizleme öncesi ayır |
| `docs/evidence/002/`, bu plan ve `docs/STATUS.md` | Oluştur / değiştir | Ortama ve koşuya göre parolasız günlükler, sürümler, komutlar, özet ve açık kriterler |

## TDD uygulaması

[Proje kuralını](../../AGENTS.md) T01–T08 içindeki her Rust ve Python davranışına uygula. Aşağıdaki işler kapsamı gösterir. Her davranışta önce çalıştırılabilir testi yaz, beklenen nedenle başarısız olduğunu gözle (RED), en küçük kodla geçir (GREEN), ardından sadeleştirip yeniden sına (REFACTOR).

- T01 için bölüm sınırı ve tek bayt taşmasını ayrı döngülerde sına. Eksik Python modülünden kaynaklanan hata kabul edilmez.
- T02 için önce çalışan 001 imajının beklenen deney işaretini üretmediğini doğrulayan başlangıç testini çalıştır. İşareti ekledikten sonra aynı testi geçir. Varsayılan imajda işaretin bulunmadığını da sınamaya devam et.
- T03 için günlük analizinden ayrı olarak Rust kararlarını kontrollü olay dizileriyle sına. Örneğin hedef parent zaman aşımında önceki parent’a dönüş talebini doğrula. Python günlük testleri tek başına firmware davranışını kanıtlamaz.
- T04–T08 için her yeni araç davranışını kayıtlı girdilerle önce test et. Gerçek radyo deneylerinin olumsuz sonucu yazılım testi başarısızlığından ayrı kaydedilir.

| İş ve test | Komut | RED gözlemi | GREEN sonucu | REFACTOR sonrası |
|---|---|---|---|---|
| [T01 · test adları ve komutlar](../evidence/002/t01.md) | Python unittest | Eşitlik, taşma ve eksik açılış kaydı | 3/3 | 3/3 |
| [T02 · test adları ve komutlar](../evidence/002/t02.md) | ESP-EMU + unittest | Başlangıç, reset, süre, UART ve eski imaj | 8/8 | Bağımsız UART 2/2, toplam 8/8 |
| [T03a · test adları ve komutlar](../evidence/002/t03a.md) | rustc, ESP-EMU ve unittest | Karar, mesaj, seri giriş, olaylar, kök teyidi ve dönüş sırası | 32 Rust, 32 araç | 32 + 32 geçti, dört kart testi açık |
| [T03b · test adları ve komutlar](../evidence/002/t03b.md) | Mac, TraceTests | Mesaj eşleştirme, topoloji, son örnek boşluğu ve kopma sonrası kök sürekliliği | 39/39 | 39/39, son toplu koşuda 72 geçti ve 4 kart testi atlandı |
| [T04 · InspectTests.test_inspect](../evidence/002/t04.md) | unittest | inspect tanınmadı | 1/1 | 1/1 |

### Uygulama sırasında doğrulanan sınırlar

- T01 için `cargo clean` öncesinde gerekli yerel referans [README’de](../../src/README.md) belirtilen dizinde de saklandı. İki kopyanın üç SHA-256 özeti karşılaştırıldı.
- T03’te otomatik yönetim açıkken Wi-Fi API çağrısı yapmamak için P’nin SoftAP SSID’si deney düzeneğinde haricen gözlenip BSSID ile birlikte X’e verilecek. T05’te eşleşme doğrulanamazsa geçişi çalıştırılamadı olarak kaydet.
- T03’te Mac, G03 doğrulaması sonrası R’nin STA adresini cihazlara bildirir. T05–T07’de geri dönüş ve geçiş onayları için ham olay ve örnek kayıtlarını birlikte denetle. Gönderim başlangıcını ve SDK dönüş kodunu ayrı kaydet.

## Sıralı işler

### T01 — 001 açılışını yeniden üret · K08

- [x] Firmware değişmeden önce 001 ELF, bootloader ve tabloyu ayrı dizine kopyala, SHA-256 özetlerini al. Mac temel testi `cargo +1.98.0 test --locked` geçmeli.
- [x] `tools/test_mesh002.py` içinde bölüm boyutuna eşit imajı kabul eden ve bir bayt taşmayı reddeden testleri yaz. `tools/mesh002.py` ile uygulama binarisini ölç, bölüm tablosunu çöz ve birleşik imaj üret.
- [x] `python3 tools/mesh002.py baseline` ile aynı uygulamayı 1 MiB ve 1984 KiB factory bölümlerinde çalıştır. İlkinde taşma, ikincisinde `Returned from app_main()` bekle. Taşan imajı yalnız bu emülasyon kontrolünde çalıştır.
- [x] Fark varsa 001 özetlerini, esptool seçeneklerini ve 0/0x8000/0x10000 ofsetlerini karşılaştır. Özgün tabloyu ve günlükleri koru.

### T02 — Deney firmware’ini sanal S3’te başlat · K08

- [x] T01 sonrası `firmware/Cargo.toml` ve `main.rs` içinde özelliği ayır. `mesh002/mod.rs` içinde başlangıç işareti, çalışma zamanı profil ve rol girişi ekle. Varsayılan derlemede deney işareti bulunmamalı.
- [x] README’deki ESP ortamını yükle. Her firmware değişiminden sonra şu komutlarla son imajı yeniden doğrula.

```sh
MCU=esp32s3 ESP_IDF_VERSION=v5.5.5 cargo +esp build --locked -p firmware \
  --features mesh002 --target xtensa-esp32s3-espidf -Zbuild-std=std,panic_abort
python3 tools/mesh002.py boot --timeout 30
```

- [x] Uygulama kendi bölümüne sığmalı ve 30 s içinde `MESH002_START` üretmeli. Reset, süre aşımı ve imaj taşmasını ayrı kaydet. Taşmada boyutu ve tabloyu incele, kart ayarını değiştirme. Geri dönüş için özelliği kapatıp 001 komutunu çalıştır.

### T03 — Mesh deneyini ve kayıt denetimini hazırla · K01–K06, K09

- [x] `decision.rs` içinde olayları ve monoton zamanı girdi olarak ver. Parent geçişi 60 s içinde doğrulanmazsa eski parent’a dönüş talebini, ikinci kökte hata üretilmesini ve yinelenen olayın süreyi uzatmamasını ayrı TDD döngülerinde sına. `radio.rs` aynı karar modülünün ürettiği eylemleri ESP-IDF çağrılarına dönüştürsün.
- [x] Mac’te `src/` dizininden her döngüde ve paket kapanışında aşağıdaki komutları çalıştır. Varsayılan Cargo testi yalnız `domain` paketini kapsar. RED için derleme başarılı olmalı ve ilgili davranış doğrulaması beklenen nedenle başarısız olmalı. GREEN ve REFACTOR sonrasında tüm karar testleri geçmeli.

```sh
mkdir -p target/mesh002/mac &&
rustc +1.98.0 --edition=2021 --test firmware/src/mesh002/decision.rs -o target/mesh002/mac/decision-tests &&
./target/mesh002/mac/decision-tests
```

- [x] T02 sonrası `test_mesh002.py` ile yapay günlüklerde 9/10 yanıtı, 2000/2001 ms sınırını, geç veya yinelenen mesajı, yanlış evreyi, ikinci kökü, reseti, eksik günlüğü ve 60/120 s sınırlarını sına. Yapay kayıtları kabul ölçümlerinden ayır.
- [x] `radio.rs` içinde tek görev üzerinden NVS, ağ arayüzleri, olay döngüsü, Wi-Fi ve Mesh başlatmayı yönet. A/B otomatik, C ortak sabit kök ayarı ve tek atanmış kök kullansın. Otomatik modda uygulama Wi-Fi taraması yapmasın. Yalnız X’te eski parent’ı sakla, manuel geçişi ve hata, zaman aşımı veya P kaybında geri dönüşü uygula.
- [x] `probe.rs` ve `mod.rs` ile saniyelik örnekleri, sıra numaralı istekleri ve kök yanıtlarını üret. `mesh002.py` her kayda ortak monoton alım zamanı eklesin. Spec’teki kimlikleri, BSSID, katman ve hata kodlarını sakla. Parolayı komut satırına veya günlüğe yazma.
- [x] `python3 -m unittest discover -s tools -p 'test_mesh002.py'` ve T02 komutlarını çalıştır. Geçerli 10 yanıtı say, tekrarda süreyi uzatma. Hatalı izde ilk sapmayı göster. SDK çağrısı başarısızsa kodu kaydet, test verisiyle başarı üretme.

### T04 — Sanal Mesh desteğini değerlendir · K09

- [x] T03 sonrası `python3 tools/mesh002.py inspect` ile ESP-EMU sürümü, yardım çıktısı ve [ağ kılavuzundaki](https://github.com/espressif/esp-emulator/blob/v1.5.0/docs/guides/NETWORKING.md) ortak radyo ve ayrı MAC seçeneklerini `docs/evidence/002/esp-emu/` altında belgele.
- [ ] **Koşul sağlanamadı.** Ortak radyo kurulabiliyorsa `python3 tools/mesh002.py pair` ile ayrı flash kopyaları ve günlüklerle iki S3 başlat. İki farklı MAC, hedef SoftAP ile eşleşen parent BSSID ve 10 eşleşen istek/yanıtı iki uçtan doğrula.
- [x] Yalnız sanal AP veya IP erişimi görülürse ilk eksik koşulu yaz. Belge sessizse desteği belirsiz bırak. Süreçleri kapat, K08–K09 sonuçlarını ve kart bekleyen işleri STATUS’a işle.

### T05 — Fiziksel düzeneği ve açılışları doğrula · K01–K03

- [ ] T03’te doğrulanan sürümle üç kartın etiket, flash kapasitesi, port ve beslemelerini eşleştir. `tools/mesh002.py` ve README’de kart için ayrı paketleme ve tablo denetimini tanımla. `python3 tools/mesh002.py preflight` üç uyumlu hedef göstermeden programlama yapma.
- [ ] Aynı doğrulanmış uygulamayı üç deney kartına yükle. Komutları, imaj özetlerini ve yerleşimi kaydet. Yalnız deneyin eski bağlantı durumunu temizle. Her koşuda seri kayıtları soğuk açılıştan önce başlat.
- [ ] `python3 tools/mesh002.py capture --profile A --scenario boot` komutunu A, B ve C için profil adını değiştirerek üçer bağımsız kez çalıştır. A’da router açık ve kök router’a bağlı olmalı. B’de aynı router kapalı, C’de ayrıca atanan kök doğrulanmalı.
- [ ] Son kart başlangıcından itibaren 120 s içinde G03’ü ara. Üç günlük, tek kök ve her iki uçta art arda 10 geçerli yanıtı kontrol et. Eksik kayıtta yeni koşu aç, seçim başarısızlığını ayrı sakla.

### T06 — Canlı parent değişimi ve geçersiz hedef · K04–K05

- [ ] T05’te çalışan her profilde üçer bağımsız yıldız başlangıcı kur. R’nin adresini kaydet. X ve P doğrudan R’ye bağlı değilse ilgili koşuyu çalıştırılamadı olarak işaretle.
- [ ] T05’in `capture` komutunda `--scenario move` kullan. X’i P’ye taşı. 60 s içinde aynı R, 1/2/3 katmanları, X’in P’ye ait BSSID’si ve G03 doğrulanmalı.
- [ ] Ayrı yıldız koşularında `--scenario missing` ile yayında olmayan BSSID’yi seç. Hemen hata veya 60 s zaman aşımı sonrası 60 s içinde R’ye dönüşü ölç. Bağlantı hiç kopmadıysa ayrı belirt.
- [ ] `docs/evidence/002/kart/` altına ilk sapmayı, kesintiyi ve müdahaleyi yaz. Eski parent geri kurulamazsa izi kapatıp yeni koşu başlat.

### T07 — Ara düğüm kaybı ve geri katılım · K06

- [ ] Her çalışan profil için üç bağımsız başarılı geçişten sonra T05’in `capture` komutunda `--scenario loss` kullan. K04 önkoşulu sağlanmazsa nedeni kaydet.
- [ ] P’nin bağımsız beslemesini kapat, Mac zamanını işaretle. 60 s içinde X’in R’ye bağlanmasını ve yanıtlarını kontrol et. P’yi 60 s sonunda aç, 120 s içinde G03’ü yeniden ara.
- [ ] P’nin beklenen yeniden açılışını R veya X resetinden ayır. P’nin seri portu dönünce aynı kimlikle kayda devam et. Eksik kanıtı veya elle müdahaleyi `docs/evidence/002/kart/` altında belirt.

### T08 — Kanıtları karşılaştır ve D07’yi değerlendir · K07

- [ ] `tools/test_mesh002.py` içinde karışık ortamlı örneklerde emülasyonun fiziksel sayımlara girmediğini ve 2/3 başarının tekrarlanabilir sayılmadığını doğrula.
- [ ] T05–T07 kayıtlarıyla `python3 tools/mesh002.py report --environment kart` çalıştır. `docs/evidence/002/sonuc.md` içinde her profil ve senaryo için deneme, başarı, süre, kesinti, kayıp, ilk hata ve müdahaleyi ham kayıtlarla karşılaştır.
- [ ] Başarısız, belirsiz ve çalıştırılamayan koşuları ayır. Yalnız 3/3 için tekrarlanabilirlik bildir. Eksik kayıt varsa ilgili kriteri açık tut. 004, 013 ve 016 için kullanılabilir koşulları yaz. D07 önerisini kullanıcıya sun, mimari değişikliğini kendiliğinden uygulama.

## Doğrulama kaydı

| Kriter | İş | Ortam ve sürüm | Komut veya deney | Gerçek sonuç ve kanıt |
|---|---|---|---|---|
| K08 | T01–T03 | Mac, ESP-EMU 1.5.0 | baseline, boot | [001 karşılaştırması geçti](../evidence/002/t01.md), [002 ilk açılışı geçti](../evidence/002/t02.md), [T03a imajı açıldı](../evidence/002/t03a.md) |
| K09 | T03–T04 | Mac, ESP-EMU 1.5.0 | inspect, koşullu pair | [Araştırma tamamlandı](../evidence/002/t04.md). Ortak radyo belirsiz, pair çalıştırılmadı |
| K01 | T03, T05 | Mac + 3 S3, IDF v5.5.5 | preflight, üç günlük | Kart bekliyor |
| K02 | T03, T05 | 3 S3, IDF v5.5.5 | A boot | Kart bekliyor |
| K03 | T03, T05 | 3 S3, IDF v5.5.5 | B ve C boot | Kart bekliyor |
| K04 | T03, T06 | 3 S3, IDF v5.5.5 | move | Kart bekliyor |
| K05 | T03, T06 | 3 S3, IDF v5.5.5 | missing | Kart bekliyor |
| K06 | T03, T07 | 3 S3, IDF v5.5.5 | loss | Kart bekliyor |
| K07 | T08 | Mac arm64 | report | Fiziksel kayıt bekliyor |

## T01–T04 sonucu

[Bağımsız tekrar ve tüm testler](../evidence/002/recheck/README.md) 15 Aralık 2026’da kaydedildi. S3 derlemesi ve açılış geçti. Mac’te 1 domain ve 32 Rust deney testi, Python’da 72 test geçti. Kart günlükleri gerektiren dört test atlandı. K08 geçti. K09 için ortak radyo ve iki yönlü trafik gösterilemedi. İki süreç aynı varsayılan adreslerle açıldı. Bu gözlem fiziksel Mesh hakkında karar verdirmez.

T03b analizinde iki uçtaki gözlem başlangıçları arasında bir saniyeden az fark ve örnek aralığı için yarım dönem tolerans varsayıldı. Bu değerleri T05’te seri kayıtlara göre yeniden değerlendir. T05–T08 ile K01–K07 açık. D07 kararı için fiziksel koşuları bekle.

## Tamamlanma

- [x] Plan onayı uygulamadan önce kaydedildi.
- [ ] Her yazılım davranışının TDD kaydı ve tam test çalıştırmasının sonucu eklendi.
- [ ] Mac testleri, son S3 derlemesi, emülasyon ve fiziksel kanıtlar ayrı değerlendirildi.
- [ ] Değişiklikler, günlüklerin gizliliği ve kanıt bağlantıları gözden geçirildi. Bu plan ve STATUS güncellendi. Açık kararlar ve fiziksel engeller belirtildi.
