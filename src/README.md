# Floor is Lava · Rust workspace

Komutları gerçek proje yolundaki `floor_is_lava/src` dizininde çalıştır. Mac için varsayılan üye `crates/domain`, ESP32-S3 için ayrı seçilen üye `firmware`. [001 spec’i](../docs/specs/001-foundation.md) kapsamı ve [doğrulama kaydı](../docs/plans/001-foundation.md) sonuçları açıklar.

## Mac testi

Apple Silicon Mac, Xcode Command Line Tools, Git ve rustup gerekir. İlk kurulumda [rustup](https://rustup.rs/) ile Rust 1.98.0 minimal profilini kur. Cargo komutları için `~/.cargo/bin` PATH’te olmalı. İlk indirmeler ağ erişimi gerektirir.

```sh
rustup toolchain install 1.98.0 --profile minimal
cargo +1.98.0 metadata --locked --no-deps --format-version 1
cargo +1.98.0 tree --locked -p domain
cargo +1.98.0 test --locked
```

`host_is_macos_arm64` testi çalıştığı işletim sistemi ve mimariyi denetler. ESP ortamı gerekmez. `--workspace` hedefe özel firmware’i de seçeceğinden Mac testine ekleme.

## ESP32-S3 için derleme

İlk kurulumda [espup 0.17.1](https://github.com/esp-rs/espup/releases/tag/v0.17.1) Apple Silicon çalıştırılabilir dosyasını `espup` adıyla PATH’e ekle. Aşağıdaki kurulum yalnızca S3 ve Rust std içindir.

```sh
espup install --targets esp32s3 --std --toolchain-version 1.98.1.0
cargo +1.98.0 install ldproxy --version 0.3.5 --locked
```

Hedef kabuğunda Python 3.11.15 kullan. Bu Mac’te Python’u uv yönetiyor. Python zaten PATH’te doğru sürümdeyse ilk satırı atla.

```sh
export PATH="$(dirname "$(uv python find 3.11.15)"):$PATH"
. "$HOME/export-esp.sh"
rustc +esp -Vv
MCU=esp32s3 ESP_IDF_VERSION=v5.5.5 cargo +esp build --locked -p firmware \
  --target xtensa-esp32s3-espidf -Zbuild-std=std,panic_abort -v
file target/xtensa-esp32s3-espidf/debug/firmware
```

`+esp` yerel araç zincirinin adıdır. Derleyici çıktısında `1.98.1.0` etiketini doğrula. Beklenen ürün 32 bit Xtensa ELF dosyasıdır. Bu işlem kartı programlamaz.

## Temiz tekrar

`esp-idf-sys` ilk derlemede ESP-IDF ve alt modüllerini, CMake, Ninja, Xtensa araçlarını ve Python ortamını `.embuild/` altında hazırlar. SDK indirmeleri Cargo kilit dosyasının dışında kalır. Bu yüzden hedef komutunda `ESP_IDF_VERSION` değerini koru. Bu workspace için doğrulanan SDK etiketi `v5.5.5`, Git revizyonu `b774170ff46c393eeb5e495ea37936038d3f4f4f`.

1. Yeni bir kabukta `shasum -a 256 Cargo.lock` çalıştır.
2. Üretilen çıktıları temizlemek için `cargo +1.98.0 clean` çalıştır. Bu komut `target/` içindeki önceki ELF dosyasını da siler. SDK önbelleğini korur.
3. Önce Mac testini, ardından ESP ortamını yükleyip hedef derlemesini tekrarla.
4. Kilit özetini yeniden al. İki özet aynı olmalı. `file` çıktısında Xtensa, aşağıdaki kontrollerde S3 ve seçilen SDK sürümü görünmeli.

```sh
grep '^CONFIG_IDF_TARGET=' target/xtensa-esp32s3-espidf/debug/build/esp-idf-sys-*/out/sdkconfig
grep '^Using esp-idf ' target/xtensa-esp32s3-espidf/debug/build/esp-idf-sys-*/stderr
shasum -a 256 Cargo.lock
```

## 002 · Mesh deneyini sanal S3’te çalıştırma

[Plan ve doğrulama kaydı](../docs/plans/002-mesh-feasibility.md) ile [deney koşulları](../docs/specs/002-mesh-feasibility.md) birlikte okunmalı. Komutlar `src/` dizini ve yukarıdaki ESP hedef kabuğu içindir. [ESP-EMU 1.5.0](https://github.com/espressif/esp-emulator/releases/tag/v1.5.0) Apple Silicon ikilisinin yolu `~/.local/opt/esp-emu-1.5.0/esp-emu-1.5.0-aarch64-apple-darwin/esp-emu`. Araç Python 3.11 ve esptool 4.14.0 için yerel IDF ortamını kullanır.

### 001 kontrolü

`baseline` ve `TEST_001=1` ilk deneye ait üç dosyanın [SHA-256 özetlerini](../docs/evidence/002/esp-emu/001/SHA256SUMS) doğrular. Bu dosyalar Git’e dahil edilmedi. Bu Mac’te `cargo clean` sonrasında kaybolan yerel referansı aşağıdaki komutlarla geri alabilirsin. Yeni ELF’i eski referansın üzerine yazma.

```sh
source .embuild/espressif/python_env/idf5.5_py3.11_env/bin/activate
export PYTHONDONTWRITEBYTECODE=1
mkdir -p target/mesh002/esp-emu/001
cp .embuild/mesh002/001/{firmware,bootloader.bin,partition-table.bin} target/mesh002/esp-emu/001/
python3 tools/mesh002.py baseline
```

İlk sanal açılışta beklenen taşma ve ikinci açılışta uygulamanın dönmesi birlikte sınanır. [T01 kanıtları](../docs/evidence/002/t01.md) ilk referansı açıklar.

### 002 derleme ve test

```sh
MCU=esp32s3 ESP_IDF_VERSION=v5.5.5 cargo +esp build --locked -p firmware \
  --features mesh002 --target xtensa-esp32s3-espidf -Zbuild-std=std,panic_abort
source .embuild/espressif/python_env/idf5.5_py3.11_env/bin/activate
export PYTHONDONTWRITEBYTECODE=1
python3 tools/mesh002.py boot --timeout 30
TEST_001=1 TEST_002=1 python3 -m unittest discover -s tools
```

`boot` son derlenen debug ELF’ini kullanır. Varsayılan derleme deney işaretini üretmez. `MESH002_START` deney görevinin başladığını gösterir. Mesh bağlantısı için ayrıca düğüm kimlikleri, parent ve çift yönlü trafik ölçülür.

**Kartı programlamadan önce** model, flash kapasitesi, bölüm tablosu, uygulama boyutu ve ofsetleri doğrula. `tools/mesh002-emu.csv` yalnız sanal 2 MiB flash içindir. 1984 KiB factory bölümü ve üretilen birleşik emülasyon imajı fiziksel kurulum için onaylanmadı.

### Seri giriş ve deney kaydı

Sanal S3, `MESH002_START` sonrasında UART0 üzerinde CR sonlu satırlar bekler. İlk satır A profili için `A auto`, B için `B auto`, C için bir düğümde `C root` ve diğerlerinde `C node`. A ve B aynı router yapılandırmasını kullanır. B ile C’de router kapalıdır.

İkinci satır `RUN <koşu> <kanal> <mesh_id> <router_ssid> <router_parolası> <mesh_parolası>` biçimindedir. Koşu kimliği u32, kanal ondalık, diğer alanlar boşluksuz onaltılık baytlardır. Mesh kimliği 6 bayt, SSID 1–32 bayt ve deneye ait parolalar 8–63 bayttır. Onaltılık gösterim kolayca geri çevrilebilir. Gerçek parolaları komut geçmişine, loglara veya depoya yazma. Emülatör testleri yalnız sabit yapay girişler kullanır.

`MESH002` satırlarında `sta` cihazın istasyon adresi, `ap` kendi SoftAP adresi, `parent` üst düğümün SoftAP adresidir. `ms` kartın yerel süresidir. Kartlar arası sıralama Mac’in monoton kayıt zamanı ile yapılır. Sanal erişim noktasına bağlanma veya SDK’nın sıfır döndürmesi, düğümler arasında Mesh trafiğini tek başına doğrulamaz.

[Seri komutların ve ham kayıtların ayrıntıları](../docs/evidence/002/t03a.md) deney raporunda yer alır. Mac’te karar, seri giriş ve mesaj testleri için ESP ortamı gerekmez.

```sh
cargo +1.98.0 test --locked --offline
mkdir -p target/mesh002/mac
rustc +1.98.0 --edition=2021 --test firmware/src/mesh002/decision.rs -o target/mesh002/mac/decision-tests &&
  ./target/mesh002/mac/decision-tests
```

Güncel deney derlemesinden sonra tek sanal cihazda Wi-Fi ve Mesh çağrılarını da çalıştırmak için IDF Python ortamında `TEST_001=1 TEST_002=1 TEST_RADIO=1 python3 -m unittest discover -s tools` kullan. Kart izleri olmadan `HardwareTests` atlanır.

### T03 günlük analizi

`tools/mesh002.py` içindeki `stamp` ve `parse_line` ortak Mac alım zamanını ve seri satırı işler. `match_probes` aynı koşu, evre, kaynak ve sıra için gönderim başlangıcını, dönüş kodunu ve iki uçtaki yanıt kayıtlarını eşler. `g03` için `parents` beklenen çocuk STA adresinden üst düğümün STA adresine eşlemedir. Gözlenen BSSID, üst düğümün SoftAP adresiyle karşılaştırılır. [Analiz varsayımları](../docs/evidence/002/t03b.md) fiziksel seri akışında yeniden değerlendirilecek. Kontrollü girdi testleri için `python3 -B -m unittest discover -s tools -p test_mesh002.py -k TraceTests` kullan. Üç seri porttan kayıt toplama T05’te yapılacak.

### T04 emülatör desteği

`python3 tools/mesh002.py inspect` yerel emülatörün sürümünü ve seçeneklerini gösterir. [K09 incelemesinde](../docs/evidence/002/t04.md) iki sanal cihaz için ortak radyo ortamı doğrulanamadı. Bağımsız imaj kopyalarındaki rol ve adres gözlemleri trafik testi kapsamına alınmadı. Bu nedenle koşullu `pair` komutu uygulanmadı.
