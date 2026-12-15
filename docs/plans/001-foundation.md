# 001 — Project Foundation · Uygulama planı

[Onaylı spec](../specs/001-foundation.md) · 15 Aralık 2026 | Plan durumu: Tamamlandı | Kullanıcı onayı: 15 Aralık 2026

## Başlangıç koşulları

Önkoşul paket veya kart yok. Mac arm64 üzerinde ağ erişimi ve yeterli boş alan gerekli. 15 Aralık’ta yaklaşık 17 GiB boş alan görüldü. İndirme ve derleme öncesinde alanı yeniden kontrol et. Sürüm gerekçeleri spec’te. ESP araçları yalnız K03 ve K04’ün hedef kısmında gerekli.

Kullanıcının istediği sekiz dosya `~/Downloads/floor_is_lava-001.1El9Zy/` içine indirildi. Kurulum öncesi orada `shasum -a 256 -c SHA256SUMS` ile tekrar kontrol et. Rustup ve espup kendi indirmelerini yapabilir. ESP-IDF, alt modüller ve geçişli bağımlılıklar için ağ gerekecek.

## Dosya haritası

| Yol | Oluştur / değiştir | Sorumluluk |
|---|---|---|
| `../floor is lava` → `../floor_is_lava` | Taşındı | Aynı depo ve çalışma ağacını koru. |
| `src/Cargo.toml`, `src/Cargo.lock`, `src/rust-toolchain.toml` | Oluştur | Üyeler, çözülmüş bağımlılıklar ve Mac Rust sürümü |
| `src/crates/domain/{Cargo.toml,src/lib.rs}` | Oluştur | Bağımsız Mac testi |
| `src/firmware/{Cargo.toml,build.rs,src/main.rs}` | Oluştur | ESP-IDF bağımlılığı, bağlayıcı ayarlarının aktarımı ve giriş noktası |
| `src/.cargo/config.toml`, `src/.gitignore` | Oluştur | Hedefe özel ayarlar ve yerel çıktılar |
| `src/README.md`, `docs/STATUS.md`, bu plan | Oluştur / güncelle | Tekrar kurulum, sonuçlar ve kanıt |

## Sıralı işler

### T01 — Proje yolunu ve Mac ortamını hazırla

- [x] 15 Aralık 2026’da ayrı kullanıcı izniyle klasör `floor_is_lava` olarak taşındı. Git durumu korundu. Eski yol sembolik bağlantı. İki yoldan aynı Hindsight bankası ve beş sayfa kimliği doğrulandı.
- [x] Kalan işler için plan onayını kaydet. K01–K04 için `pwd -P` ve `git rev-parse --show-toplevel` çıktılarında yeni fiziksel yolu doğrula.
- [x] Mevcut araçları denetle. Eksikse doğrulanmış rustup-init ile Rust 1.98.0 kur. Kabuk profilindeki mevcut Cargo satırını çoğaltma. `rustc +1.98.0 -Vv` ve `cargo +1.98.0 -V` ile arm64 ortamını kaydet.
- [x] Kurulum hatasında mevcut araçları silmeden tanıyı kaydet.

### T02 — İki üyeyi ayır ve Mac testini çalıştır

- [x] T01 sonrası `src/` içinde manifest bulunmadığını kontrol et. K01 ve K02 için sanal workspace, varsayılan `domain`, Mac araç zinciri dosyası ve iki üyenin manifestlerini oluştur. Firmware’e `esp-idf-sys = "=0.38.1"` ekle. Gerekli build bağımlılıklarını kilitle.
- [x] Domain içinde örneğin `host_is_macos_arm64` testiyle hedef işletim sistemini ve mimariyi doğrula. İş kuralı ekleme. `cargo +1.98.0 generate-lockfile` çalıştır.
- [x] `src/` içinde `cargo +1.98.0 metadata --locked --no-deps --format-version 1` ve `cargo +1.98.0 tree --locked -p domain` ile iki üyeyi ve ESP bağımsızlığını kontrol et.
- [x] ESP ortamı olmadan boş çıktı dizininde `cargo +1.98.0 test --locked` çalıştır. En az bir test geçmeli. ESP derlenirse varsayılan üyeyi, bağımlılıkları ve hedef ayarlarını düzelt.

### T03 — S3 için ELF üret

