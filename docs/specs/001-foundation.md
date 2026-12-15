# 001 — Project Foundation · Spec

Durum: Onaylandı | Tarih: 15 Aralık 2026 | Bağımlılıklar: Yok | Kullanıcı onayı: 15 Aralık 2026

## Amaç ve kapsam

[001](../ROADMAP.md) tamamlandığında geliştirici aynı `src/` workspace’inde ESP araçları olmadan Mac testini çalıştırabilecek ve ayrı bir komutla ESP32-S3 için Rust `std` kullanan, ESP-IDF/FreeRTOS ile bağlanmış bir ELF üretebilecek. İki sonuç ayrı ayrı kanıtlanacak.

[D02](../DECISIONS.md) ve [mimari taslak](../ARCHITECTURE.md) uyarınca ilk iki üye bağımsız `crates/domain` kütüphanesi ve `firmware` çalıştırılabilir paketi. Domain yalnızca test altyapısını sınar. Karo tipleri ve kuralları 005’e ait. Diğer üyeler ihtiyaç doğduğunda eklenir.

Kart programlama, açılış, mesh, GPIO, sensör, LED, oyun, simülatör ve fiziksel ölçüm kapsam dışı. D07–D09 açık kalır. Arduino deneyi ve ayrı lisanslı referans depo kullanılmaz.

## Araştırma ve varsayımlar

**Yerel gözlem · 15 Aralık 2026.** `src/` boş. `sw_vers` ve `uname -m` macOS 27.2.1 (26B131), arm64 gösterdi. `xcode-select -p` çıktısı `/Library/Developer/CommandLineTools`. Git 2.39.5 ve Python 3.9.6 mevcut. `command -v` ile PATH’te rustup, rustc, cargo, espup, ldproxy, espflash, cmake ve ninja bulunamadı. Zsh açılışında `~/.cargo/env` bulunamadı uyarısı var. Kurulum yapılmadı. Python ve yerel araçların yeterliliği henüz sınanmadı.

**Deneme için onaylanan sürümler.** Aşağıdaki sürümler K02–K04 ile bu Mac’te doğrulandı.

