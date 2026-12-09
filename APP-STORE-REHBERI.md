# Estetik Cerrah Simülatörü · App Store rehberi

Büyük Yemin ve Gece Avcıları ile aynı sistem: iOS yapısı **GitHub Actions**'ta (GitHub'ın Mac sunucusunda) derlenir, doğrudan **TestFlight**'a yüklenir, mağaza sayfası ve gönderim API ile yapılır. Mac gerekmez.

- Paket kimliği (Bundle ID): `com.gulergamestudios.estetikcerrah`
- Sürüm: `1.0.0` · Yalnızca iPhone · Yalnızca dikey
- Reklam, analiz, satın alma, hesap **yok** (ilk sürüm). Premium sonraki güncellemede.

---

## 1. App Store Connect'te uygulamayı oluştur (bir kez)
1. developer.apple.com → Certificates, IDs & Profiles → Identifiers → **+** → App IDs → App → Explicit: `com.gulergamestudios.estetikcerrah`, açıklama: `Estetik Cerrah`. (Atlarsan derleme kendisi oluşturmayı dener.)
2. appstoreconnect.apple.com → Uygulamalar → **+ → Yeni Uygulama**
   - Platform: iOS · Ad: **Estetik Cerrah Simülatörü** · Birincil dil: **Türkçe**
   - Paket kimliği: `com.gulergamestudios.estetikcerrah` · SKU: `estetikcerrah-ios` · Tam erişim

## 2. GitHub gizli değişkenleri (bir kez)
Depo → **Settings → Secrets and variables → Actions → New repository secret**. Büyük Yemin'deki değerlerin aynısı:

| Ad | Değer |
|---|---|
| `APP_STORE_KEY_ID` | API anahtarının Key ID'si |
| `APP_STORE_ISSUER_ID` | Issuer ID |
| `APP_STORE_KEY_P8` | .p8 dosyasının tüm içeriği |
| `APPLE_TEAM_ID` | Team ID |

Bu değerleri sohbete yazma; doğrudan GitHub'a gir.

## 3. Derle → TestFlight
Depo → **Actions → "iOS → TestFlight" → Run workflow**. 15–25 dk sürer. Yapı App Store Connect → TestFlight'ta görünür (işlenmesi 10–30 dk). İstersen telefonuna TestFlight'tan kurup dene.

## 4. Mağaza sayfasını otomatik doldur
**Actions → "App Store (API)" → Run workflow**
- islem: **kurulum** · surum: `1.0.0`
- ad / telefon / eposta: Apple inceleme ekibinin ulaşacağı kişi (sen)

Bu adım şunları yapar: Türkçe + İngilizce ad, alt başlık, açıklama, anahtar kelimeler, tanıtım metni, gizlilik ve destek adresleri, kategori (Oyunlar › Simülasyon), telif satırı, yaş derecelendirmesi, inceleme notu, fiyat (Ücretsiz), tüm ülkelerde satış ve 8 ekran görüntüsü. Bir adım API ile yapılamazsa kayıtta **ELLE YAPILACAK** yazar; onu App Store Connect'ten tamamla.

## 5. Elle yapılacak tek bölüm: Uygulama Gizliliği
App Store Connect → Uygulama → **Uygulama Gizliliği → Başla**
- "Siz veya üçüncü taraf ortaklarınız bu uygulamadan veri topluyor mu?" → **Hayır, bu uygulamadan veri toplamıyoruz** → Yayınla.
- Gizlilik Politikası URL'si: `https://claude.ai/artifact/77waLWQx9ske4yFPcWSATm` (claude.ai'de bu sayfayı **Paylaş → Herkese açık** yap; kapalıysa Apple açamaz ve reddeder).

## 6. İncelemeye gönder
**Actions → "App Store (API)" → Run workflow** · islem: **gonder** · surum: `1.0.0`
Yapı işlenene kadar bekler, sürüme bağlar ve Apple incelemesine gönderir. İnceleme genelde 1–2 gün.
- Durumu görmek: islem **durum**
- Geri çekmek: islem **geri_cek**
- Onaydan sonra yayınlamak (yayın türü "elle" ayarlı): islem **yayinla**

## Yaş derecelendirmesi (kurulumun verdiği cevaplar)
- Tıbbi/tedavi bilgisi: Seyrek/Hafif (kurgusal estetik ameliyatlar)
- Olgun/müstehcen temalar: Seyrek/Hafif (flört, estetik)
- Alkol atfı: Seyrek/Hafif (yemek, yat turu)
- Şiddet, korku, kumar, cinsellik, küfür: Yok · Sohbet, kullanıcı içeriği, web erişimi, reklam: Yok
- Beklenen sonuç: **12+ / 13+**

## Güncelleme (premium vb.)
1. `www/index.html` ve `www/assets` güncellenir.
2. `ios/App/App.xcodeproj/project.pbxproj` içinde `MARKETING_VERSION` artırılır (ör. 1.1.0).
3. TestFlight iş akışı → App Store (API) · gonder · surum: 1.1.0
