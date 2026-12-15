# 002 — Mesh Feasibility · Spec

Durum: Onaylandı | Tarih: 15 Aralık 2026 | Bağımlılık: [001 tamamlandı](../STATUS.md) | Kullanıcı onayı: 15 Aralık 2026

## Amaç ve kapsam

Aynı firmware’i çalıştıran ESP32-S3 modülleri harici router olmadan kendiliğinden tek ağ kurabiliyor mu? Çalışan ağda ilk kök korunurken bir düğümün Wi-Fi üst düğümü (parent) seçilen komşuya taşınabiliyor mu? Hedef erişilemezse önceki bağlantı geri kurulabiliyor mu?

[Kararlar](../DECISIONS.md) D02–D05 ve D07 kapsamında çıktı, her koşul için tekrarlanabilir deney kaydı ve uygulanabilirlik değerlendirmesidir. Olumsuz sonuç da kanıttır. D07’nin sonucu peşinen kabul edilmez. [Mimarideki](../ARCHITECTURE.md) fiziksel komşuluk bu deneyde elle tanımlanır. GPIO keşfi, BFS, değişken modül sayısında ölçek, üretim taşıma protokolü, TSF, lider kaybında seçim, oyun ve BLE kapsam dışıdır. D11 için yalnız ağ bağlantısının toparlanması incelenir. Enerjili konnektör sök-tak testi yapılmaz.

### Kartlar gelmeden emülasyon

002 önce Mac üzerinde tek sanal S3’ün açılışını ve emülatörün çok düğümlü ESP-WIFI-MESH desteğini inceler. Fiziksel deneyler kartlar geldiğinde yapılır. Emülatörde Mesh desteğinin belirsiz kalması kart deneylerini engellemez. Dinamik yerleşimli Rust simülatörü 005–008 kapsamında kalır.

## Araştırma ve varsayımlar