| Bileşen | Aday | Dayanak |
|---|---|---|
| Mac Rust ve Cargo | [Rust 1.98.0 dağıtımı](https://static.rust-lang.org/dist/channel-rust-1.98.0.toml), `aarch64-apple-darwin` | [Cargo workspace](https://doc.rust-lang.org/cargo/reference/workspaces.html) ortak kilit dosyası ve varsayılan üye seçimini destekliyor. |
| S3 Rust | [Xtensa v1.98.1.0](https://github.com/esp-rs/rust-build/releases/tag/v1.98.1.0), [espup v0.17.1](https://github.com/esp-rs/espup/releases/tag/v0.17.1) | İki yayında da Apple Silicon paketi var. [Espressif Rust rehberi](https://docs.espressif.com/projects/rust/book/getting-started/toolchain.html) S3 için Xtensa derleyicisini gerektiriyor. |
| SDK ve Rust bağları | [ESP-IDF v5.5.5](https://github.com/espressif/esp-idf/releases/tag/v5.5.5), `esp-idf-sys = "=0.38.1"`, native | [Bu sürümün CI matrisi](https://github.com/esp-rs/esp-idf-sys/blob/v0.38.1/.github/workflows/ci.yml) S3 ile v5.5.5’i Ubuntu’da birlikte kapsıyor. Mac sonucu plan kaydında. |
| Bağlayıcı ve standart kütüphane | [ldproxy 0.3.5](https://crates.io/crates/ldproxy/0.3.5), `espidf_time64`, `std,panic_abort` | [esp-rs şablonu](https://github.com/esp-rs/esp-idf-template/blob/master/cargo/.cargo/config.toml) ve [derleme seçenekleri](https://github.com/esp-rs/esp-idf-sys/blob/v0.38.1/BUILD-OPTIONS.md). |

[Referans kart](../HARDWARE.md) ESP32-S3-DevKitC-1 v1.1. 001’de kart gerekmez. S2 Mini hedef olarak kullanılamaz. İlk bağımlılık indirmelerinde ağ erişimi varsayılır. Klasör 15 Aralık 2026’da `floor is lava` adından `floor_is_lava` adına taşındı. Bu tercih boşluk kaynaklı yol riskini azaltır. Mevcut yolda derleme hatası gözlenmedi çünkü derleme denenmedi.

## Gereksinimler

| Kimlik | Davranış veya performans hedefi | Koşul ve ölçüm yöntemi |
|---|---|---|
| G01 | `src/` tek Cargo workspace köküdür. Varsayılan üye yalnızca `domain` olur. | Cargo metadata iki üyeyi ve tek varsayılan üyeyi gösterir. ESP bağımlılıkları domain ağacına girmez. |
| G02 | Mac testi yalnızca sabitlenmiş standart Rust dağıtımıyla çalışır. | ESP ortamı yüklenmeden en az bir adlandırılmış Rust testi çalışır. S3 hedefi workspace geneline dayatılmaz. |
| G03 | `firmware` S3 için ESP-IDF ve Rust std ile son bağlama aşamasını tamamlar. | Hedef, SDK sürümü, bağlama kaydı ve ELF mimarisi birlikte doğrulanır. |
| G04 | Aynı kaynak ve sürüm seçimleri yeni bir kabukta yeniden kullanılabilir. | Sürüm tanımları ve ortak `src/Cargo.lock` sürüm kontrolüne alınır. Kurulum önkoşulları, çalışma dizini, ortam ve komutlar belgelenir. İkinci çalıştırmada kilit değişmez. |

## Veri ve arayüzler

Komutların çalışma dizini `src/`. Mac tarafı `domain` test sonucunu, hedef tarafı `firmware` ELF dosyasını üretir. `+esp` yerel araç zinciri adıdır. Ad tek başına sürüm kanıtı sayılmaz. Kurulan dağıtım etiketi ve iki derleyicinin `rustc -Vv` çıktısı kaydedilir.

Hedef girdileri `MCU=esp32s3`, `ESP_IDF_VERSION=v5.5.5` ve `xtensa-esp32s3-espidf`. Firmware giriş noktası [esp_idf_sys::link_patches()](https://github.com/esp-rs/esp-idf-sys/blob/v0.38.1/src/lib.rs) çağrısını içerir. SDK yapılandırması firmware’e aittir. Uygulama verisi, olay protokolü, zaman birimi ve kalıcı durum bu pakette yok.

## Durum geçişleri ve hatalar

| Başlangıç | Olay ve koşul | Etki | Son durum | Kurtarma |
|---|---|---|---|---|
| Mac hazır | ESP araçları yok | Yalnız Mac testi çalışabilir | K03 açık | Hedef önkoşullarını sağla ve K03’ü yinele. |
| Derleme istendi | İndirme, yol veya bağlama hatası | Komut hatası ve ilk anlamlı tanı kaydedilir. Eski ELF kabul edilmez. | İlgili kriter açık | Aynı sürümlerle yeniden dene. Yol hatasında gerçek çalışma dizinini ve eski yola başvuran ayarları denetle. |
| Komut tamamlandı | Yanlış hedef, sürüm sapması veya sıfır test | Çıkış kodu 0 olsa da kanıt reddedilir. | İlgili kriter açık | Ortamı düzelt. Aday değişecekse gerekçeyi ve spec’i güncelle. |
| İki doğrulama geçti | Yeni kabukta tekrar | Kilit ve sonuçlar karşılaştırılır. | K04 geçti veya açık | Farkı kaydet ve etkilenen testi tekrarla. |

Çalışan cihaz bulunmadığından cihaz sıfırlama ve bağlantı kaybı senaryoları yoktur.

## Kabul ve testler

K01–K04 geçti. [Doğrulama kaydı](../plans/001-foundation.md) sonuçları içerir. Her çalıştırmada tarih, işletim sistemi, araç sürümleri, çalışma yolu, komut, çıkış kodu ve ilgili çıktı kaydedilir. Kart alanı “bağlı kart yok” olarak işaretlenir.

| Kriter | Gereksinim | Ortam | Başlangıç ve eylem | Ölçülebilir beklenen sonuç |
|---|---|---|---|---|
| K01 | G01 | Mac | `cargo +1.98.0 metadata --locked --no-deps --format-version 1` ve `cargo +1.98.0 tree --locked -p domain` | İki komut da 0 döner. Kök `src/`, üyeler `domain` ve `firmware`, varsayılan yalnız `domain`. Domain ağacında ESP paketi yok. |
| K02 | G02 | Mac arm64 | ESP araçları PATH dışında, IDF ortamı yüklenmemiş ve derleme çıktı dizini boşken `cargo +1.98.0 test --locked` | Çıkış 0. En az bir domain testi geçti, başarısız test sayısı 0. Firmware veya ESP-IDF derlenmedi. |
| K03 | G03 | Mac → S3 | Hedef ortamı hazır ve çıktı dizini boşken `cargo +esp build --locked -p firmware --target xtensa-esp32s3-espidf -Zbuild-std=std,panic_abort -v`. Çıktıyı `file target/xtensa-esp32s3-espidf/debug/firmware` ile incele. | Derleme 0 döner. Kayıtta S3, IDF v5.5.5 ve ESP-IDF ile bağlama doğrulanır. Yeni, sıfırdan büyük, 32 bit Xtensa ELF çalıştırılabilir dosyası bulunur. |
| K04 | G04 | Mac ve S3 derlemesi | Yeni kabukta belgelenen ortamlarla K02 ve K03’ü tekrar et. Önce ve sonra `shasum -a 256 Cargo.lock` çalıştır. | İki sonuç tekrar geçer, sürümler eşleşir, kilit özeti aynıdır. ELF dosyalarının bayt düzeyinde eşitliği aranmaz. |

## Açık sorular ve onay

15 Aralık 2026’da kullanıcı spec’i onayladı. İlk üyeler `domain` ve `firmware` olacak. Diğerleri ihtiyaç doğdukça eklenecek. Proje klasörünün yeni adı `floor_is_lava`, Cargo kökü `floor_is_lava/src/` olacak. Gerekli araçların indirilmesi istendi.

Açık kullanıcı kararı kalmadı. [Uygulama planı](../plans/001-foundation.md) 15 Aralık 2026’da onaylandı ve tamamlandı.
