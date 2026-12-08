# Amazon MX Tarayıcı

Amazon Meksika'da satılan ürünleri tarar, aynı ürünün Amazon ABD fiyatını bulur, riskli olanları eler,
kârı hesaplar ve en iyi adayları Excel'e yazar. Veriyi Amazon'un resmi satıcı API'sinden (SP-API) alır.

## Ne yapar

1. `config.json` içindeki anahtar kelimelerle Amazon MX kataloğunu arar.
2. Riskli marka, ürün tipi ve kategorileri eler (pilli, kozmetik, takviye, büyük markalar vb.).
3. Yavaş satanları, ağır ürünleri, Amazon'un kendisinin sattıklarını, tek satıcılı ve çok rakipli ürünleri eler.
4. Amazon US alış fiyatını çeker; depo, kargo, kur, vergi ve iade payını düşüp net kârı hesaplar.
5. Kalanlar için Amazon'dan **gerçek komisyonu** ve **o ürünü satma iznin olup olmadığını** sorar.
6. Kâr, satış hızı ve rekabete göre 0–100 puan verip sıralar → `sonuclar/TARIH.xlsx`

Satış hızı için Amazon MX satış sırası (BSR) kullanılır; SP-API aylık satış adedi vermez.

## Kurulum (tek seferlik)

### 1. Amazon'dan anahtarları al

1. Seller Central → **Apps and Services → Develop Apps**.
2. Geliştirici profili oluştur. "Private developer" (kendi işim için) seç.
   Roller: **Product Listing** ve **Pricing**. Onay birkaç gün sürebilir.
3. Onaydan sonra **Add new app client** → API türü: SP API, aynı roller.
4. Uygulamanın yanında **LWA credentials → View**: `Client ID` ve `Client Secret`.
5. Aynı satırda **Authorize app** → çıkan `Refresh Token`'ı kopyala.
6. Seller ID: **Settings → Account Info → Merchant Token**.

Menü adları zamanla değişebilir; Amazon'un güncel rehberi: "SP-API self authorization".

### 2. Anahtarları yerleştir

`.env.ornek` dosyasını `.env` adıyla kopyala, dört değeri doldur. Bu dosya GitHub'a gitmez.
Anahtarları sohbete veya `config.json`'a yazma.

### 3. Çalıştır

```
pip install -r requirements.txt
python tarayici.py kontrol       # giriş ve pazar erişimi testi
python tarayici.py tara --limit 3  # küçük deneme
python tarayici.py tara          # tam tarama
python tarayici.py tara --demo   # anahtarsız, sahte veriyle deneme
```

Tam tarama Amazon'un hız limitleri yüzünden 15–40 dakika sürebilir.

## Mutlaka kendine göre ayarla (`config.json` → `maliyet`)

| Ayar | Anlamı |
|---|---|
| `depo_paket_ucreti_usd`, `kargo_usd_kg` | Deponun paket başı ve kg başı ücreti |
| `gumruk_orani` | Meksika'ya girişte ödediğin vergi oranı (kargoya dahilse 0) |
| `us_satis_vergisi` | Depo eyaletinde ödediğin satış vergisi |
| `isr_stopaj` | RFC'li ~0.01, RFC'siz 0.20 — muhasebecine teyit ettir |
| `iade_kayip_tamponu` | İade/kayıp için ayrılan pay |

Varsayılan değerler tahmindir; kendi rakamlarını girmeden çıkan kâra güvenme.

## Otomatik günlük tarama

Depodaki `.github/workflows/amazon-mx-tarama.yml` her gün taramayı çalıştırıp sonucu `sonuclar/` klasörüne yazar.
Çalışması için GitHub'da **Settings → Secrets and variables → Actions** altına dört anahtarı
(`SPAPI_CLIENT_ID`, `SPAPI_CLIENT_SECRET`, `SPAPI_REFRESH_TOKEN`, `SPAPI_SELLER_ID`) eklemen ve
bu dalın ana dala birleştirilmesi gerekir.

## Hesap sağlığı notu

Araç riskli ürünleri eler ama dropshipping kurallarını senin yerine uygulayamaz: satıcı sen görünmelisin,
müşteriye Amazon US kutusu/faturası gitmemeli, iadeyi sen karşılamalısın.
