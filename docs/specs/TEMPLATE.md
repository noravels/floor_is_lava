# NNN — Paket adı · Spec

Durum: Taslak | Tarih: … | Bağımlılıklar: … | Kullanıcı onayı: Bekleniyor

## Amaç ve kapsam

Hangi kullanıcı davranışı veya teknik belirsizlik ele alınıyor? Başarı nasıl gözlenecek? Kapsam dışındaki işleri ve bağlı karar kimliklerini belirt.

## Araştırma ve varsayımlar

Mevcut kod, resmi kaynak bağlantıları, sürümler, kart ve donanım ihtiyaçları. Ölçülmüş sonuçları varsayımlardan ayır.

## Gereksinimler

| Kimlik | Davranış veya performans hedefi | Koşul ve ölçüm yöntemi |
|---|---|---|
| G01 | … | … |

## Veri ve arayüzler

Tipler, birimler, sınırlar, sahiplik, olaylar, API girdileri, çıktıları ve hata sözleşmesi. Uygulanmayan bölümleri gerekçelendir.

## Durum geçişleri ve hatalar

| Başlangıç | Olay ve koşul | Etki | Son durum | Kurtarma |
|---|---|---|---|---|
| … | … | … | … | … |

Sınır değerlerini, bağlantı kaybını, yeniden başlatmayı ve yinelenen olayları ilgili oldukları ölçüde değerlendir.

## Kabul ve testler

Her yazılım davranışı için önce yazılacak otomatik testi, mevcut davranışta hangi doğrulamanın neden başarısız olacağını (RED) ve beklenen sonucu belirt. Mac, emülatör ve kart kanıtlarını ayır. [TDD kuralları](../../AGENTS.md) tüm paketler için geçerli.

| Kriter | Gereksinim | Ortam | Başlangıç ve eylem | Ölçülebilir beklenen sonuç |
|---|---|---|---|---|
| K01 | G01 | Mac / simülatör / kart | … | … |

## Açık sorular ve onay

Karar sahibi, etkilediği kriter ve önerilen doğrulama. Kullanıcının onayladığı kapsamı ve tarihi kaydet. Onaydan sonra aynı adla plan hazırla.
