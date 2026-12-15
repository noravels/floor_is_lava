# Floor is Lava çalışma kuralları

Türkçe iletişim kur. Her oturumda önce [durumu](docs/STATUS.md) ve [yol haritasındaki](docs/ROADMAP.md) ilgili satırı oku. İstenen paketin bağımlılıklarına ve ilgili doküman bölümlerine geç. Diğer paketleri topluca yükleme. Hindsight yardımcı hafızadır. Güncel kullanıcı talebi ve repodaki onaylı kararlar önceliklidir.

## Bir paket, üç aşama

1. **Spec** — İlgili resmi API ve mevcut kodu araştır. [Spec şablonundan](docs/specs/TEMPLATE.md) `docs/specs/NNN-kisa-ad.md` oluştur. Ölçülebilir kabul kriterleri ve açık soruları yaz. Kullanıcı spec'i onaylayana kadar plan yazma.
2. **Plan** — Onaylı spec ile [plan şablonundan](docs/plans/TEMPLATE.md) aynı dosya adıyla plan hazırla. Her işi kabul kriterine, dosyaya ve teste bağla. Plan onayına kadar uygulamaya geçme.
3. **Uygulama** — Onaylı kapsamı gerçekleştir. Testleri çalıştır, değişiklikleri gözden geçir ve kanıtı kaydet. Fiziksel test bekleyen kabul maddelerini açık bırak. Başarısız bir varsayımı sessizce gereksinime dönüştürme.

Her aşama sonunda STATUS.md içinde paket, aşama, onay, kanıt, engel ve sonraki adımı güncelle. Yeni oturumda kayıtlı onayları tekrar isteme. Kapsam değişirse etkilenen kararı ve spec'i güncelle. Bir paket bittiğinde sonrakinin uygulamasına kendiliğinden geçme.

## Tüm yazılımlarda test güdümlü geliştirme (TDD)

Firmware, sürücüler, simülatör, deneyler, yardımcı betikler ve kontrol uygulamaları dahil her yazılım değişikliğinde TDD uygula. Her yeni davranış ve hata düzeltmesi için plan onayından sonra şu döngüyü ayrı ayrı tamamla.

1. **RED** — Önce tek davranışı sınayan otomatik testi yaz ve çalıştır. Hata düzeltmesinde önce hatayı yeniden üret. Beklenen davranış eksik olduğu için testin başarısız olduğunu görmeden uygulama kodu yazma. Derleme, eksik araç veya bağlantı hatası RED sayılmaz.
2. **GREEN** — Testi geçiren en küçük değişikliği yap. Aynı testi yeniden çalıştır ve geçtiğini doğrula.
3. **REFACTOR** — Testler yeşilken davranışı koruyarak sadeleştir. İlgili testleri tekrar çalıştır. Yalnızca yeniden düzenleme yapacaksan önce mevcut davranışı testlerle güvenceye al.

Her döngünün test adını, komutunu, beklenen ve gözlenen başarısızlığını, geçen sonucu plana kaydet. Paket kapanışında tüm yazılım testlerini çalıştır. Başarısız veya çalıştırılamayan testleri belirt. Kart yoksa karar mantığını Mac'te kontrollü girdilerle sına. Kart gerektiren davranış için hedef testini önce hazırla ve doğrulanamayan işi açık bırak. Derleme ve fiziksel kabul ölçümlerini ayrı raporla.

## Sınırlar

- D14 kapsamında sensöre dokunan her spec, plan ve test hem LDR hem TCRT5000 hem de karma modülleri kapsar. Oyunlar ortak basma/bırakma olaylarını kullanır.

- D13 uyarınca yalnız modül içindeki 3 × 3 karo sabittir. Modül sayısı ve zemin şekli keşiften gelir. Tüm oyunlar etkin karo ve komşuluk verisini kullanır. İlgili TDD senaryolarında farklı sayıları, aynı sayıda farklı şekilleri ve çalışma sırasında genişlemeyi sına.

- Yeni Rust workspace'i `src/` altında kurulacak. Paket 001 öncesinde toolchain kurulumu veya firmware üretimi yok.
- [Mimari](docs/ARCHITECTURE.md), [donanım](docs/HARDWARE.md) ve [karar kaydı](docs/DECISIONS.md) ilgili alanların başvuru kaynaklarıdır.
- `PROJE_NOTLARI.md` tarihsel bağlamdır. `sensor_deneyi/` bağımsız Arduino deneyidir. `pixel-games/` ayrı lisanslı referans depodur. Ticari kullanım yetkisi doğrulanana kadar oradan kod veya varlık aktarma.
- Simülatör sonuçlarını gerçek kart ölçümü olarak raporlama. Sürüm, kart, komut ve test koşullarını kaydet.
