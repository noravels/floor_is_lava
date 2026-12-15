# Durum · 15 Aralık 2026

**001 Project Foundation tamamlandı.** [Spec](specs/001-foundation.md) ve [plan](plans/001-foundation.md) 15 Aralık 2026’da onaylandı. K01–K04 geçti. 002 spec’i onaylandı. 002 planı onaylandı. 003–024 için onay yok.

D10–D12 gereksinimleri mimariye ve yol haritasına eklendi. Dört yön, çalışırken sök-tak, otomatik toparlanma ve BLE ile duraklatma/devam henüz uygulanmadı. Bu gereksinimler 001 kapsamı dışında.

**D13 · Dinamik zemin** — 15 modül başlangıç örneğidir. Tüm oyunların keşfedilen yerleşimle çalışması ve 15 → 18 modül genişlemesi gereksinim olarak kaydedildi. Uygulama ve kapasite ölçümleri bekliyor. 002’nin deney kapsamı değişmedi.

**D14 · LDR ve TCRT5000** — [Bağlantı çizimi](ldr-n16r8.png) ve karo başına analog profil gereksinimleri hazır. İki tür ve karma modüller için sürücü, BLE, simülatör ve fiziksel doğrulama bekliyor. 002 kapsamı değişmedi.

**TDD** — [Çalışma kuralı](../AGENTS.md) tüm yazılım geliştirmeleri için geçerli. 002 planına ve şablonlara test öncelikli adımlar eklendi. 001’deki Mac ortam testi geçiyor. 001 için geçmiş RED kaydı bulunmuyor.

## Sonraki oturum

**002 Mesh Feasibility · Fiziksel deney bekleniyor.** [Spec](specs/002-mesh-feasibility.md) 15 Aralık 2026’da onaylandı. [Plan](plans/002-mesh-feasibility.md) 15 Aralık 2026’da onaylandı. T01–T04 incelemesi tamamlandı. T05 için üç S3’ün modelini, revizyonunu, seri erişimini, flash kapasitesini ve kontrol edilebilir 2,4 GHz router’ı doğrula. Kart tablosunu doğrulamadan programlama yapma.

## Kanıt ve engeller

- 15 Aralık 2026 · [T01–T04 tekrar kaydı](evidence/002/recheck/README.md). K08 geçti. S3 imajı 1.955.072 bayt, sanal uygulama bölümü 2.031.616 bayt. Varsayılan 1 MiB bölüme sığmıyor. 33 Rust ve 72 Python testi geçti. Fiziksel iz gerektiren dört test atlandı.
- [K09 incelemesi](evidence/002/t04.md) tamamlandı. ESP-EMU 1.5.0 altında iki bağımsız S3 aynı varsayılan STA ve SoftAP adreslerini gösterdi. Ortak radyo ortamı doğrulanamadı. Karşılıklı Mesh trafiği ve D07 açık. [T03a](evidence/002/t03a.md) komutları ve [T03b](evidence/002/t03b.md) analiz varsayımları fiziksel deneyde sınanacak.

- 15 Aralık 2026 · S3 kartları kargoda. Mac arm64 üzerinde `src/` içinde `cargo +1.98.0 test --locked --offline` geçti (1/1). Emülasyon için `~/.local/opt/esp-emu-1.5.0/` altında Espressif esp-emu 1.5.0 kuruldu. 001 debug ELF’i esptool 4.14.0 ile paketlendi (ESP-IDF v5.5.5, S3, DIO 80 MHz, 2 MB). Bootloader, tablo ve uygulama ofsetleri sırasıyla `0`, `0x8000`, `0x10000`. Varsayılan 1 MiB bölüme 1.097.360 baytlık uygulama sığmadı (`original.log`). Yalnız emülatör kopyasında factory bölümü 1984 KiB yapıldığında aynı uygulama açıldı (`emu.log`). Kurulum dizininde `./esp-emu-1.5.0-aarch64-apple-darwin/esp-emu --chip esp32s3 --firmware floor001-emu.bin --timeout 30s --exit-on 'Returned from app_main'` ile tekrarlanabilir. 001 derleme sonucu geçerli. Kart programlamadan önce imaj boyutu ve bölüm uyumu çözülmeli. Mesh ve fiziksel kart doğrulaması açık.

- 002 için ESP-IDF v5.5.5 kaynakları ve mevcut S3 Rust bağlamaları [incelendi](specs/002-mesh-feasibility.md#araştırma-ve-varsayımlar). D07 açık. Üç S3 ve router erişimi teyit bekliyor. Fiziksel deney yapılmadı.

- 15 Aralık 2026’da kullanıcı klasör taşımasını ayrıca onayladı. `floor_is_lava` gerçek dizin, eski `floor is lava` yolu sembolik bağlantıdır. Git durumu taşıma sırasında korundu. Hindsight yeni yoldan `mapPathToBank` ile `coding-agent::floor is lava` bankasına bağlandı. İki yolda ayrı süreçlerden aynı beş sayfa kimliği doğrulandı.

- Faz 0 çıktısı kök AGENTS.md, beş konu belgesi ve iki şablon.
- 001 için Mac ortamı ve resmi kaynaklar [araştırma bölümünde](specs/001-foundation.md#araştırma-ve-varsayımlar) kayıtlı. 15 Aralık’ta arm64 Mac’te Rust ve ESP araçları PATH’te bulunamadı. Zsh eksik `~/.cargo/env` uyarısı verdi.
- 15 Aralık’ta `~/Downloads/floor_is_lava-001.1El9Zy/` içine sekiz dosya indirildi. `shasum -a 256 -c SHA256SUMS` sonucu 8/8 başarılı. Rust 1.98.0, espup 0.17.1, Xtensa 1.98.1.0 ve ldproxy 0.3.5 kuruldu.
- [Workspace](../src/README.md) yalnız domain ve firmware üyelerini içeriyor. Mac testi ve ESP-IDF v5.5.5 ile S3 derlemesi iki kez geçti. Cargo.lock özeti değişmedi. Kart programlanmadı, fiziksel test yapılmadı.
- 001 için kart gerekmez. S3 kart sayısı ve revizyonu 002–004 fiziksel testlerinden önce doğrulanacak.
- [Açık kararlar](DECISIONS.md) D07–D09. Fiziksel test bekleyen paketleri ilgili kanıt gelene kadar açık tut.

## Paket günlüğü

| Paket | Aşama | Spec onayı | Plan onayı | Kanıt / engel | Sonraki adım |
|---|---|---|---|---|---|
| 001 | Tamamlandı | 15 Aralık 2026 | 15 Aralık 2026 | [K01–K04 geçti](plans/001-foundation.md), engel yok | 002 spec onaylandı |
| 002 | [Uygulama](plans/002-mesh-feasibility.md) | [15 Aralık 2026](specs/002-mesh-feasibility.md) | 15 Aralık 2026 | Emülasyon kapsamı 15 Aralık’ta onaylandı. [K08 geçti](evidence/002/t03a.md). [K09 desteği belirsiz](evidence/002/t04.md). K01–K07 kart bekliyor | T05 donanım kontrolü |
