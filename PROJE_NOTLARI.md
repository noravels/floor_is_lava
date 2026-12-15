# Floor is Lava — Proje notları

Son güncelleme: 13 Aralık 2026

## Hedef
- Müşteri için taşınabilir, sökülüp takılabilir interaktif oyun zemini; kullanıcı freelance işi değerlendiriyor.
- Küçük karo: 30 × 30 cm. Büyük modül: 3 × 3 küçük karo, yaklaşık 90 × 90 cm.
- Kullanıcının son düzeltmesi: toplam 135 adet 30 × 30 cm küçük karo, yani 15 adet 3 × 3 büyük modül ve 12,15 m². Küçük karolar 15 × 9 şeklinde dizilirse alan yaklaşık 4,5 × 2,7 m olur; dizilim henüz doğrulanmadı. Önceki 135 büyük modül / 1.215 küçük karo ve 109,35 m² bilgisi geçersizdir.
- Referans oyun deposu: https://github.com/pixel-quest/pixel-games. Depo CC BY-NC-SA 4.0 ve ticari kullanım yasağı belirtiyor; ticari haklar ayrıca netleştirilmeli.

## Eldeki malzemeler ve kaynaklar
- Teslim paketi: /Users/defne/Downloads/IsikliKarolar_Teslim_2026-12-10/IsikliKarolar_Teslim_2026-12-10/ (aynı içeriğin ZIP'i üst klasörde).
- Video: /Users/defne/Downloads/WhatsApp Video 2026-12-13 at 19.06.08.mp4. Videoda tek kutu, LED şeritler, kart ve kırmızı tel görülüyor; telin işlevi ve karta yüklenen yazılım doğrulanmadı.
- Satın alındığı söylenenler: 3 rulo 5 m, 30 LED/m WS2812B 5 V şerit; 1 ESP32-S2 Mini; 1 adet 5 V 10 A güç kaynağı.
- Müşteri prototipin işe yaradığını söylemiş; gerçek donanımdaki yazılımın teslim dosyasındaki kodla ilişkisi ve çalışma koşulları doğrulanmadı.

## Freelancer tesliminin durumu
- 14 Aralık 2026: Müşteri kızılötesi sensörle ilerlenmesini kabul etti. TCRT5000 pleksi ve ayakkabı altında henüz doğrulanmadı; önce numune ve komşu karo testleri gerekli, üretim adedi ve nihai sensör modeli kararlaştırılmış değil.
- Firmware ESP32-S3-DevKitC-1 için, S2 Mini için değil. 3 × 3 prototipte bir S3 ile dokuz kapasitif elektrot ve karo başına LED veri hattı öngörülüyor.
- Sensör planı: her küçük karede yaklaşık 25 × 25 cm bakır bant/alüminyum folyo elektrot; bu ölçü ve şekil nihai değil. Kapasitif yaklaşım ağırlığı ölçmez. Ayakkabı, kapak, LED paraziti ve komşu karolarla güvenilirlik test edilmeli; dolu folyo ışığı engelleyebilir.
- TESLIM.md (10 Aralık 2026) firmware'in karta yüklenmediğini ve donanım testlerinin başlamadığını belirtiyor. Video veya müşteri beyanı daha sonraki/farklı bir prototipi gösterebilir; bunu çalışmıyor diye yorumlama.
- Panelde altı oyun ve dört giriş modu kaynak kodu; Lav Zemin, panel/TV ve tarayıcı simülatörü var. Demo testleri belgelenmiş; fiziksel 135 karede uçtan uca test yok. Varsayılan 16 LED/karo; halka kararı ve 4 × 4 kodu arasında uyumsuzluk var.
- Pakette bilgisayarla USB seri iletişim var; Bluetooth telefon kontrolü doğrulanmadı. Wi-Fi/tablet sonraki aşama olarak anlatılıyor. Fiziksel prototipte ayrı firmware/uygulama olabilir.
- 15 modülün haberleşmesi, adreslenmesi, güç dağıtımı, kalibrasyonu ve fiziksel güvenilirliği tasarım/doğrulama gerektiriyor. Her küçük kare için ayrı ESP gerekli olduğu söylenmemeli; modül başına bir ESP senaryosu 15 ESP demektir, nihai mimari değildir.

## Pixel Quest karşılaştırması
- Kurucunun ilk prototipinde tartı tipi yük sensörleri, her karo için okuma elektroniği, dört karoya bir grup kontrol kartı, CAN bus ve Raspberry Pi kullanılmış: https://habr.com/ru/amp/publications/731704/.
- Sonraki sürümünde bir grup kartı dokuz pikseli kontrol ediyor ve alüminyum konstrüksiyon kullanılıyor: https://habr.com/ru/amp/publications/766054/.
- İlk prototip için yaklaşık 85 karo ve 340 sensör tutucu anlatılmış; bu, karo başına dört sensör noktası düşündürür fakat kesin sensör sayısı, güncel ürünün devresi ve kullanılan işlemci doğrulanmadı. İlk tesisinde mekanik ayak kırılması ve LED titremesi bildirilmiş.

## Maliyetlerin sınırları
- Önceki 2–3,15 milyon TL kapasitif ve 2,6–4,1 milyon TL yük sensörlü tahminleri yanlış olarak 1.215 küçük karo üzerinden hesaplandı; 135 küçük karo için geçerli değildir. Müşteri ChatGPT'nin 25–30 bin TL dediğini iletti; kapsamı ve fiyatın gerçekçiliği henüz doğrulanmadı. Güncel fiyatlarla 135 karo için kapsamı, KDV'yi ve işçiliği belirterek yeni hesap yapılmalı. Pixel Quest karşılaştırmasında sensör sayısı teyitsizdir.
- Üretim mekanik detayları, ortam, ayakkabı politikası ve yük koşulları henüz belirlenmedi. Önce gerçek kapak ve ayakkabılarla tek karo, ardından komşu karolar ve birkaç modül testi yapılması önerildi.