- [001 ortamı](../../src/README.md) Rust Xtensa 1.98.1.0 ve ESP-IDF v5.5.5 (`b774170ff46c393eeb5e495ea37936038d3f4f4f`). [Firmware](../../src/firmware/src/main.rs) yalnız `link_patches()` çağırıyor. [esp-idf-sys 0.38.1](../../src/firmware/Cargo.toml) için yerel S3 bindings çıktısında `esp_mesh_set_self_organized`, `esp_mesh_fix_root`, `esp_mesh_set_parent`, `esp_mesh_send` ve `esp_mesh_recv` bildirimleri var. Kart davranışı ölçülmedi.
- [v5.5.5 API kılavuzu](https://github.com/espressif/esp-idf/blob/v5.5.5/docs/en/api-reference/network/esp-wifi-mesh.rst) otomatik yönetim açıkken uygulamanın Wi-Fi tarama ve bağlantı çağrılarına müdahale etmemesini gerektirir. [Sürümün başlık dosyasına](https://github.com/espressif/esp-idf/blob/v5.5.5/components/esp_wifi/include/esp_mesh.h) göre sabit kök ayarı tüm cihazlarda aynı olmalı ve oylamayı kapatır. Bu ayar tek başına kök atamaz. `esp_mesh_set_self_organized(true, true)` kökün rolünü bırakmasına yol açabilir.
- [Manuel örnek](https://github.com/espressif/esp-idf/blob/v5.5.5/examples/mesh/manual_networking/main/mesh_main.c) başlangıçta otomatik yönetimi kapatıp parent seçiyor. Canlı geçiş ve geri dönüş ayrıca sınanmalı. [Espressif SSS](https://docs.espressif.com/projects/esp-faq/en/latest/application-solution/wifi-mesh-development-framework.html) seçim kullanan örnekte router gerektiğini söylüyor. Routersız örnek [ESP-MDF](https://github.com/espressif/esp-mdf/tree/master/examples/function_demo/mwifi/no_router) kullanıyor. S3 üzerinde doğrudan ESP-IDF ile routersız seçim açık bir hipotez.
- Önerilen düzenek üç ayrı beslemeli [ESP32-S3-DevKitC-1 v1.1](../HARDWARE.md), eşzamanlı üç seri kayıt ve kapatılabilen sabit kanallı 2,4 GHz erişim noktasıdır. Kart sayısı ve revizyonları teyit bekliyor. S2 Mini sonuçları S3 kanıtı sayılmaz.
- [ESP-EMU v1.5.0](https://github.com/espressif/esp-emulator/releases/tag/v1.5.0) için [ağ kılavuzu](https://github.com/espressif/esp-emulator/blob/v1.5.0/docs/guides/NETWORKING.md) yerleşik sanal erişim noktasını açıklıyor. Ayrı emülatör süreçlerinin birbirinin mesh ilanlarını alabileceği henüz doğrulanmadı.
- [15 Aralık ön deneyi](../STATUS.md#kanıt-ve-engeller) sırasında 001 debug imajı (1.097.360 bayt) varsayılan 1 MiB uygulama bölümüne sığmadı. Yalnız emülatör kopyasında 1984 KiB ile `Returned from app_main()` görüldü. 001 uygulaması Mesh başlatmıyor. Fiziksel kart için bölüm seçimi açık.

## Gereksinimler

| Kimlik | Davranış veya performans hedefi | Koşul ve ölçüm yöntemi |
|---|---|---|
| G01 | Deney tekrarlanabilsin | Her koşuda aynı firmware özeti, kart envanteri, yazılım sürümleri, derleme ve çalıştırma komutları, yerleşim, kanal, mesh kimliği, router ve kalıcı ayar durumu kaydedilsin. |
| G02 | Otomatik seçim ile atanmış kökü ayır | A router açık, B aynı yapılandırılmış router kapalı, C router kapalı ve tek kök önceden atanmış. A/B’de otomatik yönetim açık, sabit kök kapalı ve adaylar eşit yetkili. C’de tüm düğümlerde sabit kök açık, rol çalışma zamanı girdisi. Her koşu önceki bağlantı kaydı olmadan soğuk başlar. |
| G03 | Tek kökü ve iç iletişimi doğrula | Üç cihazın kök adresi aynı, yalnız biri kök, diğer ikisi bağlı olmalı. Her ikisinden köke ayrı sıra numaralı istek ve eşleşen yanıt izlenir. İnternet ve IP edinimi ölçüt değildir. |
| G04 | İlk doğrulanmış kökü (R) koruyarak parent değiştir | Başlangıçta X ve P doğrudan R’ye bağlı. Elle verilen komşuluk R–P–X. Yalnız X’in parent’ı R’den P’ye geçer. R, P, X katmanları sırasıyla 1, 2, 3 ve iletişim G03 ile doğrulanır. |
| G05 | Başarısız geçişten ve bağlantı kaybından geri dön | İki ayrı deneyde erişilemeyen hedefi dene ve başarılı geçiş sonrası P’yi kapat. X’in önceki parent R’ye dönüşünü, P tekrar açıldığında katılımını ve müdahale gereksinimini kaydet. |
| G06 | Sonuçları koşullara göre ayır | Açılış, kök sürekliliği, geçiş ve geri dönüş için deneme sayısı, başarı sayısı, süreler, kayıp ve ilk hata ayrı raporlanır. |
| G07 | Tek S3 açılışını tekrarlanabilir kıl | Uygulama boyutunu bölüm kapasitesiyle bayt cinsinden karşılaştır. Taşmayı ve geçerli imajın açılışını ayrı kaydet. |
| G08 | Sanal düğümler arası Mesh desteğini değerlendir | Ortak radyo ortamı, farklı MAC adresleri, parent bağlantısı ve karşılıklı Mesh trafiği için kanıt ara. Sanal erişim noktasından IP almak tek başına yeterli değildir. |

## Veri ve arayüzler

- Her kayıtta ortam `esp-emu` veya `kart` olarak belirtilir. Emülasyonda Mac mimarisi, emülatör ve SDK sürümü, hedef, imaj özeti, bölüm tablosu, paketleme ve başlatma komutları, çıkış nedeni ve süreç başına ham günlük saklanır. Üç kart envanteri yalnız fiziksel koşularda aranır.

- Koşu kaydının sahibi Mac’tir. Ham seri satırlarına ortak monoton alım zamanı (ms) ekler. Her kart koşu ve açılış kimliği, yerel monoton ms, STA MAC ve SoftAP BSSID (6 bayt), olay, rol, kök adresi, parent BSSID, katman, yönetim modu ve hata kodu üretir. Bilinmeyen değer boş kalır. Parolalar kaydedilmez. Farklı cihazların yerel saatleri birbirinden çıkarılmaz.
- `MESH_EVENT_ROOT_ADDRESS`, `PARENT_CONNECTED`, `PARENT_DISCONNECTED`, `LAYER_CHANGE` ve `NO_PARENT_FOUND` (ortak önek `MESH_EVENT_`) ile rol ve bağlantı örnekleri saklanır. `esp_mesh_is_root()`, `esp_mesh_get_parent_bssid()` ve `esp_mesh_get_layer()` ile saniyede bir ve değişimlerde kontrol edilir. Parent, hedefin SoftAP adresiyle eşleştirilir.
- X için eski bağlantı bilgisi korunur. Otomatik yönetim X’te `esp_mesh_set_self_organized(false, false)` ile kapatılınca `esp_mesh_set_parent` girdileri hedef SSID, kanal, eşleşen BSSID, mesh ID, `MESH_NODE` ve hedef katman + 1’dir. Kök üzerinde yeniden parent seçimi tetiklenmez. Her çağrının dönüş kodu ve gerçekleşen bağlantı ayrı kaydedilir.
- Deney mesajı koşu, evre, kaynak, sıra (u32) ve istek/yanıt türü taşır. Saniyede bir istek gönderilir. Aynı evre ve kaynağın aynı sırasına 2 s içinde gelen ilk kök yanıtı geçerlidir. Geç ve yinelenen yanıtlar ayrı sayılır. Kesinti aynı cihazda son geçerli yanıt ile sonraki ilk geçerli yanıt arasındaki süredir. Dönüş yoksa gözlem alt sınırı yazılır.

## Durum geçişleri ve hatalar

| Başlangıç | Olay ve koşul | Etki | Son durum | Kurtarma |
|---|---|---|---|---|
| Soğuk açılış | Son kartın başlangıcından itibaren 120 s içinde G03 | İlk doğrulanmış kökün adresini referans al (R), seçim ayarını değiştirme | Bağlı | Süre dolarsa seçim, bağlantı ve trafik bulgularını ayır |
| Bağlı | X için geçiş komutu | Önceki parent’ı kaydet, yeni hedefi izle | Geçişte | API hatasında hemen, doğrulama 60 s içinde gelmezse süre sonunda geri dön |
| Geçişte | P ve G03 doğrulandı | İlk bağlantı ve doğrulama sürelerini yaz | P üzerinden bağlı | P kaybında X’in R’ye dönüşünü tetikle |
| Geri dönüşte | R’ye yeniden bağlanma | Eski parent ve trafiği doğrula | R üzerinden bağlı | 60 s sonunda başarısızlığı kaydet, elle yeniden başlatmayı ayrı tut |
| Herhangi | R belirlendikten sonra kök değişimi, ikinci kök veya beklenmeyen reset | Süreklilik iddiasını reddet, izi koru | Deneme başarısız | Yeni koşu kimliğiyle tekrar et |
| Herhangi | Tekrar olay veya eksik kayıt | Tekrar süreyi sıfırlamaz, kanıt boşluğu başarı sayılmaz | İzleniyor veya belirsiz | Eksik kaydı yeniden ölç |

## Kabul ve testler

### Emülasyon · Mac üzerinde

| Kriter | Gereksinim | Ortam | Başlangıç ve eylem | Ölçülebilir beklenen sonuç |
|---|---|---|---|---|
| K08 | G07 | Mac + ESP-EMU | 001 referans imajını varsayılan ve genişletilmiş bölümle karşılaştır. 002 deney imajını kendi tablosuyla başlat. | 001 taşma hatası ve başarılı açılışı ayrı kayıtlarda görülür. 002 imajı bölümüne sığar ve 30 s içinde uygulamanın deney başlangıç kaydı görülür. Reset veya zaman aşımında başarısızlık kaydedilir. |
| K09 | G08 | Mac + ESP-EMU | Sürümün ağ seçeneklerini incele. Ortak radyo ortamı kurulabiliyorsa iki sanal S3 ile bağlantıyı dene. | Destek ancak farklı MAC’ler, hedefle eşleşen parent BSSID ve 10 eşleşen Mesh istek/yanıtı iki günlükle doğrulanırsa gösterilmiş sayılır. Aksi halde belgelenmiş kısıt veya ilk başarısız adım ve belirsizlik kaydedilir. |

K09 için gerekçeli bir destek sınırı da araştırma çıktısıdır. Emülasyon sonuçları K01–K07 sayılarına katılmaz ve D07’yi kapatmaz. Kartı programlamadan önce gerçek flash kapasitesi ve seçilen bölüm tablosuyla imaj uyumu ayrıca doğrulanır.

### Fiziksel deneyler ve değerlendirme

Önerilen deney sınırları ürün garantisi oluşturmaz. Her senaryo için üç bağımsız koşu önerilir. K06’da P kapalıyken yalnız X’in yanıtları ve R ile X’in rolleri değerlendirilir. Doğrulama penceresi, ilgili her uçta art arda 10 geçerli yanıt ve aynı süre boyunca tutarlı rol/parent örnekleri gerektirir. Bu pencere süre sınırına dahildir. Süreler Mac’in seri kayıt zamanına göre yaklaşık değerlerdir.

| Kriter | Gereksinim | Ortam | Başlangıç ve eylem | Ölçülebilir beklenen sonuç |
|---|---|---|---|---|
| K01 | G01 | Mac + S3 | Deney kayıtlarını envanterle karşılaştır | Her koşuda üç farklı kart kimliği, aynı firmware özeti, yeniden üretim bilgileri ve üç ham günlük bağlantısı var. |
| K02 | G02, G03 | 3 S3 + router | A soğuk açılışı | 120 s içinde G03 ve R’nin router bağlantısı için sonuç ve süre kaydedildi. |
| K03 | G02, G03 | 3 S3 | B ve C’yi ayrı soğuk başlat | Her birinde 120 s içinde tek kök ve trafik oluşup oluşmadığı kayıtlı. C’de atanan kimlik kontrol edildi. C başarısı B’ye yazılmadı. |
| K04 | G03, G04 | 3 S3 | Çalışan her profilde yıldız bağlantısını doğrula, X’i P’ye taşı | Komuttan itibaren 60 s içinde X’in parent’ı P, katmanlar 1/2/3, G03 ve aynı R ölçüldü veya ilk sapma kaydedildi. |
| K05 | G04, G05 | 3 S3 | Yıldızdan yayında olmayan bir hedef BSSID’ye geçiş iste | Hata veya 60 s zaman aşımı sonrası en geç 60 s içinde R ve G03 kontrol edildi. Eski bağlantı hiç kesilmediyse ayrı sınıflandı. |
| K06 | G03, G05 | 3 S3 | K04 sonrası P’yi kapat, 60 s sonra yeniden aç | Kapatmadan itibaren 60 s içinde X→R ve yanıtlar, P açılışından itibaren 120 s içinde G03 ölçüldü. R ve X yeniden başlatılmadan toparlanma ayrıca işaretlendi. |
| K07 | G06 | Mac | Ham kayıtlarla özet tabloyu karşılaştır | Profil ve senaryo başına tüm denemeler, kesinti, hata, müdahale ve D07 önerisi izlenebilir. 004, 013 ve 016 için kullanılabilen koşullar açık. |

Her koşuda hedef sağlandıysa **başarılı**, gözlenen hata veya süre aşımında **başarısız**, eksik kanıtta **belirsiz** yazılır. Başlangıç topolojisi kurulamadığında bağımlı deney **çalıştırılamadı** olarak gerekçelendirilir. Yalnız 3/3 başarı o koşulda tekrarlanabilirlik iddiasını destekler. Belgelenmiş olumsuz sonuç deney kaydını tamamlayabilir. Eksik kart, eksik günlük veya yapılmamış fiziksel test ilgili kriteri açık bırakır. D07 için alternatif mimari kararı kullanıcıya aittir.

## Açık sorular ve onay

| Karar sahibi | İlgili kriter | Soru ve önerilen doğrulama |
|---|---|---|
| Kullanıcı | K01–K06 | Üç S3’ün model ve revizyonları ile kontrol edilebilir router mevcut mu? Fiziksel testten önce kart etiketlerini ve seri erişimi doğrulayalım. |
| Kullanıcı | K02–K07 | Onaylanan deney sınırları üç tekrar, 120 s açılış, 60 s geçiş/geri dönüş ve 10 yanıtlık gözlem penceresidir. Aşımlar raporlanır. |
| Kullanıcı | K03, K07 | Yalnız atanmış kökle routersız ağ kurulursa bu ürün için kabul edilebilir mi? B ve C verilerini gördükten sonra D07’yi değerlendirelim. |

15 Aralık 2026’da kullanıcı emülasyonun kapsama eklenmesini onayladı. Aynı gün emülasyonu içeren spec’in tamamını onayladı. Fiziksel kriterler açık. [Uygulama planı](../plans/002-mesh-feasibility.md) 15 Aralık 2026’da onaylandı.
