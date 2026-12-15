# 002 · Bağımsız tekrar

15 Aralık 2026, Mac arm64, ESP-EMU 1.5.0, ESP-IDF v5.5.5, Xtensa 1.98.1.0. [T03a ile aynı sanal S3 imajı](../esp-emu/003/SHA256SUMS). Yeniden derleme ve açılışta birleşik imaj SHA-256 özeti `60f56d8391b423456ea660fcc0334453063d6e3e1edd8b60796f4565003d5f7b` ile eşleşti.

İlk istekten sonra da gözlemlemek için `src/` altında yalnız yapay test değerleriyle çalıştırıldı.

```sh
~/.local/opt/esp-emu-1.5.0/esp-emu-1.5.0-aarch64-apple-darwin/esp-emu \
  --chip esp32s3 --firmware target/mesh002/esp-emu/002/emu.bin --timeout 6s \
  --inject-on MESH002_START --inject 'A auto\rRUN 1 6 021122334455 74657374 4141414141414141 4242424242424242\r'
```

[Altı saniyelik kayıtta](long-trial.log) tek güç açılışı, 321–5320 ms arasında altı SAMPLE ve altı REQUEST gözlendi. Üst düğüm yoktu. Altı gönderim de 16395 döndürdü. Koşu zaman sınırında sonlandı. Bu tek düğümlü gözlem fiziksel A profilinin kabul koşusu değildir.

## T01–T04 toplu doğrulama

[Çıktı ve test adları](full.log) · [README](../../../../src/README.md) ortamı, `src/` dizini, Python 3.11.15, esptool 4.14.0, Mac Rust 1.98.0.

```sh
export PYTHONDONTWRITEBYTECODE=1
MCU=esp32s3 ESP_IDF_VERSION=v5.5.5 cargo +esp build --locked -p firmware --features mesh002 --target xtensa-esp32s3-espidf -Zbuild-std=std,panic_abort
source .embuild/espressif/python_env/idf5.5_py3.11_env/bin/activate
python3 tools/mesh002.py boot --timeout 30
cargo +1.98.0 test --locked --offline
rustfmt +1.98.0 --edition 2021 --check firmware/src/main.rs
rustc +1.98.0 --edition=2021 --test firmware/src/mesh002/decision.rs -o target/mesh002/mac/decision-tests
./target/mesh002/mac/decision-tests
TEST_001=1 TEST_002=1 TEST_RADIO=1 python3 -m unittest discover -s tools -v
shasum -a 256 target/mesh002/esp-emu/002/emu.bin
```

S3 derlemesi, rustfmt kontrolü ve açılış geçti. Domain 1/1, karar ve ileti testleri 32/32. Python 76 testten 72 geçti. Kart izlerini bekleyen HardwareTests sınıfındaki test_loss, test_move, test_probes ve test_unreachable atlandı. İmaj özeti değişmedi.