- [x] T02 sonrası K03 için espup 0.17.1 ile Xtensa 1.98.1.0 ve rust-src, ldproxy 0.3.5, gerekli Python, CMake ve Ninja araçlarını doğrula veya kur. `rustc +esp -Vv` ve kurulum etiketini kaydet.
- [x] `src/.cargo/config.toml` içinde ldproxy ve espidf_time64 ayarlarını ESP-IDF hedefine sınırla. Firmware build betiğinde ESP-IDF bağlama seçeneklerini aktar. Girişte `esp_idf_sys::link_patches()` çağır. Yerel SDK ve derleme çıktılarını Git dışında tut.
- [x] `src/` içinde boş hedef çıktı diziniyle `MCU=esp32s3 ESP_IDF_VERSION=v5.5.5 cargo +esp build --locked -p firmware --target xtensa-esp32s3-espidf -Zbuild-std=std,panic_abort -v` çalıştır. SDK sürümünü ve son bağlama kaydını incele. `file target/xtensa-esp32s3-espidf/debug/firmware` yeni bir 32 bit Xtensa ELF göstermeli.
- [x] Hata durumunda ilk tanıyı, SDK yolunu ve sürümleri kaydet. Mac testini koru. Sürüm değişikliği gerekirse gerekçeyi spec’e işle ve etkilenen doğrulamaları yinele.

### T04 — Yeniden üretilebilirliği doğrula

- [x] T02 ve T03 geçince `src/README.md` içinde kurulum ve ortam ayrımını belgele. K04 için yeni kabukta `src/` altında `shasum -a 256 Cargo.lock` çalıştır.
- [x] Önce K02’yi, sonra hedef ortamını yükleyip K03’ü temiz çıktı dizinleriyle tekrarla. Kilit özetini yeniden al. İki sonuç ve sürümler eşleşmeli, özet aynı kalmalı.
- [x] Sapmada farkı kaydet ve K04’ü açık bırak. Yeni dosyaları ve Git durumunu incele. Kanıtları aşağıya, özeti STATUS’a yaz.

## Doğrulama kaydı

| Kriter | İş | Ortam ve sürüm | Komut veya deney | Gerçek sonuç ve kanıt |
|---|---|---|---|---|
| K01 | T01–T02 | Mac Rust 1.98.0 | metadata, tree | Geçti. İki üye, tek varsayılan domain, bağımlılık yok. |
| K02 | T02 | Mac arm64, ESP ortamı kapalı | test --locked | Geçti. ESP araçları kurulmadan önce 1 başarılı, 0 hata. |
| K03 | T03 | Xtensa 1.98.1.0, IDF v5.5.5 | build ve file | Geçti. 3 dk 46 sn, 16.500.120 bayt statik Xtensa ELF. |
| K04 | T04 | Yeni kabuk, aynı sürümler | K02, K03 ve SHA-256 | Geçti. 1 test başarılı, 0 hata. İkinci derleme 57,09 sn. Kilit aynı. |

### 15 Aralık 2026 · Yerel kanıt

- Çalışma dizini `/Users/defne/Documents/ChatGPT/floor_is_lava/src`. macOS 27.2.1 (26B131), arm64. Fiziksel kart kullanılmadı. [Çalıştırma komutları](../../src/README.md) T02–T04 ile birlikte yeniden üretim içindir.
- Mac rustc 1.98.0 (`88d9e12ae`), Cargo 1.98.0 (`797e8a9bc`). K01 metadata ve tree çıkışı 0. K02 ilk koşuda yalnız domain derlendi. Tekrarda `env -i` ve `zsh -f` altında PATH yalnız Cargo ve rustc vekilleri ile sistem araçlarını içerdi. İki koşuda da `tests::host_is_macos_arm64` başarılı, çıkış 0.
- espup 0.17.1, rustc 1.98.1-nightly (`183f762d6`, Xtensa 1.98.1.0), ldproxy 0.3.5, esp-idf-sys 0.38.1, embuild 0.33.7, Python 3.11.15, CMake 3.30.2 ve Ninja 1.12.1. ldproxy sürümü `cargo install --list` ile doğrulandı. Bağımsız `ldproxy --version` çağrısı bağlayıcı girdisi beklediğinden hata verdi.
- İki derlemede çıkış 0. SDK kaydı `Using esp-idf v5.5.5`, sdkconfig `CONFIG_IDF_TARGET="esp32s3"`. `file` çıktısı `ELF 32-bit LSB executable, Tensilica Xtensa`. İki ELF de 16.500.120 bayt. `xtensa-esp-elf-nm` ile `app_main`, `esp_startup_start_app` ve `vTaskStartScheduler` görüldü.
- Tekrar öncesinde `cargo +1.98.0 clean` ile target kaldırıldı. SDK önbelleği korundu. Önceki ve sonraki Cargo.lock SHA-256 özeti `7fa05bede27d88408be1a6d847f68cb7d28bf3f798db06a6778673b6ffb32fe8`. Yerel ayrıntılı derleme kayıtları `src/.embuild/logs/build` ve `repeat` içinde.
- `cargo +1.98.0 fmt --all -- --check` ve `git diff --cached --check` geçti. Sürüm değişikliği gerekmedi. D02 korundu. D07–D09 bu pakette sınanmadı.

## Tamamlanma

- [x] Plan onayı uygulamadan önce kaydedildi.
- [x] Kabul sonuçları ve sapmalar kaydedildi. Kart testi kapsam dışında tutuldu.
- [x] Değişiklikler gözden geçirildi. İlgili kararlar ve STATUS.md güncellendi.
