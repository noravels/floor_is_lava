# NNN — Paket adı · Uygulama planı

Onaylı spec bağlantısı ve tarihi: … | Plan durumu: Taslak | Kullanıcı onayı: Bekleniyor

## Başlangıç koşulları

Bağımlı paketler, ortam, kartlar, crate seçimleri ve sürüm gerekçeleri. Eksik önkoşulun hangi işi engellediğini yaz.

## Dosya haritası

| Yol | Oluştur / değiştir | Sorumluluk |
|---|---|---|
| … | … | … |

## Sıralı işler

Her bağımsız iş için bölümü çoğalt. Tüm kabul kriterlerini en az bir işe bağla.

### T01 — İş adı

- [ ] Önkoşul ve hedef kabul kriteri (K01)
- [ ] RED — Önce otomatik testi yaz, çalıştır ve beklenen davranış eksikliğini gösteren hatayı kaydet.
- [ ] GREEN — Etkilenen dosyalarda en küçük değişikliği yap, aynı testi çalıştır ve sonucu kaydet.
- [ ] REFACTOR — Gerekirse sadeleştir, testleri yeniden çalıştır.
- [ ] Test adı, komut, RED ve GREEN çıktıları veya kanıt bağlantısı
- [ ] Doğrulama komutu, çalışma dizini ve beklenen sonuç
- [ ] Başarısızlık halinde kurtarma veya geri alma

## Doğrulama kaydı

| Kriter | İş | Ortam ve sürüm | Komut veya deney | Gerçek sonuç ve kanıt |
|---|---|---|---|---|
| K01 | T01 | … | … | Çalıştırılmadı |

## Tamamlanma

- [ ] Plan onayı uygulamadan önce kaydedildi.
- [ ] Her yazılım davranışının TDD kaydı ve tam test çalıştırmasının sonucu eklendi.
- [ ] Kabul sonuçları, sapmalar ve bekleyen fiziksel testler ayrıldı.
- [ ] Değişiklikler gözden geçirildi. İlgili kararlar ve STATUS.md güncellendi.
