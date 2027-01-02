# Radar bulut tarama motoru · çalışma kılavuzu

Terminal (merkez, yayın hedefi): https://claude.ai/artifact/Q8A2s6Dk83tHhzZEuzgNrM — bu hesapta yazar yetkisi var. Motor dosyaları bu sayfada (Radar Motoru) tutulur.
Motor: terminalin yayınlanmış `motor/radar.py.txt` dosyası (Python 3, yalnızca standart kütüphane). Chrome gerekmez.
Gerekli ağ izinleri (hesap ayarı): scanner.tradingview.com, news-headlines.tradingview.com, query1/query2.finance.yahoo.com, www.kap.org.tr.

Kurallar: Türkçe, duygudan arınmış. Terminalde ULAK ile ilgili hiçbir şey gösterilmez. Kullanıcı, sistem en iyisi olana kadar sormadan deneme izni verdi.
Laboratuvar (kripto, endeks katmanları, sektör rotasyonu) yalnızca öğrenme içindir; işlem adayı üretmez.

## 0. Hazırlık (her çalışmada)
1. `Artifact` read: url (path olmadan) → sonra path ile `veri.json`, `motor/radar.py.txt`, `index.html` oku (dosyalar scratchpad'e kaydedilir).
2. Çalışma klasörü kur: `radar.py.txt` → `radar.py`; `veri.json` kopyala.
3. `ArtifactData` get radar/rules → `rules.json` (data alanını dosyaya yaz); canli/durum'un version'ını not et.
4. Erişim testi: `curl -sS -X POST https://scanner.tradingview.com/turkey/scan -d '{"columns":["name"],"range":[0,1]}'`. 403 ise ağ izni yok: hiçbir şeyi değiştirme, nedenini yaz ve bitir.

## 1. Açık kayıtların kontrolü
> ZORUNLU: kontrol sonrası ve yayından önce §8 (kasa) adımı çalıştırılır.
STOP KURALI (09.11 kullanıcı talimatı): Stop yalnızca 1 saatlik mum stop rakamının ALTINDA KAPANIRSA geçerlidir. Fiyat stopun altına inip saatlik mum stop üzerinde kapanırsa stop sayılmaz (stop_igne alanına not edilir). Henüz kapanmamış mum sayılmaz. BIST saat mumları TradingView ile aynıdır: tam saatte başlar (10:00-11:00 … 17:00-18:10; 15 dk mumlardan oluşturulur). Seçimden önce başlamış mum değerlendirilmez; bu yüzden 10:16 taramasında stop kararı verilmez, ilk karar 11:00'de kapanan 10:00 mumuyla (11:01/11:16 çalışmaları) verilir. Motor bunu kendisi uygular.
`python3 -I radar.py kontrol --veri veri.json` → `cikti/kontrol.json` (değişen kayıtlar). Değişen varsa canli/durum'a (get → if_version ile update) `hedefe_ulasan`, `stop_olan`, `suresi_dolan` listelerini yaz (laboratuvar kayıtları hariç). Terminal sesli uyarı verir.

## 2. BIST tam tarama (canlı akışlı)
1. `python3 -I radar.py bist --rules rules.json --veri veri.json`
2. `python3 -I radar.py paket --girdi cikti/bist.json --n 12 --etiket "GG.AA BIST"` → `cikti/paketler.json`.
3. Her paketi sırayla canli/durum'a `set` et (her pakete `at` = şimdiki UTC ISO zamanı, her `son` öğesine benzersiz `t` alanı ekle; paketler arası ~20 sn). Her pakette ≥4 hisse pk ve tk ile bulunur.
4. Haber/KAP: `python3 -I radar.py haber --piyasa bist KOD1 KOD2 ...` (ilk 20 aday). Her hisse için 30 günlük başlıkları değerlendir: olumlu (+1: zarardan kâra, kâr artışı, sipariş, geri alım, hedef fiyat artışı), olumsuz (-1: zarara geçiş, sert kâr düşüşü >%50, rapor gecikmesi, kayyım, sermaye artırımı/hisse satışı, hedef düşürme), nötr (0). `karar.json` = `[{"kod","haber_puan","haber":"olumlu: ... (GG.AA)"}]`.
5. `python3 -I radar.py adaylar --girdi cikti/bist.json --karar karar.json --veri veri.json --piyasa bist` → 10 aday + izleme.
6. Son paketi `durum:"bitti"` ile, veri.json YAYINLANDIKTAN SONRA gönder (terminal bitti görünce veri.json'u yeniden yükler).

## 3. ABD taraması
Aynı akış: `abd` → `paket` (paketlere "para":"$" eklenir) → `haber --piyasa abd` → `adaylar --piyasa abd`.

## 4. Laboratuvar
- `python3 -I radar.py kripto --veri veri.json` ; `python3 -I radar.py sektor` ; `python3 -I radar.py endeks --veri veri.json`
- `python3 -I radar.py kaydet kripto sektor endeks --veri veri.json` (açık deneyler korunur; endeks yalnızca açık deney yoksa yenilenir; sektör projeksiyonu yalnızca bekleyen yoksa yenilenir).
- BTC tahmini 24 saat sonra, sektör projeksiyonu cuma kapanışında kontrol edilir (kripto.tahminler / sektor_lab.projeksiyon: sonuc "Doğru"/"Yanlış", gerceklesen).

## 5. Öğrenme ve yayın
1. `learning` listesine sıradaki numarayla 1-3 madde (bulgu + değişiklik). Kural ağırlıkları yalnızca veri destekliyorsa ve küçük adımla değişir; radar/rules'a if_version ile yaz. Stop marjı hedefi %1 altı; %3 tavanı veri desteklemeden daraltılmaz.
2. `Artifact` publish: url + file_path = okunan index.html + files {"veri.json": <güncel veri.json>}. Yayındaki sürümün üstüne kur.
3. Merkez aktarım dosyası: `/mnt/user-data/outputs/merkez_aktarim_YYYY-MM-DD_HHMM.json` (ne değişti, adaylar, sonuçlar, öğrenme, kural değişiklikleri) → SendUserFile.
Vade kuralı: bitiş = seçimden sonra 2 tam İŞLEM GÜNÜ (hafta sonu ve resmî tatiller sayılmaz; seçim günü seansın kalanı bonus). Sonuç kontrolü saatlik mumlarla ve yalnız seçim anından sonraki mumlarla yapılır (motor bunu kendisi uygular).
4. Kısa özet. Süresi dolan (hedef de stop da görülmeden vadesi biten, sonuc="Başarısız") kayıtları özette AYRI bir başlıkla, kod · son değişim · en yüksek değişim ile listele; aynı kayıtlar canli/durum suresi_dolan listesine de yazılır (terminal uyarı bandı + sesli uyarı). Hedefe ulaşıp yeniden seçilen hisseler 'trend devam' olarak belirtilir. "Yatırım tavsiyesi değildir."

## 6. Arka plan gözlem arşivi ve öğrenme (16.11 denetiminden sonra OTOMATİK)
Amaç: yalnızca adayları değil TÜM hisseleri izleyip yükselen/düşen hisselerin neden hareket ettiğini öğrenmek. 09.11-16.11 arasında bu adım görev komutlarında "YAPILMAZ" yazdığı için hiç çalışmamıştı; artık `adaylar --piyasa bist` komutu gözlem (`gozlem`) ve öğren (`ogren`) adımlarını kendisi çalıştırır. Yapılacaklar:
1. Hazırlıkta arşivi indir: `Artifact` list scope "files" → `arsiv/gozlem_bist_YYYY-MM-DD.json` dosyalarından bugün ve önceki 4 işlem gününe ait olanları `read` paths ile çalışma klasörüne `arsiv/` altına indir. (Arşiv yoksa komut yenisini oluşturur.)
2. `adaylar` komutunu çalıştır (`--girdi cikti/bist.json`). Çıktıda "GÖZLEM:" ve "ÖĞREN (bist):" satırları görünmelidir; "UYARI" görürsen özette belirt.
3. Yayında bugünkü arşiv dosyasını da gönder: files {"veri.json": ..., "arsiv/gozlem_bist_YYYY-MM-DD.json": ...}. 30 işlem gününden eski arşiv dosyaları `null` ile kaldırılır.
4. Yeni gözlem işlendiyse çıktıdaki "Hareket kodları" için `haber` çalıştır; hareketi açıklayan haber/KAP varsa learning maddesine "neden" olarak yaz.
5. Kural ağırlığına geçiş: bir özellik ancak n ≥ 30, kaldıraç ≥ 1,3 (veya ≤ 0,7) ve en az 3 farklı günde aynı yönde ise küçük adımla (±0,25) ağırlığa yansıtılır.
6. İlk gerçek sonuçlar 18.11 kapanışından sonra oluşur (gözlem + 2 işlem günü). Likidite eşiği (`likidite.min`) ancak o zaman öğrenilir.
7. Kural dosyası: `motor/rules.json` bu artifact'tan indirilir (`rules.json` adıyla çalışma klasörüne konursa `radar.py` otomatik kullanır). ArtifactData `radar/rules` erişimi gerekmez.

## 7. Takip güncellemesi (15 dakikada bir, seans içinde; 09.11 kullanıcı talimatı)
> ZORUNLU: `kontrol` sonrası `python3 -I radar.py kasa --veri veri.json` çalıştır (§8); kasa değeri her 15 dakikada güncellenir.
Saatlik tarama :16'da çalışır; arada :01, :31 ve :46'da yalnızca açık kayıtlar güncellenir. Yeni tarama ve aday seçimi YOK.
1. Hazırlık §0 (rules gerekmez). Saatlik tarama sürüyorsa (canli/durum durum="taraniyor" ve `at` 30 dk içinde) hiçbir şey yapma ve bitir.
2. `python3 -I radar.py kontrol --veri veri.json` → açık BIST/ABD kayıtlarının anlık değişimi, en yüksek/en düşük ve sonuçları (hedef/stop/süre) güncellenir.
3. Değişen kayıt varsa canli/durum'a (get → if_version ile update) hedefe_ulasan / stop_olan / suresi_dolan yaz (sesli uyarı).
4. `Artifact` publish: file_path = okunan index.html, files {"veri.json": ...}; yalnızca veri.json değişir. Çakışma olursa yeniden oku, kontrolü yeni sürüm üzerinde tekrarla ve yayınla.
5. Aktarım dosyası ve uzun özet yok; yalnızca sonuçlanan kayıt varsa 1-2 cümle özet (stop olanlar ve süresi dolanlar ayrı). Yatırım tavsiyesi değildir.

## §8 Kasa (sanal portföy) — HER YAYINDAN ÖNCE ZORUNLU
Bu bölüm tüm görevler için geçerlidir ve görev metnindeki "kasa korunur" ifadesini şöyle yorumlar: kasa dondurulmaz, `kasa` komutuyla güncellenir; diğer anahtarlar (lab_ozellik, dogrulama, lab_bist, sektor_lab, kripto) aynen korunur.
- Sıra: `kontrol` → (tarama görevlerinde `adaylar`) → `python3 -I radar.py kasa --veri veri.json` → yayın.
- Kural: başlangıç 100.000 ₺; yeni seçime alım anındaki GÜNCEL toplam kasa değerinin %10'u (bileşik getiri; kasa büyüdükçe pozisyon da büyür); komisyon binde 1 (alış ve satış); en fazla 10 açık pozisyon; alım yalnızca 10:00–18:00 taramalarında; hedef %5 / stop / süre dolumunda satış; adet = tam sayı.
- Komut çıktısının son satırı "KASA: toplam … · nakit … · N açık" yazar; kasa.ozet.tarih güncel olmalı. Yayından sonra özete toplam değeri ekle.

## §9 Likidite (derinlik) kuralı — 16.11 kullanıcı kararı
Amaç: sığ hissede işlem açılmaz; yüklü (büyük tutarlı) alım-satım yapılabilmeli. Motor bunu kendisi uygular, ayrıca bir adım gerekmez.
- Ciro = kapanış × 30 günlük ortalama hacim (≈ günlük ₺ ciro; yalnız BIST). Derinlik: ≥100 mn ₺ Derin, 20-100 mn Orta, <20 mn Sığ.
- Sığ hisse `uygun` olamaz (aday, izleme "eşik üstü" ve kasa alımı dışı); sebep: "sığ hisse: günlük ort. ciro X mn ₺". Derin hisse +0,5 puan (`likit_100mn`).
- Kapasite: her seçimde `likit_mn`, `kapasite_tl` (= günlük cironun %1'i) ve `derinlik` alanları picks/history/kasa kayıtlarına yazılır. Kasa pozisyonu kapasiteyi aşmaz (`kapasite_siniri`=true), sığ kayıt kasaya alınmaz ("sığ hisse" atlandı). Kasa büyüdükçe işlem tutarı derin hisselere doğal olarak kayar.
- Öğrenme: `gozlem` arşivine `likit_mn` sütunu eklenir (eski arşivler otomatik doldurulur); `ogren --piyasa bist` likidite bantlarını (<5, 5-20, 20-50, 50-100, ≥100 mn) 2 günlük sonuçlarla ölçer. 20-50 ya da 50-100 mn bandı (n ≥ 30) tabandan kötü getiri ve daha çok düşüş gösterirse eşik otomatik yükselir (tavan 100 mn ₺, taban 20 mn ₺); `veri.json` → `likidite.min` (mn ₺) alanına yazılır, `bist` komutu bunu okur. Eşik değişince `learning` listesine madde ekle.
- Elle ayar: `rules.json` içine `"likidite": {"min": 2e7, "iyi": 1e8, "katilim": 0.01}` (₺) yazılırsa üstüne alınır; öğrenilmiş eşik tabanın altına inemez.

## §10 İsabet oranı tanımı — 16.11 kullanıcı kararı
Genel isabet = (hedefe ulaşan "Başarılı" + "Kâr korundu") / sonuçlanan (Başarılı, Kâr korundu, Stop, Başarısız). "Kâr korundu" para kazanılarak kapandığı için başarı sayılır. "Erken kapandı" paya ve paydaya girmez. learning maddeleri, özetler ve aktarım dosyaları isabeti bu tanımla yazar; "Tuttu · +%5" sayacı yalnızca hedefe ulaşanları gösterir (ikisi ayrı raporlanır). Terminal bu tanıma göre güncellendi (16.11: 115 / 225 = %51,1).

## §11 Günlük seyir — 16.11 kullanıcı kararı
`kasa` komutu `kasa.gunluk` listesine her günün son toplam değerini (`{"gun":"13.11","kapanis":103671.99}`) yazar; bugün için kapanış her çalışmada güncellenir. `kasa.ozet` içine `gun_oncesi`, `gun_oncesi_tarih`, `gun_kar_tl`, `gun_yuzde` eklenir (günlük değişim = şimdiki toplam − önceki günün kapanışı). Terminal "Günlük değişim" kartını ve son günlerin şeridini bundan çizer; `gunluk` anahtarı silinmemeli.

## §12 İsabet — erken kapanan (16.11 kullanıcı kararı)
§10 tanımına ek: "Erken kapandı" seçimler artık sonuçlanan sayılır. Kapanış anında kârdaysa (`degisim` > 0) başarı, zarardaysa başarısız (negatif) sayılır; `degisim` boşsa (fiyat alınamadı) hariç tutulur. İsabet = (Başarılı + Kâr korundu + kârla Erken kapandı) / (Başarılı, Kâr korundu, Stop, Başarısız, değişimi olan Erken kapandı).

## §13 Denetim kuralları — 16.11 kullanıcı kararı (en az kayıp, en hızlı ve en çok yükselen)
- Kasa alım filtresi (deneme): ilk kez seçilen (geçmişte hiç seçilmemiş) hisse 10:00-11:59 arasında portföye alınmaz (canlı veri: isabet %40, stop %52, n=52). Tekrar seçilen hisseler aynı taramada önce alınır (12:00-15:59 isabet %76, n=37). Atlanan hisse kasa "son hareketler" listesinde nedeniyle görünür. 30 yeni sonuç birikince yeniden değerlendirilir.
- Gap riski: stop saatlik kapanışta uygulandığı için gerçekleşen stop ortalama -%3,6 (plan -%2,6); 10:00 açılışında tetiklenen stoplar -%4,2. Çıkış kuralı geriye dönük testte neredeyse en iyi çıktı; kayıp azaltma girişten gelir (yukarıdaki filtre, Derin/Orta likidite, tekrar seçim önceliği).
- `adaylar`: karar.json'da KAP/haber kararı olmayan eşik üstü aday artık sessiz atlanmaz; "UYARI" basılır ve veri.json `son_tarama.karar_eksik` alanına yazılır. Önce karar.json tamamlanıp komut yeniden çalıştırılmalıdır.
- `learning[].no` her zaman sayıdır (kasa komutu düzeltir).
- Laboratuvar modeli `ileri_test` oranı stopsuz +%5 değme oranıdır; canlı isabetle aynı ölçü değildir. `kasa` komutu `lab_ozellik.model.canli_kiyas` alanına canlı isabeti yazar; kararlar canlı sonuca göre verilir.
- ABD modülü canlıda zarar ediyor ve fiyatları bayat: yalnızca laboratuvar olarak çalışır, kasaya girmez.

## §14 Vade sonu düzeltmesi — 16.11 denetimi
- BIST vade günü seans kapanışı 18:00'dir; 18:05'ten sonra süre dolmuş sayılır, böylece vade günü 18:16 taraması "Başarısız" (süre doldu) kayıtlarını aynı gün sonuçlandırır. Önceden eşik 19:19 idi ve sonuçlanma ertesi sabahki taramaya kalıyor, çıkış fiyatı ertesi sabahın fiyatı oluyordu.
- Sonuç kararı yalnızca vade gününün 18:00 kapanışına kadar olan mumlarla verilir; ertesi sabahki taramada açılan mumlar hedef/stop kararına katılmaz (ABD kuralı değişmedi).
- Kasa süre dolumunda çıkışı vade günü kapanış fiyatından yazar (`kapanis` = bitiş günü 18:00).
- `adaylar` komutu tarama sonrası başka çalışmada takibe alınmış hisseyi (ACIK0 koruması) tekrar seçmez.

## §15 Özellik laboratuvarı (her grafik taramasından sonra) — 16.11 gecesi
- `python3 -I radar.py ozlab --veri veri.json --girdi cikti/bist.json` BIST evrenindeki hisselerin 2 yıllık günlük grafiğinde 24 özelliği (ADX, Supertrend, tavan, boşluklu açılış, hacim, RSI vb.) ölçer: 2 işlem günü içinde +%5'e ulaşma ve %3 altında kapanma (stop) oranı, tabana (tüm örneklerin +%5 oranı) göre fark. Yaklaşık 100 sn sürer; 12 paralel Yahoo isteği kullanır.
- `adaylar --piyasa bist --girdi ...` komutu gözlem/öğren adımlarından sonra bunu OTOMATİK çalıştırır; ayrıca çalıştırmaya gerek yoktur. Çıktıdaki `ÖZLAB:` satırını özette belirt. Hata verirse `UYARI: özellik laboratuvarı başarısız` yazar, tarama sonucu etkilenmez.
- Sonuç `veri.json → lab_ozellik` içine yazılır: `ozellikler[]` (oran, stop, fark, ornek, durum), `taban`, `ornek`, `tur{tur, zaman, sure_sn, grafik, gun, sayac, bulgular}`. Terminalde "Özellik laboratuvarı" kartları bu alandan okunur; `canli/lab` db belgesi varsa ve daha yeniyse o gösterilir.
- Durum kuralı: `kullaniliyor` yalnızca kural ağırlığında gerçekten kullanılan özelliklerdir; yeni özellik otomatik ağırlık kazanmaz (§5: n ≥ 30, kaldıraç ≥ 1,3 ve 3 farklı günde aynı yön). Fark ≥ +10 puan ve n ≥ 300 olanlar "Ağırlığa aday" olarak bulgulara yazılır. n < 100 "az örnek", fark ≤ -4 puan "elendi".
- 1 saatlik/4 saatlik grafikler bu turda taranmaz (günlük grafik 2 yıl). OBV (1S) ve "yakın destek" özellikleri önceki turdan korunur.
- Yayında `veri.json` mutlaka dahil edilir (zaten her yayında dahil).
- BİRİKİM (16.11 gecesi): `lab_ozellik.birikim` sayaçları (grafik, örnek, özellik, tur; taban: tur 18, 1.869 grafik, 287.785 örnek, 497 özellik) her turda ÜSTÜNE eklenir, sıfırlanmaz. Aynı gün-hisse örneği ikinci kez sayılmaz (özellik başına son işlenen gün tutulur), bu yüzden örnek sayısı yalnızca yeni işlem günü geldikçe artar; grafik sayısı her taramada +tarananHisse artar.
- Her turda havuzdan (`OZ_SIRA`, 32 formasyon: yutan mum, çekiç, 20 gün kırılım, 52H zirve, EMA9/20 kesişim, RSI dönüş, Bollinger, EMA200, MACD, sıkışma, iç mum, RSI/hacim/ATR/ardışık gün varyasyonları) sıradaki 3 yeni formasyon etkinleştirilir ve tüm 2 yıllık geçmişte geriye dönük ölçülür. Havuz bitince yeni formasyon eklemek için `_ek(ad, açıklama, fn)` satırı eklenir. Terminal kartları: Test edilen grafik (toplam, bu tur +N), Örnek (toplam, bu tur +N), Ölçülen özellik (toplam, +3 yeni formasyon).

## §16 Kalite kapısı (öğrenilmiş sıralama modeli) — 17.11 gecesi
- Amaç: takipteki hisse sayısını "her taramada 10" yerine yalnızca gerçekten güçlü adaylarla sınırlamak (0-5 arası). Kullanıcı kuralı: sayı öğrendikçe azalmalı, hata azalmalı.
- `motor/model.json` (~315 KB) çalışma klasörüne `model.json` adıyla indirilir. `adaylar --piyasa bist` komutu eşik üstü havuzdaki her hisse için 2 yıllık günlük grafiği çeker, özellik laboratuvarındaki aynı özellik bayrakları + 9 sayısal özellikten (gün değişimi, göreli hacim, boşluk, gün içi konum, 5/20 günlük getiri, 52H zirveye uzaklık, aralık, ciro, piyasa genişliği) model skoru hesaplar (saf Python değerlendirici `_agac_tahmin`, ek paket gerekmez). Skor = 2 işlem günü için beklenen net puan (+%5 hedef = +5, stop = −3).
- Seçim: §16.1'deki öğrenilmiş kural (evren içi sıralama kademesi + günlük sayı + radar filtreleri). `veri.json → kalite_kapisi` o taramadaki evren sayısı, öğrenilen sınırlar ve en iyi 15 skoru tutar; her pick ve history kaydında `model` alanı vardır (sonradan ölçmek için). `model.json` yoksa eski davranış sürer ve bu durum özette belirtilmelidir.
- Doğrulama (ileri doğru / walk-forward, 2025-12 → 2026-11, tavan dışı ve ciro ≥ 20 mn ₺): günün en iyi 3 skoru için +%5 oranı %52, stop %31 (taban %24 / %29); dört ayrı dönemde de hedef %48-55. Mevcut kural sisteminin gerçekleşen kayıtları: hedef %47, stop %41. Yani kapı hata oranını düşürür ama sıfırlamaz; rakamlar gün kapanış verisiyle ölçülmüştür, saat içi taramada fark olabilir — gerçek sonuçlar `history[].model` ile izlenir.
- Sürekli öğrenme: `python3 -I egit.py radar.py arsiv/gozlem_bist_<tarih>.json model.json` (numpy + scikit-learn gerekir: `pip install numpy scikit-learn --break-system-packages`; ~3-4 dk). Her Cuma 18:16 çalışmasında (ya da haftada bir) yeniden eğitilir ve motor/model.json olarak yayınlanır; eğitim çıktısındaki top-3 hedef/stop oranları `model.json → dogrulama` içinde saklanır ve learning listesine 1 madde yazılır. Yeni formasyonlar (§15 havuzu) etkinleştikçe eğitime kendiliğinden girer (egit.py tüm OZ_SIRA'yı kullanır).
- Eşik ayarı (OTOMATİK, 17.11): `adaylar` her çalışmada `_kk_esik_gozden` ile `history[].model` kayıtlarını gözden geçirir; elle müdahale gerekmez. Koşullar: sonuçlanmış ve model skorlu en az 20 kayıt; son gözden geçirmeden en az 5 yeni sonuç. Aday eşikler skor dağılımının %50 ve %25 kesimidir; bir eşik ancak (a) üstünde en az 15 kayıt kalıyorsa, (b) isabet tüm kayıtlardan en az 5 puan iyiyse, (c) stop oranı daha yüksek değilse, (d) ortalama getiri en az 0,4 puan iyiyse konur (önce yüksek, sonra düşük aday denenir). Kanıt yoksa eşik kaldırılır (None). Eşik varsa model skoru eşiğin altındaki hisse seçilmez ("model eşiği" olarak elenenlere yazılır). Sonuç `veri.json → kalite_kapisi_esik` (esik, n, tum, ustu, dilimler, gerekce, onceki, guncelleme) ve çıktıda "KK EŞİK:" satırı olarak görünür; özete yazılır. Kademe yüzdesi ve günlük sayı (kademe_yuzde, gunluk_n) hâlâ haftalık/saatlik eğitimden gelir.

### §16.1 Laboratuvarın amacı ve sadeleştirme kuralları (17.11)
- AMAÇ: grafiklerin ne zaman ve nasıl yükseldiğini (ve nerede stop olduğunu) öğrenmek; öğrenileni ileri doğru testten geçirmek; yalnızca testi geçen kurallara uyan hisseleri takibe/portföye almak. Hedef: hızlı VE yükseliş ihtimali en yüksek grafikler; çok hisse takip etmek değil, az ve seçilmiş hisse. Kripto ve ABD yalnızca bilgi birikimi (grafik öğrenme) içindir, seçimi doğrudan belirlemez.
- Takip ≠ portföy (17.11 düzeltilmiş kural): takip = alım kararı verilmemiş ama alım için izlenen adaylardır; portföy = sanal olarak alınmış hisselerdir (en fazla 10); iki küme ayrıdır. Seçilen hisse boş portföy yeri ve nakit varsa (seans 10:00-18:00, sığ değil, ilk kez seçilen için 12:00 sonrası) alınır ve portföye geçer; yer yoksa takipte bekler. Her kasa çalışmasında takipteki en iyi aday, portföydeki en düşük model skorlu hisseden en az 0,25 puan iyiyse portföydeki hisse satılır (tür: değiştirildi, çalışma başına en fazla 2) ve aday alınır. Takip sayısına elle üst sınır YOKTUR; sayıyı model belirler: `adaylar` tüm evreni (alınabilir hisseler: günlük ciro ≥ 20 mn ₺, gün değişimi < %9) model skoruna göre sıralar; yalnızca evrenin en iyi %`kademe_yuzde`'sinde olan ve radar filtrelerini (puan eşiği, KAP kararı, derinlik, ilk kez seçilen hisse 10:00-11:59 kuralı) geçen hisseler seçilir; bir günde toplam `gunluk_n` seçimi aşılmaz. Bu iki sayı egit.py'nin ileri doğru testinden gelir (EV'si en iyinin %95'inden düşük olmayan en geniş kademe/sayı), elle verilmez. Tek sabit sınır sanal portföyün üst sınırıdır (PORTFOY_MAX=10, kullanıcı kuralı): portföyde yer yoksa yeni seçim yapılmaz. Eski 38 kayıt vadesi (19.11) dolana kadar sonuçlanır.
- İzleme listesi terminalden ve motordan kaldırıldı (V["izleme"] BIST için boş yazılır); yalnızca kuralları geçen seçimler görünür.
- STOP (17.11): ileri doğru simülasyon (günlük kapanış bazlı, günün en iyi 3 skoru, ~1.100 örnek): sabit stop %1,5 → hedef %48,8 / stop %42,0 / işlem başı ort. +%1,93; %2 → %49,5 / %39,6 / +1,79; %2,5 → %49,7 / %37,2 / +1,63; %3 → %50,8 / %34,4 / +1,55. Dar stop hedef oranını neredeyse hiç düşürmüyor, stop sıklığını artırıyor ama her kayıp küçüldüğü için ortalama getiri artıyor. Kazananların %77'si %3 içinde kalıyor (kantil model stopu %3'e yakın çıktı: kazananlar yeterince derin geri çekiliyor). Karar: STOP_TAVAN %3 → %2,5 (radar.py). Sonraki adım: canlı kayıtlarda (history, model alanlı) 30 kapanmış işlemde stop oranı ve ortalama getiri izlenir; %2,5 ≥ %3 ise %2'ye inilir. Alt sınır %1. Stopa değip toparlanan (stop sonrası hedefe giden) kayıt oranı da izlenir; bu oran > %25 ise daraltma durur. NOT: simülasyon günlük kapanışa dayanır; gerçek kural 1 saatlik kapanıştır, canlı sonuç belirleyicidir.
- 06.12 GÜNCELLEME (aşağıdaki maddenin yerine geçer): `egit.py` yine her taramada aynı komutla çağrılır, ama model GÜNDE BİR KEZ eğitilir (günün ilk taraması, ~2 dk; saatlik mumlar da indirilir). Sonraki taramalarda "MODEL: bugün eğitildi ... yeniden eğitilmedi" satırı NORMALDİR, hata değildir; bu durumda `model_yeni.json` mevcut modelin aynısıdır, `model.json` üzerine kopyalanması zararsızdır. Test kapısı artık ölçü 2 ile çalışır: en iyi 3'ün işlem başına net getirisi ≥ +%0,3 ve tabana göre günlük fark t ≥ 3 (ayrıntı: sondaki "Model ölçü 2" bölümü). "Model skoru ≥ 1,0" diye sabit bir eşik YOKTUR; seçim evren içi kademe (`kademe_yuzde`) ile yapılır.
- Model eğitimi HER TARAMADA yapılır (17.11): sıra `bist` → paket/haber/karar → `python3 -I egit.py radar.py cikti/bist.json model_yeni.json model.json` (~2,5 dk; önce `pip install numpy scikit-learn --break-system-packages`) → yeni model testi geçtiyse (en iyi 3'te hedef ≥ %45, stop ≤ %38, EV ≥ 1,0 ve eski modelin EV'sinin 0,25'ten fazla altında değil) `model_yeni.json` → `model.json` olarak alınır, geçemezse eski model kalır → `adaylar`. Çıktıdaki "MODEL:" satırı özette belirtilir. Günlük grafik önbelleği (gunluk_onbellek.pkl, 45 dk) egit, adaylar ve ÖZLAB arasında paylaşılır; 600 grafik bir kez indirilir. Güncel model.json terminal artifact'ının `motor/model.json` dosyasındadır (görevler oradan indirir ve her yayında güncel halini terminal yayınına ekler); Radar Motoru artifact'ındaki kopya yalnızca ilk tohumdur. Not: günlük mum modeline günde yalnızca bir yeni gün eklenir; saatlik eğitim bu yüzden küçük farklar üretir, asıl katkı test kapısıyla modelin sürekli doğrulanmasıdır.

## 18.11 Yayın sonrası sayfa denetimi ve bölüm yenileme (kullanıcı kararı)
- Her saatlik taramada `adaylar` ve `kasa` sonrası, yayından önce: `python3 -I radar.py kripto --veri veri.json`, `python3 -I radar.py sektor`, `python3 -I radar.py endeks --veri veri.json`, `python3 -I radar.py kaydet kripto sektor endeks --veri veri.json`. Böylece kripto, sektör ve endeks bölümlerinin etiketi bayat kalmaz (açık deney varsa endeks, bekleyen projeksiyon varsa sektör projeksiyonu korunur; bunu komut kendi yapar).
- Yayından (push) 2-3 dk sonra: `cp motor/sayfa_kontrol.py.txt /tmp/sk.py; python3 -I /tmp/sk.py --yerel /tmp/w/veri.json`. Betik GitHub Pages üzerindeki veri.json, index.html ve canli/durum.json'u buluttan okur; "SORUN:" satırı varsa nedenini gider (bayat bölüm etiketi → ilgili komutu çalıştırıp yeniden yayınla; Pages gecikmesi → 3 dk bekleyip bir kez daha dene; eksik anahtar → önceki commit'teki veri.json ile karşılaştır, kayıp anahtarı geri koy), yeniden yayınla ve denetimi tekrarla (en fazla 2 tur). Hâlâ sorun varsa PushNotification ile bildir.

## 18.11 Günlük Hareket Laboratuvarı (sürekli öğrenme, kullanıcı kararı)
- Amaç: lab her gün önceki günün tüm hareketlerini endekse göre ölçer, yükselenlerin ve düşenlerin SABAHKİ özelliklerini karşılaştırır, kanıtı yeterli örüntüleri bonus ya da eleme kuralı ADAYI olarak önerir. Çalışan sistemler (radar puanı, hacim, uygun işareti, onaylı kurallar) her gün aynı yöntemle puanlanır. Öğrenme bitmez.
- Komut (her saatlik taramada `kasa`/bölüm yenilemeden sonra, yayından önce; gece lab görevinde de): `cp $REPO/motor/hareket.py.txt /tmp/w/hareket.py; mkdir -p /tmp/w/lab; cp $REPO/lab/hareket.json /tmp/w/lab/hareket.json (yoksa boş geç); cd /tmp/w; python3 -I hareket.py --motor radar.py --arsiv arsiv --veri veri.json --kayit lab/hareket.json --rules rules.json` → veri.json `hareket_lab` + lab/hareket.json. Yayında lab/hareket.json da depoya kopyalanır. Çıktıdaki "HAREKET:" ve "SİSTEM" satırları özette belirtilir.
- Ölçü: sabah taraması (<= 11:30) fiyatı -> gün sonu taraması (>= 17:45) fiyatı; hisse getirisi eksi BIST 100 getirisi (aynı saat aralığı). Yükselen: endeksten >= +3 puan fazla; düşen: <= -3 puan. Sabah |gün değişimi| >= %9,5 olan hisseler (kilitli) dışlanır. Özellikler radar.py `_ozellikler` ile aynıdır (hacim, puan, gün içi değişim, RSI, zirveye uzaklık, sektör ...). Ham kapanış değişimi değil, sabahtan sonraki kısım ölçülür: 17.11 ilk analizinde sabah öncesi hareket dahildi, bu ölçüde etkiler çok daha küçüktür (dürüst ölçü budur).
- Kanıt kapıları (lab disiplini): asgari 6 tamamlanmış gün; keşif günlerinde tek özellik >= 60, çift >= 40 örnek; oran farkı z >= 3; endekse göre ortalama fark >= 0,6 puan; günlerin >= %70'i aynı yön; ARDINDAN ileri test (son 2 gün ya da %25'i keşifte kullanılmaz, >= 30 örnek, etki keşfin >= %40'ı ve aynı yön). Durumlar: Veri biriktiriliyor, Kanıt yok, İleri test bekliyor, Onay bekliyor, Elendi (ileri test).
- Seçime etki (yalnızca onayla): "Onay bekliyor" örüntüyü kullanıcı onaylarsa rules.json `hareket_kurallari` listesine {id, yon: "bonus"|"eleme", aciklama, ozellik: [özellik etiketleri], agirlik (bonus için, varsayılan 0,05), onay_tarihi, kanit} olarak eklenir. `adaylar` bunları uygular: bonus yalnız SIRALAMAYI etkiler (kapıyı gevşetmez), eleme adayı dışarıda bırakır (kapıyı yalnız sıkılaştırır). Onaysız hiçbir örüntü seçime girmez. Onaylı kuralların başarısı "Çalışan sistemler" tablosunda sürekli ölçülür; ileri test bozulursa kullanıcıya bildirilir.
- Nedenler: gece lab görevi (21:41) dünün en çok yükselen/düşen 10+10 hissesi için `radar.py haber --piyasa bist KOD...` çıktısını okuyup hareket_neden.json {kod: {tarih, neden}} yazar ("olumlu: ...", "olumsuz: ...", "haber yok, spekülatif/teknik"); neden uydurulmaz. hareket.py bunu `dun` tablosuna işler.

## 19.11 Gölge deney (kullanıcı kararı)
`adaylar --piyasa bist` her taramada kalite kapısı modelinin evren içi ilk kademesini (şu an ilk %1) radar puanı ve uygun filtresi OLMADAN `veri.json -> golge.kayitlar` içine sanal kayıt olarak ekler (yasaklı hisse hariç; günde en çok 3 yeni, en çok 6 açık kayıt; stop/hedef/vade gerçek seçimlerle aynı). `kontrol` komutu bu kayıtları da sonuçlandırır. `golge.ozet` gölge ve gerçek (radar filtreli) seçimlerin isabet ve stop oranlarını yan yana verir. Seçime, kasaya ve öğrenme aşaması sayacına GİRMEZ; yalnızca radar filtresinin değer katıp katmadığını ölçer. Karar için en az 30 sonuçlanan gölge kayıt beklenir.

## 19.11 ABD gün sonu taraması (kullanıcı kararı)
ABD seansı İstanbul saatiyle 17:30-00:00 (kış saati). Saatlik görevin 18:16 ABD taraması açılıştan 45 dk sonradır; kapanış hiç ölçülmüyordu. Pazartesi 22:16 görevi yerine Salı-Cumartesi 00:16'da (kapanıştan 16 dk sonra) ABD taraması ve açık kayıt kontrolü çalışır. Motor: ABD için saat 06:00'dan önce çalışan taramada `vade()` bir önceki takvim gününe göre hesaplanır (seçim önceki seansın kapanışına aittir; vade 2 ABD işlem günü). ABD modülü yalnızca laboratuvardır, kasaya girmez.

## Zengin arşiv taraması (19.11)
BIST gözlem arşivine her taramada 24 ek alan yazılır (GZ_EK): açılış, gün içi yüksek/düşük, hacim (lot), açılıştan değişim, boşluk, ATR, ADX, VWAP, SMA20/50/200, günlük oynaklık, 3-6 ay ve YTD getiri, Stoch, CCI, Mom, Bollinger bandı, beta, F/K, TradingView öneri skoru. Yalnızca öğrenme verisidir, seçime etkisi yoktur. Eski arşiv satırları otomatik None ile genişler. Arşiv boyutu yaklaşık 1,8 MB/gün.

## Kontrollü öğrenme v2 (19.11)
ogren komutu her çalışmada arşivden sıfırdan hesaplar (veri.json gozlem_lab.bist.v2): tavana yakın (gün >= %7) ve sığ (<20 mn) hisseler dışarıda, sonuç XU100 farkıyla, kaldıraç gün gün tutarlı mı (tutarli_gun), zengin arşiv alanları dahil. En az 6 gün kanıt kapısı. Yalnızca ölçüm ve öneri; seçime etkisi yok.

## Büyük Yükseliş Laboratuvarı (19.11)
motor/buyuk.py.txt: 10 işlem günü içinde kapanış bazlı +%20 yapan hisselerin NEDEN yükseldiği. Geçmiş: Yahoo 2 yıllık günlük veri, tüm BIST; olay başlangıç günü özellikleri, kaldıraç + z + iki dönem tutarlılığı + yön ayrımı (aynı özellikte -%16 düşüş oranına göre asimetri, salt oynaklık elenir). Canlı: son 10 günde +%20 yapanlar + TradingView haber + güçlü örüntü eşleşen izleme listesi. Çıktı veri.json buyuk_lab, lab/buyuk.json, sayfa bölümü bykSek. Komut (gece lab görevi): cp $REPO/motor/buyuk.py.txt /tmp/w/buyuk.py; mkdir -p /tmp/w/lab; cd /tmp/w; python3 -I buyuk.py --motor radar.py --arsiv arsiv --veri veri.json --kayit lab/buyuk.json; sonra lab/buyuk.json depoya kopyalanır. Yalnızca ölçüm ve öneri; seçime etkisi yok.

Büyük yükseliş laboratuvarına direnç ve korku endeksi özellikleri eklendi (19.11, kullanıcı fikri): 5 ve 10 günlük endeks farkı, düşüş günü direnç sayısı (son 10 gün, endeks <= -%0,7), direnç hacmi, hissenin VIX korelasyonu ve betası (20 gün, Yahoo ^VIX). Ilk bulgu: dirençli hisse +%20 yapmaya daha yatkın değil (x0,71), düşüş kuyruğu da küçük (x0,77): defansif. Zayıf kalıp endeksin gerisinde kalanlar hem +%20 (x1,4-2,4) hem düşüş kuyruğunu artırıyor (toparlanma/oynaklık).

- 20.11 Özellik lab örnek sayısı sabitti (Yahoo 2y kayan pencere: yeni gün +600, en eski gün -600, net +2/gün). Kullanıcı onayıyla günlük geçmiş 5y yapıldı (lab.py GECMIS, LAB_GECMIS ile değişir), tablo float32. Sentetik testte 1100 hisse: 67 sn, 3 GB tepe bellek. Örnek, 5y penceresinde yine kayar ama ~2,5 kat büyük ve farklı piyasa rejimlerini kapsar; veri.json lab_ozellik.tur.pencere. İlk 5y turunda özelliklerin durumu (kullanılıyor/test/elendi) kayabilir, bu beklenen.
- 20.11 ÖZLAB SAYIM HATASI DÜZELTİLDİ (radar.py cmd_ozlab, sayfadaki "Örnek" sayısı bu): eski sayaç tek bir genel son gün (B["son"]) izliyordu; iki hisse bir gün ileride olunca diğer ~600 hissenin yeni günü "eski" sayılıyor, örnek günde yalnızca +2 artıyordu (502.605 -> 502.607 -> 502.609 -> 502.611). Artık her hisse için ayrı son gün tutulur (B["son_hisse"], B["surum"]=2, B["gun"] toplam işlem günü). İlk çalışmada sayaçlar 5 yıllık günlük geçmişle (Yahoo range=5y, ayrı önbellek gunluk5y_onbellek.pkl, ~4-5 dk, yalnızca bir kez) sıfırdan sayılır; sonraki turlar 2y indirir ve yalnızca her hissenin yeni günlerini ekler (hızlı). Grafik sayısı %80'in altında gelirse sıfırlama yapılmaz, eski sonuçlar korunur. Sentetik testte (60 hisse, 2 hisse ileride) beklenen artış tam çıktı (58 + 2x2 = 62). İlk 5y turunda özelliklerin durumu kayabilir, beklenen. Sayfada etiket: "Örnek · birikimli".
- 22.11 OTONOM ONAY (kullanıcı kararı: "çalışma ihtimali kuvvetli her bulguyu sen dene, onayı sen ver ya da verme"): hareket.py `--otonom` (yalnız gece görevi) kapıları geçen örüntüyü kendisi rules.json hareket_kurallari içine yazar (onay: "otonom", agirlik 0,05) ve gerekirse geri alır. Kapılar bilerek sıkı (çok örüntü aynı anda sınanıyor, günler birbirine bağlı): >= 10 gün, n >= 60, z >= 4, tutarlılık >= 0,75, ileri test geçmiş ("Onay bekliyor" durumu) ve 3 ayrı günde art arda aynı durum; aynı anda en çok 2 otonom kural; iç içe örüntü ikinci kez onaylanmaz. Etki sınırlı: bonus yalnız sıralama, eleme yalnız adayı dışarıda bırakır; kalite kapısı eşiği ve öğrenme aşaması (30 sonuç) kuralı DEĞİŞMEZ. Geri alma: onaydan sonraki canlı günlerde (>= 8 gün, n >= 30) kural beklenen yönün tersi performans gösterirse silinir ve yeniden onaylanmaz (oto_yasak). Her karar lab/hareket.json karar_gunlugu ve veri.json hareket_lab.otonom içinde, sayfada Hareket bölümünde görünür. rules.json yalnızca gece görevi tarafından değiştirilir ve push edilir; saatlik tarama yalnızca okur.
- 24.11 HİSSE GRAFİĞİ: sayfada hisse koduna tıklayınca açılan pencerenin üstünde mum grafiği (1 saat, 4 saat, Günlük, Haftalık, Aylık; hacim, EMA20 ve EMA50). TradingView gömme grafiği BIST sembollerini göstermediği için ("Sembol sadece TradingView'de bulunabilir", BIST ve BIST_DLY ikisi de) ve Yahoo tarayıcıdan CORS ile okunamadığı için: motor/grafik.py.txt Yahoo mumlarını (günlük 5 yıl, 1 saatlik 6 ay, 4 saatlik 1S mumlarından türetilir) hisse başına <KOD>.json olarak üretir (623 dosya, ~60 MB, hisse başına ~40 KB gzip) ve ayrı dala (grafik-veri, her seferinde tek commit, --force, tarihçe birikmez) yayınlar; sayfa raw.githubusercontent.com/parcaplusnet-ctrl/bist-terminal/grafik-veri/<KOD>.json adresinden okur (CORS açık). Haftalık ve aylık günlükten türetilir. Son fiyat TradingView tarayıcısından canlı yamanır. Çizim lib/lightweight-charts.standalone.production.js (v4.2.3, Apache 2.0, lib/lightweight-charts.LICENSE). Yenileme: "Grafik verisi yenileme" zamanlanmış görevi (hafta içi 11:36, 14:36, 18:36).

## Gölge kasa ve piyasa rejimi (24.11)
- `motor/rejim.py.txt` mevcut kasaya dokunmadan yalnızca ölçer; çıktı `rejim.json` (depo kökü), sayfadaki "Gölge kasa" bölümü okur.
- Rejim etiketi: düşüş = endeks <= -%0,5 ya da yükselen hisse oranı < %35 (en çok %60); yükseliş = endeks >= +%0,5 ya da oran > %65 (en az %40); kalan günler yatay.
- Rastgele seçim tabanı: 5 yıllık günlük mumlarda likit (ciro >= 20 mn) her hisse kapanıştan alınsa 2 işlem günü, +%5 hedef, -%3 stop, komisyon dahil (aynı gün ikisi de görünürse stop). Sistem seçimleri bununla kıyaslanır.
- Filtresiz gölge kasa: kasa başlangıcından sonraki tüm radar seçimleri kasa kurallarıyla (%10 pay, en fazla 10) gün düzeyinde yeniden oynatılır; kalite kapısı ve seans saati yok.
- Çalıştırma: `python3 -I rejim.py --lab lab.py --veri veri.json --cikti rejim.json` (~35 sn). Gece görevi (hafta içi 21:41) özellik laboratuvarından sonra çalıştırıp rejim.json'u yayınlar.

## Sektör rotasyonu v2 - yumuşatılmış hesap ve v1 ile canlı karşılaştırma (25.11)
Kullanıcı kararı: sektör rotasyonu anlık veri yerine ağırlıklı ve hafızalı hesaplansın; "belirli bir zaman sonra iyi olan kalsın, diğeri kaldırılsın".
- motor/sektor2.py.txt (yalnızca BIST, 5 yıllık günlük mumlar, ~20 sn): hisse tavanı %25 (10 hisseden azda yarı eşit ağırlık), göreli güç = oran değişiminin 21 günlük değeri 5 gün ortalaması, ivme = 5 günlük değişim, net akış ve para kayması 5 günlük, skor ağırlıkları net akış 1, ivme 0,5, göreli güç 0,5, para kayması 0,25, uyum 0,25, kadran iki ardışık çalışmada onaylanır, kuyruk = son 5 haftanın noktaları.
- Çıktı sektor2.json (repo kökü; sayfa okur; gece görevi STEP 4E yeniler). Kendi önceki durumunu (kadran adayı, canlı haftalar, karar) dosyadan okuyup taşır.
- Geçmiş sınama (aynı günlük veriyle v1 benzeri ve v2, son 104 ve 26 hafta, sonraki haftanın göreli getirisiyle Spearman) her çalışmada yenilenir. İlk sonuç (25.11): iki sürüm de ayırt edici değil (v1 +0,01, v2 +0,04; t 0,36 ve 1,82); en iyi tek parça göreli güç (+0,08). Uyarı: sınama bugünkü sektör üyeliği ve piyasa değeriyle kurulur.
- Canlı karşılaştırma: her cuma gecesi iki sürümün skoru (v1 canlı radar anlık görüntüsü, v2 hesap) sektor2.json haftalar içine kaydedilir; sonraki cuma aynı ölçüyle (kendi günlük sektör serisi, tavanlı ağırlık) sonuçlanır. İlk kayıt 27.11 gecesi; 4 hafta 25.12 gecesi dolar.
- Karar (otomatik, betik içinde, bir kez verilir): ortalama sıra korelasyonu farkı >= 0,05 ise yüksek olan; değilse ilk 3 + son 3 isabeti (fark >= 2 puan); o da eşitse v1 kalır. Kaybeden sürüm sayfadan kalkar: v1 kazanırsa sayfa v2 göstermez ve gece görevi v2 adımını atlar; v2 kazanırsa BIST haritası ve tablosu v2 ile çizilir, cumartesi projeksiyonları sektor2.json projeksiyon listesinden üretilir. ABD sektörleri her durumda v1.

## Model skoru arşive ve canlı doğrulama (25.11, sistem denetimi)
Bulgu: kalite modelinin skoru yalnızca seçilen 1-2 hisse için kaydediliyordu; modelin canlı doğruluğu günde 1-2 örnekle ölçülüyordu (öğrenme aşaması 30 sonuç bekler, 2/30).
- radar.py: gözlem arşivine yeni sütun "ms" (kalite modeli skoru, puanlanan her hisse için; model yoksa boş). Eski arşiv satırları boş doldurulur.
- motor/model_canli.py.txt (gece görevi STEP 4F): her günün SON model skorlu taraması, sonraki 2 işlem günü +%5 hedef / -%3 stop (aynı gün ikisi de görünürse stop, komisyon dahil) ile sınanır. Çıktı model_canli.json: skor dilimlerine (en iyi 1, 3, 5, 10, alt yarı, tümü) göre hedef/stop/getiri, günlük sıra korelasyonu, rejim bazında en iyi 3 eksi tümü. Sayfada laboratuvar "Model canlı sınama" sekmesi.
- Bu ölçüm kural eşiklerine, kalite kapısına ve öğrenme aşaması sayacına dokunmaz; yalnızca kanıt toplar. İlk sonuç 25.11 skorları için 27.11 gecesi gelir.


## Model ölçü 2: eğitim etiketi canlı kuralla eşitlendi (06.12, sistem denetimi)

**Bulunan hata.** Kalite modelinin eğitim etiketi canlı kuralla aynı değildi. Etiket: gün içi en yüksek +%5'e değdiyse hedef (önce bakılır), GÜNLÜK KAPANIŞ -%3 altındaysa stop. Canlı kural: kapanmış 1 saatlik mum stopun (%2,5) altında kapanırsa stop, saatlik en yüksek +%5 ise hedef, 2 işlem günü. Model bu yüzden oynak hisseleri seçmeyi öğrendi. Kendi ölçüsünde en iyi 3 "hedef %50, stop %34" görünürken, aynı seçimler canlı kuralla (Yahoo saatlik mumlar, 222 ileri test günü) hedef %41, stop %50, işlem başına ortalama -%0,18 verdi (taban -%0,37; fark anlamsız). Canlı sınama da aynı şeyi gösterdi: 6 günde en iyi 3 işlem başına -%1,79, tüm puanlananlar -%0,39, günlük sıra korelasyonu -0,11.

**Düzeltme (motor/egit.py.txt).** Her örnek için sonraki 2 işlem gününün saatlik mumlarıyla canlı kuralın kendisi oynatılır (giriş gün kapanışı, saatlik kapanış stopu %2,5, +%5 hedef, yoksa 2. gün kapanışı, komisyon gidiş-dönüş %0,2). Hedef değişken: bu net getirinin, o günün tüm hisselerinin ortalamasından arındırılmış hali. 2 günde %30'dan büyük fark bölünme/bedelsiz artığı sayılır ve atılır. Saatlik veri yaklaşık son 370 işlem gününü kapsar (≈190 bin örnek). `_oz_vektor`'a 14 sayısal özellik eklendi (r1g, r2, r3, r10, r60, atrp, e20, e50, rsi, vtr, hh20, ll20, govde, ustfit).

**İleri doğru test (06.12, 222 gün, alınabilir evren).** En iyi 1: hedef %52,3 stop %30,2 net +%1,45 · en iyi 3: %46,2 / %31,1 / +%1,11 (taban -%0,37, günlük fark t 10,0) · en iyi 5: +%0,65 · en iyi 10: +%0,43. Dönemler (en iyi 3): Oca-Mar +1,68, Nis-Haz +1,07, Haz-Eyl +1,76, Eyl-Ara -0,05 (taban -1,14). Son dönem mutlak olarak sıfıra yakın: düşen piyasada model kaybı azaltıyor ama kazandırmıyor. Bunlar geçmiş veride ileri testtir; canlı sonuç model_canli ile ölçülür.

**Öğrenilen sınırlar.** `gunluk_n` ve `kademe_yuzde` artık "net getirisi pozitif ve en iyinin en az yarısı olan en geniş dilim" (günlük sayı en çok 5) kuralıyla seçilir. Eski "%95" kuralı en gürültülü tek hisselik dilimi seçiyordu. 06.12 sonucu: günde en fazla 3 seçim, evrenin en iyi %2'si.

**Test kapısı.** Yeni model, en iyi 3'ün net getirisi ≥ +%0,3 ve fark t ≥ 3 ise ve aynı ölçüyle eğitilmiş önceki modelin 0,35 puandan fazla altında değilse kabul edilir. model.json: `olcu: 2`, `etiket`, `dogrulama.top/kademe/dönemler/taban_ev`.

**Canlı sınama (motor/model_canli.py.txt).** Artık günlük "en düşük -%3" yerine saatlik mumlarla canlı kuralı kullanır; arşivdeki `ms_olcu` (tarama düzeyinde) hangi modelin puanladığını söyler; eski ve yeni modelin günleri ayrı raporlanır (`gruplar.eski`, `gruplar.yeni`; üst düzey `bantlar` güncel modelindir). Yeni modelin ilk sonucu 09.12 gecesi beklenir.

**Ayrı tutulan kayıtlar.** history kayıtlarına `model_olcu`, gölge kayıtlarına `model_olcu` yazılır; gölge özeti yalnızca güncel modelin kayıtlarını sayar (`ozet.eski_model` ayrı). Öğrenme aşaması sayacı (kullanıcı kuralı) DEĞİŞTİRİLMEDİ: eski modelle sonuçlanan 3 kayıt sayaçta durur.

**Dokunulmayanlar.** Kalite kapısı eşiği (`kalite_kapisi_esik`), öğrenme aşaması kuralı, yasaklı liste, stop ve hedef kuralları aynıdır. Not: özellik laboratuvarı (lab.py) ve rejim tabanı günlük mumla "gün içi en düşük -%3 = stop" ölçüsünü kullanır (kötümser, canlı kuraldan farklı); yalnızca ölçümdür, sıralamaya etkisi küçüktür (lab ağırlığı 0,05).

**Deneyde görülen, uygulanmayan.** Aynı modelle hedef +%8 yapılırsa en iyi 3 işlem başına yaklaşık +%0,9 (hedef +%5 ile +%0,7; aynı deney koşulu). Hedef kuralı kullanıcı kuralıdır, değiştirilmedi.


## Seçim modu: model (07.12, sistem kararı; kullanıcı kararları Claude'a devretti)

Kullanıcı 06.12: "Bana öneri sunma, en iyi şekilde çalışmasını, öğrenmesini tasarla; yükselecek hisseleri bulması için gerekli kararları sen ver ve güncelle."

**Bulgular (06.12 analizi).**
- 30.11'den beri hiç seçim yok. Neden: seçim = radar puanı ≥ 7 havuzu ∩ model ilk %2. İki farklı sinyalin kesişimi neredeyse her gün boş.
- Gözlem arşivi (13 gün, ciro ≥ 20 mn ₺, sonraki 2 günün göreli getirisi, günlük sıra korelasyonu): radar puanı -0,03 (etkisiz; puan 5-7 grubu -0,8 puan); göreli hacim -0,11 (t -3,9), momentum -0,12, stokastik -0,10, CCI -0,10, 4S RSI -0,08 (ters: kısa vadeli sıçrama geri veriliyor); 3 ay +0,12, 6 ay +0,13 (orta vadeli güç sürüyor); likidite +0,05. Kısa dönem, tek rejim; ama gölge deney ve eski modelin canlı sonucu da aynı yönde.
- Özellik laboratuvarı "+%5'e değdi mi" sayar (stop ve komisyon yok): oynak hisseyi ödüllendirir (tavan, RSI 75, hacim patlaması "ağırlığa aday"). Tarihsel %62 isabet, canlı %48 isabet ve %46 stop.
- lab/puan.json boş (hisse yok): laboratuvar bonusu fiilen sıfırdı.

**Kararlar (rules.json → secim, ogrenme_asamasi).**
1. Seçimi yalnızca model yapar (`secim.mod = "model"`): aday = model skoruna göre evrenin ilk %kademe hissesi (kademe ve günlük sayı egit.py'nin öğrendiği değerler; günlük en çok `secim.gunluk_max` = 3). Radar puanı kapı değildir, bilgi olarak kalır.
2. Güvenlik filtreleri aynen: yasaklı liste, olumsuz KAP/haber (haber_puan < 0 elenir), sığ hisse (derinlik kuralı §9), tavana yakın/kilitli ve ciro < 20 mn ₺ (model puanlamaz), açık takipteki hisse, otomatik model eşiği (kalite_kapisi_esik).
3. Laboratuvar, hareket ve sektör katkıları seçime girmez (lab_agirlik 0, sektor_agirlik 0, model modunda hareket kuralları uygulanmaz). Laboratuvarlar araştırma olarak sürer; kanıtlanan bulgu modele özellik olarak girer (egit.py ileri testi ve kabul kapısıyla).
4. Gölge deney kapandı (model modunda gerçek seçimle aynı); eski kayıtlar korunur.
5. Öğrenme aşaması ölçüsü net getiri oldu: sızıntısız modelin (model_olcu ≥ 3, rules ogrenme_asamasi.model_olcu) son 60 sonuçlanmış seçiminde n ≥ 30, komisyon sonrası ortalama net getiri > %0 ve stop ≤ %50 ise "öneri açık"; koşul bozulursa kendiliğinden öğrenmeye döner. Eski modellerin kayıtları sayılmaz.
6. Akış: `egit.py` → `modeladay --girdi cikti/bist.json --veri veri.json` (MODEL ADAYLARI satırı) → bu kodlar için `haber --piyasa bist` ve karar.json → `adaylar`. Seçim saatinde KAP/haber kararı eksik model adayı varsa adaylar "KARAR GEREKLİ: ..." yazar ve veri.json'u DEĞİŞTİRMEDEN çıkar; kararı ekleyip yeniden çalıştır. Seçim saati dışındaki taramalarda 0 yeni seçim normaldir (piyasa riski sinyali değildir); model listesi veri.json → model_listesi'ne bilgi olarak yazılır.
7. Stop model kuralıyla aynı: model modunda seçilen hissenin stopu sabit %2,5 (saatlik kapanış), hedef +%5. Radarın hisseye özel daha dar stopu modelin eğitildiği kuralla uyumsuzdu.

## 07.12 Sızıntı düzeltmesi: model ölçü 3 (giriş resmi kapanış)

**Bulunan hata.** egit.py (ölçü 2) girişi o günün SON SAATLİK MUMUNUN kapanışı sayıyordu, özellikler ise resmi gün kapanışını (kapanış seansı dahil) kullanıyordu. Model "kapanış seansında yükselen" hisseleri seçip bu farkı kazanç sayıyordu; canlıda bu fiyattan alım mümkün değildir.
- Aynı model, aynı 222 ileri test günü: canlı etiketle en iyi 3 net +%0,95 (t 4,9) · giriş resmi kapanış olunca +%0,02 (t 0,5).
- Kaynak: sızıntı deneyi (07.12, 542 hisse, 371 gün saatlik veri). 17:00 girişini tam gün özellikleriyle ölçmek de aynı sızıntıyı büyütür (+%2,2 görünür): kullanılmaz.

**Düzeltme.** Etiket girişi = resmi gün kapanışı (günlük mum). model.json `olcu: 3`. Kabul kapısı modelin AYIRT ETME gücünü ister: en iyi 3 tabandan en az +0,2 puan iyi ve günlük fark t ≥ 2; aynı ölçüyle eğitilmiş önceki modelin 0,35 puandan fazla altında değil. Kâr şartı canlıda aranır (öğrenme aşaması: net getiri > 0). `gunluk_n` ve `kademe_yuzde` tabana göre farka göre seçilir.

**Sızıntısız ilk sonuç (06.12 akşamı eğitim, sürüm 2026-12-06).** En iyi 3: hedef %32, stop %35, net +%0,28 (taban -%0,32, fark t 4,4). Dönemler (en iyi 3 / taban): Oca-Nis +0,93/-0,08 · Nis-Haz +0,71/+0,15 · Haz-Eyl +0,64/-0,27 · Eyl-Ara -1,12/-1,05 (son 3 ayda ayırt etme yok, düşen piyasa). Öğrenilen: günde en çok 5 (rules secim.gunluk_max ile 3), evrenin en iyi %3'ü.

**Çıkış kuralı kararı (07.12).** Sızıntısız kıyas (her kural için ayrı eğitilmiş model, 222 gün): 2g s2,5 h5 +0,06 · 2g s4 h8 +0,18 · 2g s5 h10 +0,24 · 3g s4 h8 +0,41 · 5g s5 h10 +0,08 · 5g s7 hedefsiz +0,44 · 10g s7 h15 +1,00 (son 60 gün -3,5). Hiçbirinin mutlak getirisi anlamlı değil (t ≤ 2); kısa vadeli kurallar arasında fark gürültü düzeyinde. KARAR: canlı kural (2 gün, %2,5 saatlik kapanış stopu, +%5) değişmez. egit.py her eğitimde aynı model sıralamasıyla 4 kuralı kıyaslar (model.json → dogrulama.cikis). Değişiklik kuralı: bir kural canlı kuralı arka arkaya 10 eğitimde en iyi 3 net getiride en az +0,3 puan geçerse ve kendi `ev_t` değeri ≥ 2 ise, sistem denetiminde o kurala geçilir (stop, hedef, vade; radar.py, egit.py, model_canli.py birlikte).

**Kasıtlı olarak değiştirilmeyenler.** Yasaklı liste, derinlik kuralı, vade ve hedef kuralları, kasa kuralları, veri koruma kuralları, laboratuvarların çalışması (yalnızca seçime etkileri kapatıldı).

**Bilinen sınırlar ve sıradaki ölçümler.** (1) Model, canlıda 17:16 taramasında günün o ana kadarki mumuyla puanlar; eğitim tam gün mumuyla yapılır (sızıntısız deneyde 17:30 girişi en iyi 3 -0,07, tam gün kapanışı +0,02: fark küçük). (2) Uzun vadeli getiri özellikleri (r120, r250) deneyde küçük bir iyileşme gösterdi (sızıntılı ölçüyle); sızıntısız ölçüyle sınanmadan eklenmez. (3) Düşen piyasada model kaybı tabandan farklı değil: piyasa filtresi (ör. XU100 düşüş rejiminde seçim yapmama) ayrıca ölçülecek.

**Kullanıcı kararı (07.12, sonradan): seçim her taramada.** "Alımları günde bir kere yapmayalım, her taramada şartları sağlayanlara göre alıma müsaade etsin." rules.json secim.saat = 10-17: seans içindeki her taramada (10:16-17:16) model listesindeki ve tüm filtreleri geçen hisseler seçilir; günlük üst sınır (gunluk_max 3), açık takipteki hissenin tekrar seçilmemesi ve diğer filtreler aynen geçerlidir. 18:16 taraması seans kapandıktan sonra çalışır, seçim yapmaz. Bilinen sınır: model tam gün mumuyla eğitildi; sabah taramalarında günün mumu kısadır (17:30 kısmi gün sınaması küçük fark gösterdi, sabah saatleri ayrıca sınanmadı). Canlı sınama ve 21.12 denetimi seçim saatine göre sonuçları ayrı raporlar.

**Kullanıcı kararı (07.12): günlük üst sınır 5.** rules.json secim.gunluk_max = 5; günlük seçim sayısını yalnızca bu değer sınırlar (modelin öğrendiği gunluk_n bilgi olarak kalır). Kademe (evrenin ilk %kademe hissesi), takipte en fazla 10 açık kayıt ve portföy üst sınırı 10 aynen geçerlidir.

## 08.12 Öğrenme denetimi: saatlik anlık görüntü deneyi, nötr hacim, ilk 3 sıra

Kullanıcı isteği (07.12 akşam): "Sistemi baştan sona analiz et. En iyi şekilde öğrenmeye odaklan. İki iş gününde %5 kâr getirecek hisseleri bulacaksın."

**Bulgu 1 (kusur): eğitim ile canlı arasında hacim farkı.** Model gün sonu verisiyle (tam gün hacmi) eğitiliyor, seçim ise 07.12'den beri seans içindeki her taramada yapılıyor. Canlıda Yahoo günlük mumu yarımdır: göreli hacim, hacim bayrakları ve sığlık süzgeci (bugünkü ciro >= 20 mn TL) saate göre kayar. 07.12'de model listesi öğlen küçük hisselerden, 16:16'dan sonra neredeyse tamamen büyük hisselerden oluştu.

**Deney (scratch, 542 hisse, 369 gün, 1,6 milyon satır):** her hisse-gün için 8 gün içi an (10:30 ... 17:30) ve kapanış anı. Kısmi günlük mum o ana kadarki fiyatlardan kurulur, bugünün hacmi nötr (20 günlük ortalama) sayılır, giriş o anın fiyatıdır; kalan saatlik mumlar ve sonraki 2 işlem günü canlı kuralla oynatılır (saatlik kapanış stopu %2,5, +%5 hedef, komisyon %0,2). 4 katlı ileri test, 213 test günü, 1688 tarama. İşlem başına net getiri (taban = o anda alınabilir tüm hisseler, -%0,47):

| Model | ilk 1 | ilk 3 | ilk 5 | hedef / stop (ilk 3) | fark t | son 60 gün (ilk 3) |
|---|---|---|---|---|---|---|
| Kapanışta eğitilen, nötr hacim (seçilen) | | +0,28 | | %34 / %38 | 3,1 | -0,73 |
| Anlık görüntülerle eğitilen | +0,70 | +0,31 | +0,15 | %36 / %38 | 4,8 | -0,92 |
| Sınıflandırıcı: "+%5 hedefe ulaşır mı" | +0,37 | +0,08 | | %47 / %49 | 2,7 | -1,06 |
| Mutlak getiri + piyasa özellikleri | | +0,11 | | %26 / %34 | 3,4 | -1,22 |
| Anlık model + rejim süzgeci (mutlak tahmin > 0) | | +0,31 | | %36 / %38 | 2,6 | -0,72 |

**Okuma:**
1. Nötr hacim kayıp getirmiyor: kapanış anında gerçek hacimli model +0,38, nötr hacimli +0,30 (fark gürültü içinde); gün içinde nötr hacimli model her saatte tabanın 0,6-0,9 puan üstünde. Bu yüzden hacim nötrlenir (eğitim = canlı).
2. Doğrudan "+%5'e ulaşır mı" hedefi daha çok hedef buluyor (%47) ama aynı ölçüde daha çok stop getiriyor (%49); net getiri düşük. Model oynak hisseyi seçmeyi öğreniyor. Hedef değişken net getiri olarak kalır.
3. Sıra önemli: 1. sıra +%0,70 (mutlak getirinin t değeri 2,3: bu ölçümdeki tek anlamlı mutlak sonuç), ilk 3 +%0,31, ilk 5 +%0,15. 4. sıradan sonrası komisyonu karşılamıyor.
4. Öğrenilmiş rejim süzgeci işe yaramadı (aynı getiri, daha az işlem).
5. Hiçbir yöntem son 60 günde artıda değil (taban da derin ekside). Model "diğerlerinden iyi olanı" buluyor; piyasa düşerken bu, mutlak kâr anlamına gelmiyor. Öğrenme aşaması kuralı (net > 0 olmadan öneri yok) bu yüzden değişmez.

**Kararlar (kullanıcı kararları Claude'a devretmişti):**
- `radar.py _oz_notr`: bugünün hacmi 20 günlük ortalama sayılır; `lt` 20 günlük ortalama ciro; yeni özellik `rvd` (dünkü göreli hacim). `egit.py` bu fonksiyonla eğitir ve model.json'a `"hacim_notr": true` yazar; `_kalite_kapisi` bu bayrağı görünce canlıda aynı fonksiyonu kullanır. Etiket değişmedi (ölçü 3).
- `rules.json secim.sira_max = 3`: aday yalnızca model sıralamasının ilk 3 hissesi. Üst sıralar filtreye (haber, açık takip, yasak) takılırsa alt sıralarla doldurulmaz; 0 seçim normaldir. Günlük üst sınır 5 (kullanıcı kararı) aynen kalır.
- Anlık görüntülerle eğitim canlıya alınmadı: getirisi kapanış modeliyle aynı (+0,31 / +0,28), eğitim süresi 9 kat. 21.12 denetiminde canlı sonuçlarla yeniden bakılır.
- Sınıflandırıcı hedef, mutlak getiri modeli ve rejim süzgeci reddedildi (yukarıdaki tablo).

### 08.12 (akşam) İki günlük sonuç denetimi: iki süreç kusuru düzeltildi

Kullanıcı sorusu: "öğrenmede hatalar var, iki gündür zarar ediyor sistem?" Ölçüm: kasa 07.12 -%0,31, 08.12 -%0,62 (iki günde yaklaşık -%0,9); BIST 100 aynı iki günde yaklaşık -%2,5. Ölçü 3 modelin 10 seçiminden 3'ü sonuçlandı (1 hedef, 2 stop), 7'si açık. İki gün ve 3 sonuç, modelin iyi ya da kötü olduğunu göstermez; ileri testte de düşen piyasada modelin seçimleri ekside kalıyordu (son 60 gün). Model ya da etiket hatası bulunmadı; iki süreç kusuru bulundu:

1. **Haber kararı tutarsızdı.** Haber kararını her tarama yeniden veriyor. OZATD 08.12'de 12:16, 13:16 ve 16:16'da VBTS tedbiri nedeniyle elendi, 15:16'da seçildi. Düzeltme: olumsuz haber kararı `veri.json haber_olumsuz` içinde 5 gün hatırlanır; motor o hisseyi sonraki taramalarda kendisi eler (`karar.json` içinde `"haber_temiz": true` ile kaldırılabilir).
2. **Yasaklı hisseler aday sırasını işgal ediyordu.** `sira_max = 3` yasaklılar dahil sayılıyordu; 08.12 17:16'da ilk 3 sıranın ikisi yasaklıydı (TEHOL, GRTHO). Düzeltme: aday sırası yasaklılar çıkarıldıktan sonra sayılır. Olumsuz haber ve açık takip sırayı tutmaya devam eder (geçici durum; alt sıralarla doldurulmaz).

Bilinen sınır: ileri testte haber süzgeci yok. Modelin en üst sıraları sık sık tedbirli / spekülatif hisseler; canlıda bunlar elenince seçilenler, testteki "ilk 3" ile birebir aynı küme değil. Bunun etkisi ancak canlı sonuçlarla ölçülür (21.12 denetimi).

## 09.12 Anlık görüntü eğitimi, sığ tahta süzgeci, az işlem (ilk 1 sıra, günde en çok 2)

Kullanıcı kararı (09.12): "En iyi şekilde öğren; çok işlem açmak bize çok kazandırmaz; sığ tahtalar istemediğimiz yapılar, işlem açılmasa da olur; açılırsa terminalde SIĞ TAHTA ifadesi görünsün."

**Araştırma (ileri test, 213 gün, canlı kural: saatlik giriş, stop %2,5 saatlik kapanış, hedef %5, 2 işlem günü, komisyon %0,2):**

- **Sığ tahta ölçüsü: 20 günlük ortalama ciro.** 20-50 mn TL dilimi: 1. sıra net yaklaşık 0, ikinci yarı ekside; avantaj yok. 50 mn TL ve üstü: daha tutarlı. Piyasa değeri / halka açık değer süzgeci denendi ve reddedildi: büyük hisseler (halka açık değer 10 mr TL üstü, BIST 100 üyeleri) bu çıkış kuralında ekside; "derin tahta" ciro ile tanımlanır, şirket büyüklüğü ile değil.
- **Az işlem.** Araştırma deneyinde "her taramada yalnızca 1. sıra, günde en çok 2" kuralı, "ilk 3 sıra, günde 5" kuralından işlem başına iyi çıktı; yeni modelin iki çalıştırmasında fark tutarlı değil (aşağıdaki tablo).
- **Model gün içinde yanlış resimle çalışıyordu.** Model gün sonu mumuyla eğitiliyor, sabah taramasında yarım günlük mumla çalışıyordu. Gün içi anlarla (10, 12, 14, 16 ve kapanış) eğitilen model sabah taramalarında belirgin iyi (10:30 anı: +%0,52'ye karşı +%0,06).

**Değişiklikler:**

1. `egit.py` anlık görüntü eğitimi: her hisse-gün için 5 an (10, 12, 14, 16, kapanış); o ana kadarki kısmi günlük mum + nötr hacim; giriş o anın saatlik fiyatı; `saat` özelliği. Gruplar gün x an; ileri test günlere göre, 3 gün boşlukla. Kabul kapısı aynı (ilk 3 net - taban >= 0,2 ve fark t >= 2). `model.json` içinde `"anlik": true`, `"anlar"`, `"likit_min_tl": 5e7`. Eğitim yaklaşık 9 dakika sürer (yaklaşık 900 bin örnek; bellek yaklaşık 3 GB).
2. Sığ tahta: 20 günlük ortalama ciro 50 mn TL altı hisseler model evrenine girmez (evren yaklaşık 170-180 hisse). **24.12 güncellemesi: eşik 100 mn TL, evren yaklaşık 100 hisse (normal); aşağıdaki "24.12" bölümüne bak.** `veri.json tahta` = {esik_mn, guncelleme, sig: {kod: ciro mn TL}}; terminal bu listedeki her hissenin yanında "SIĞ TAHTA" etiketi gösterir (açık pozisyonlar, son hareketler, takip tabloları ve kopyalanan görsel). Eski kuraldan kalan açık pozisyonlar satılmaz, yalnızca etiketlenir.
3. `rules.json secim`: `sira_max = 1`, `gunluk_max = 2`. Aday sırası yasaklılar çıkarıldıktan sonra sayılır; 1. sıra habere ya da açık takibe takılırsa o taramada seçim yapılmaz (alt sırayla doldurulmaz).
4. `radar.py`: `_oz_notr(M, i, bar)` kısmi mum alır; canlıda `saat` = tarama saati (seans dışı 18).

**Yeni modelin ileri testi (09.12 taze veri, 897 bin örnek, 360 gün, 213 test günü; aynı kod iki kez çalıştırıldı):**

| | 1. çalıştırma | 2. çalıştırma |
|---|---|---|
| 1. sıra, an başına net | +%0,43 (t 2,2) | +%0,34 (t 1,6) |
| ilk 3 net (taban -%0,53) | +%0,24 (fark t 4,6) | +%0,29 (fark t 4,8) |
| Benzetim: 1. sıra, günde 2 | +%0,52 (t 2,1; son 60 gün -%0,66) | +%0,19 (t 1,0; son 60 gün -%1,46) |
| Benzetim: 1. sıra, günde 1 | +%0,50 (t 2,1) | +%0,27 (t 1,3) |
| Benzetim: ilk 3 sıra, günde 5 | +%0,19 (t 0,5) | +%0,27 (t 1,5) |

İki çalıştırma arasındaki fark ölçümün gürültüsünü gösterir (saatlik veri yeniden çekilince küçük farklar tek hisselik seçimi değiştiriyor). Sağlam olan: modelin üst sıraları tabandan iyi (fark t 4,6-4,8, iki çalıştırmada da). Sağlam olmayan: tek hisselik kuralın mutlak getirisi (işlem başına +%0,2 ile +%0,5 arası; istatistik olarak kesin değil). "Az işlem" kuralı işlem başına en az "çok işlem" kadar iyi ve kullanıcı tercihi olduğu için seçildi; üstünlüğü kanıtlanmış değildir.

**Bilinen sınırlar:** (a) Son 60 günde (düşen piyasa) hiçbir kural artıda değil; model "diğerlerinden iyi olanı" bulur, mutlak kâr garantisi vermez. (b) İşlemlerin yaklaşık %38'i stop olur; bu kuralın doğasıdır, sıfır zarar mümkün değildir. (c) Kanıt zayıf-ortadır (t 1,0-2,1); öğrenme aşaması kuralı (30 sonuç, net > 0) koruyucu olarak durur. (d) Benzetimde haber süzgeci yok.

## 21.12 karar denetimi (2 hafta): piyasa süzgeci eklendi, çıkış kuralı ve özellikler değişmedi

**Canlı sonuç (ölçü 3 model, 07.12-21.12):** 23 sonuç; hedef %22, stop %52, komisyon sonrası ortalama net -%1,20. 10.12 sonrası (1. sıra, günde 2, sığ tahta yok) 10 sonuç: 3 hedef, 6 stop, 1 süre doldu. Öğrenme aşaması 23/30; koşul sağlanmıyor (net < 0, stop > %50).

**Günlük eğitimlerin ileri testi (09.12-21.12, 9 eğitim):** ilk 3 net +%0,07 ile +%0,32 arası, tabandan fark t 2,0-4,9; seçim kuralı benzetimi işlem başına +%0,04 ile +%0,44, t -0,7 ile 1,2. Model tabandan iyi, mutlak kazanç kanıtlı değil.

**(1) Çıkış kuralı: değişmedi.** "3 gün, stop %4, hedef %8" kuralı ilk 3 net getiride canlı kuralı her eğitimde +0,1 ile +0,26 puan geçiyor, ama hiçbir eğitimde ev_t >= 2 değil ve fark +0,3 şartını tutmuyor (şart: arka arkaya 10 eğitim).

**(2) r120 / r250 özellikleri: eklenmedi.** Sızıntısız ileri testte (215 gün) ilk 3 net +%0,33 → +%0,26 (fark -0,07, t -1,2); 1. sıra +%0,65 → +%0,51.

**(3) Piyasa süzgeci: eklendi.** Kural önceden tanımlı (rejim.json düşüş tanımı), tarama anında bilinen veriyle: tüm hisselerin ortalama günlük değişimi <= -%0,5 ya da yükselen oranı < %35 ise o taramada seçim yapılmaz. İleri test (215 gün, 1. sıra, günde en çok 2):

| | İşlem | İşlem başına net | Hedef / stop | Günlük toplam (t) | Çeyrekler | Son 60 gün |
|---|---|---|---|---|---|---|
| Süzgeçsiz | 331 | +%0,45 | %34 / %37 | +0,69 (1,4) | | -0,42 |
| Süzgeçli | 241 | +%0,78 | %35 / %32 | +0,87 (2,7) | +0,83 / +1,16 / +0,31 / +1,10 | +0,93 |

Düşüş anlarında 1. sıranın net getirisi +%0,01 (308 an), diğer anlarda +%1,06 (544 an). Eşik değişikliklerine duyarlı değil (ortalama -%0,3 / -%0,7, genişlik %30 / %40: işlem başına +%0,78 ile +%0,81). Sınır: iki kuralın günlük farkının t değeri 1,0-1,8 (2'nin altında); süzgeç yalnızca işlem atlar, bu yüzden düşük riskli bulundu ve kullanıcının "az işlem" tercihine uygun. Düşüş anlarında da model tabandan iyi (fark t 2,9) ama mutlak getiri sıfır.

Uygulama: `rules.json secim.piyasa_suzgec = {ort_min: -0.005, genislik_min: 0.35}`; `radar.py _model_secim` seçim saatinde "PİYASA SÜZGECİ: geçti / DÜŞÜŞ ANI → bu taramada seçim yok" satırı basar ve `veri.json piyasa_suzgec` yazar. Süzgeç "DÜŞÜŞ ANI" dediğinde 0 seçim normaldir; hata değildir.

## 23.12 Sayfa yeniden tasarımı (kullanıcı isteği: "ultra premium, anlaşılır, kullanıcı dostu")

Yalnızca `index.html` değişti; veri, motor ve zamanlanmış görevler aynıdır. JS'in kullandığı sınıf adları ve id'ler korunmuştur.
- **Üç görünüm** (`.vnav`, `gorunum("ozet"|"secim"|"lab")`, son seçim `localStorage.gorunum`): Özet (durum paneli + sanal kasa), Seçimler (özet şeridi + BIST/ABD/Kripto), Öğrenme (laboratuvar). Telefonda gezinme çubuğu ekranın altındadır. Gizli görünümdeki tablolar görünüm açılınca `resize` olayıyla yeniden ölçülür.
- **Durum paneli** (`#hero`, `ozetCiz()`; `render()` içinden çağrılır): `ogrenme_asamasi` (sonuç sayacı ve üç koşul), `piyasa_suzgec` (ortalama değişim, yükselen oranı; eşikler -%0,5 ve %35 metinde sabit yazılıdır, `rules.json secim.piyasa_suzgec` değişirse metin de güncellenmeli), `kalite_kapisi.en_iyi` ilk 5. Eski sarı "öğrenme aşaması" şeridi (`#ogrB`) gizlendi, bilgi panele taşındı; sağlık uyarısı şeridi (`#sagB`) yerindedir.
- **Görsel sistem**: gece mürekkebi zemin, pirinç rengi ince çizgiler ve vurgu (`--acc`), alım için mavi (`--info`), başlıklarda Fraunces, arayüz ve rakamlarda Hanken Grotesk (eş genişlikli rakam). Paylaşım görselleri (tuval) eski yazı tipleriyle çizilmeye devam eder.
- Öğrenme görünümünde günlük ve model canlı sınaması en üste alındı; bölümlere atlama bağlantıları eklendi. Öğrenme günlüğünde numarası olmayan satırlar "#undefined" yerine tarihini gösterir.
- Tanıtım turu görünümler arasında kendisi geçer; iki yeni adım (üç görünüm, durum paneli).

## 24.12 Sığ tahta eşiği 50 → 100 mn TL (kullanıcı kararı)

Kullanıcı (24.12): "Sürekli sığ tahta aldığın için stop oranımız çok yükseliyor, sığ tahtayı elememiz gerekiyor." Ölçüm: 10.12'den beri seçilen 15 hissenin tamamının 20 günlük ortalama cirosu 50 mn TL üstündeydi (71-11.215 mn); 7 stopun cirosu 84-373 mn. Yani stoplar ciro ölçüsüyle "sığ" sayılan hisselerden gelmedi; kullanıcının sığ gördüğü hisseler küçük, spekülatif ama cirosu yüksek hisseler.

İleri test (215 gün, 1. sıra, günde 2, piyasa süzgeçli):

| Evren | İşlem başına net | Hedef / stop | t | Son 60 gün |
|---|---|---|---|---|
| Ciro >= 50 mn (eski) | +0,78 | %35 / %32 | 2,7 | +0,93 |
| Ciro >= 100 mn (yeni) | +0,85 | %35 / %30 | 3,6 | +0,63 |
| Ciro >= 200 mn | +0,69 | %34 / %31 | 2,8 | +0,22 |
| Ciro >= 500 mn | +0,57 | %33 / %33 | 3,5 | -0,34 |
| Halka açık değer >= 5 mr TL | +0,58 | %42 / %40 | 2,5 | +0,20 |
| Halka açık değer >= 10 mr TL | -0,24 | %27 / %46 | 0,7 | -0,10 |
| Yalnızca BIST 100 | -0,15 | %28 / %44 | 0,2 | +0,02 |

Karar: eşik 100 mn TL (`egit.py LIKIT_MIN = 1e8`, `model.json likit_min_tl`; terminaldeki SIĞ TAHTA etiketi de 100 mn altını gösterir). Büyük hisseye daraltmak (halka açık değer, BIST 100) stop oranını düşürmüyor, yükseltiyor; bu yüzden uygulanmadı. Halka açık değer verisi 09.12 tarihli tek görüntüdür (geçmişe dönük sınıflama yaklaşık).

### 24.12 (devam) Aşırı oynak tahta süzgeci: ATR/fiyat > %10 aday olmaz

Kullanıcı sığ tahta saydığı hisseleri adlandırdı: LYDHO, OZATD, UFUK, LIDER. Ortak özellikleri ciro değil (84-269 mn TL): halka açık değer yaklaşık 1 mr TL (evrenin en düşük %7'si), son 3 ayda -%50 ile -%96 düşüş ve çok yüksek oynaklık (ATR/fiyat %12-19; evren medyanı %4,5, %95'lik dilim %9). Sabit %2,5 stop bu oynaklıkta tutmaz. Bu dört hisse 07.12'den beri 28 seçimin 11'ini oluşturdu.

İleri test (215 gün, ciro >= 100 mn, 1. sıra, günde 2, piyasa süzgeçli):

| Evren | İşlem başına net | Hedef / stop | t |
|---|---|---|---|
| Süzgeçsiz | +0,85 | %35 / %30 | 3,6 |
| ATR/fiyat <= %10 (yeni) | +0,82 | %34 / %29 | 3,5 |
| ATR/fiyat <= %8 | +0,69 | %30 / %29 | 1,8 |
| Yalnızca ATR/fiyat > %8 | +0,14 | %42 / %52 | 1,2 |

Taban (tüm hisse-anlar): ATR/fiyat > %8 grubunda stop %61, net -%1,41; <= %4 grubunda stop %38. Karar: `egit.py OYNAK_MAX = .10`, `model.json oynak_max`; `radar.py _kalite_kapisi` bu hisseleri sıralamaya almaz ve `veri.json tahta.oynak` içine yazar; terminal bunlara da SIĞ TAHTA etiketi gösterir (ipucunda neden yazar). Model evreni yaklaşık 80-100 hisse (normal). Sınır: ileri testte süzgecin genel getiriye etkisi yok (bu hisseler testte seyrek seçiliyordu); beklenen fayda canlıda son haftalarda sık seçilen çökmüş hisselerin elenmesidir. Açık pozisyonlar satılmaz.

### 26.12 Baştan sona denetim: seçim yalnızca öğleden sonra taramalarında; düşüş anında seçim yok (değişmedi)

Kullanıcı talebi (25.12): "Sistemi baştan sona analiz et, hatalar varsa gider, en iyi şekilde öğren ve öner; piyasanın kötü olduğu günlerde de en iyi hisseleri bul."

**Canlı durum (07.12-25.12, ölçü 3 modelin seçimleri):** 30 seçim, 29 sonuç: 7 hedef (%24), 15 stop (%52), 7 süre doldu; komisyon sonrası ortalama net -%0,98. Stopların ortalama zararı -%3,7 (stop kuralı saatlik kapanışa baktığı için %2,5'ten derin; ileri test de aynı kuralı oynatır, fark yok). Taramalar düzenli (günde 9 tarama + ABD), veri gerilemesi yok.

**Piyasa zemini.** İleri test dönemi (12.02-23.12.2026, 216 gün): BIST 100 -%21,8; tüm hisselerin eşit ağırlıklı ortalaması günde -%0,26 (toplam yaklaşık -%44). Rastgele bir hisseyi canlı kuralla almanın beklenen neti -%0,5, düz 2 gün tutmanın -%0,9. Model "diğerlerinden iyi olanı" buluyor; bu zemin üstüne eklenen avantaj ancak bir kısmını geri alıyor.

**Araştırma (yeni veri kümesi: 892 bin anlık görüntü, 57 çıkış kuralı etiketi).**

1. *Düşüş anlarında (ortalama <= -%0,5 ya da yükselen < %35) kazandıran hisse var mı?* Tek özellik sıralamaları (günlük değişim, göreli güç, 2-60 günlük getiri, RSI, oynaklık, ciro, hacim, mum yapısı; üst ve alt %10): hepsinin sonraki 2 gün getirisi ekside; en az kaybedenler düşük oynaklıklı ve yüksek cirolu hisseler (-%0,4 ile -%0,5). Düşenler toparlamıyor (en çok düşen %10: -%2,2). Altı model türü denendi (arındırılmış canlı hedef, mutlak hedef, yalnız düşüş anlarıyla eğitim, düz 2 gün hedefi, kesit sırası özellikleri, bunların mutlak hedeflisi): düşüş anlarında 1. sıranın neti -%0,9 ile +%0,2 arasında, ikinci yarıda hepsi ekside. Öğleden sonra düşüş anlarında da +%0,2 / -%0,1 (t 0,6 / -0,3). Sonuç: bu veriyle düşüş anında kazandıran seçim yok; piyasa süzgeci aynen kalır.

2. *Kötü günlerde (düşüş trendi) ne oluyor?* 216 günün 137'si eşit ağırlıklı endeksin 20 günlük ortalamasının altında. Bu günlerde, an düşmüyorsa ve seçim öğleden sonraysa 1. sıra +%0,72 (100 işlem, t 2,1; çeyrekler +0,33 +0,57 +0,45 0,00). Son 5 günde piyasa %3'ten fazla düşmüş ve an düşmüyorsa +%1,04 (39 işlem). Yani kötü günde seçim, piyasanın o an düşmeyi bıraktığı öğleden sonra anında yapılır; düşerken yapılmaz.

3. *Seçim saati (ana bulgu).* Düşüş anı dışında 1. sıranın işlem başına neti (üç tohum ortalaması model, canlı evren): 10:30 anı +%0,31 (t 0,9), 12:30 +%0,70, 14:30 +%1,14 (t 3,6), 16:30 +%1,41 (t 4,6; kazanan %69, dört çeyrek de artıda). Taban getiri saatten bağımsız (-%0,5): fark seçimin isabetinden geliyor. Aynı sıra 09.12'den beri model.json "anlar" tablosunda da görülüyordu. Eski kural günün ilk uygun anında (çoğunlukla sabah) seçip günlük sınırı dolduruyordu.

4. *Hedef değişkeni.* Düz 2 günlük getiriyle eğitilen model sabah anlarında daha iyi (+%0,9), öğleden sonra aynı (+%1,1 / +%1,4); eşli fark t 1,3-1,9, kesin değil. Öğleden sonra kuralında fark kalmadığı için hedef değiştirilmedi.

5. *Çıkış kuralı.* Başa baş stopu (+%3 görülünce stop girişe), s4/h8, 3 gün, stopsuz 2 gün: hiçbiri canlı kuraldan anlamlı iyi değil; stopsuz tutmak belirgin kötü. Değiştirilmedi.

**Karar.** `rules.json secim.saat = [14, 15, 16]` (14:16, 15:16, 16:16 taramaları); 1. sıra, günde en çok 2, piyasa süzgeci, sığ/oynak tahta süzgeçleri aynen. Üretim betiğiyle ileri test (egit.py, 215 gün):

| Kural | İşlem | İşlem başına net | Kazanan | Hedef / stop | Çeyrekler (günlük toplam) |
|---|---|---|---|---|---|
| Öğleden sonra, düşüş anı yok (yeni canlı kural) | 161 | +0,85 | %62 | %34 / %28 | +1,14 +1,10 +0,67 -0,38 |
| Tüm gün içi anlar, düşüş anı yok (eski) | 225 | +0,23 | %55 | %32 / %39 | +0,89 +0,94 +0,54 -1,44 |
| Yalnız sabah-öğlen | 196 | +0,21 | %55 | %31 / %39 | +1,17 +0,56 +0,55 -1,53 |
| Öğleden sonra, süzgeçsiz | 264 | +0,51 | %58 | %31 / %33 | +1,16 +1,31 +0,99 -0,99 |
| Yalnız 16:30 anı, günde 1 | 121 | +1,18 | %65 | %34 / %24 | +1,78 +0,63 +0,40 -0,17 |

**Sınırlar (açıkça).** (a) Son çeyrekte (08.10-22.12) yeni kural da ekside (-0,38; araştırma çalıştırmasında +0,08): eski kuralın kaybını dörtte bire indiriyor ama bu dönemde kâr göstermiyor. (b) Eğitim anları 14:30 ve 16:30'dur; canlı taramalar 14:16, 15:16, 16:16: 15:16 iki ölçülen an arasında, doğrudan ölçülmedi. (c) Saat etkisi birkaç seçenek arasından seçildi; güveni artıran şey dört anın sıralı artması, iki modelde ve iki evrende aynı çıkması ve 09.12'den beri bağımsız görülmesi. (d) Öğrenme aşaması kuralı aynen: 30 sonuç ve artı net olmadan seçim öneri sayılmaz. 26.12 öncesi sonuçlar eski (sabah ağırlıklı) kuraldandır; son 60 seçim penceresi yeni kuralla doldukça ölçü yeni kuralı gösterir.

**Giderilen hatalar.** (1) egit.py "seçim kuralı benzetimi" canlı kuralı izlemiyordu (piyasa süzgeci ve seçim saati yoktu): artık ilk satır canlı kuralın kendisi, yanında eski kural ve kıyas satırları; çeyrek dökümü eklendi. (2) model.json doğrulama metni sığ tahta eşiğini hâlâ "50 mn" yazıyordu: artık LIKIT_MIN ve OYNAK_MAX değerlerinden üretiliyor. (3) radar.py "SEÇİM SAATİ DEĞİL" açıklaması eskiydi. Açık pozisyonlara dokunulmadı.

### 30.12 Yıl değişimi hatası: BTCIM yanlışlıkla "süre doldu" sayıldı

- **Hata:** tarihler yılsız ("04.01") tutuluyor; `bitis_gecti`, `vade_ts` ve `_dm` içinde bulunulan yılı varsayıyordu. 30.12 16:18'de seçilen BTCIM'in vadesi 04.01 (31.12 işlem günü, 01.01 tatil); motor bunu 04.01.2026 okudu ve 17:16 taramasında kaydı Başarısız sayıp kasadan sattı (-20,56 TL komisyon).
- **Düzeltme:** `_yil(ay, gun)`: yılsız tarihin yılı, bugünden en çok 20 gün ileride olan en geç yıldır. `tarih_ts`, `bitis_gecti`, `vade_ts`, `_dm` (ay yıl değişiminde artmaya devam eder), `sayfa_kontrol.py` ve sayfadaki `tsDM` / `etTs` / arşiv dosya adı bu kuralı kullanır.
- **Veri onarımı:** BTCIM history kaydı Bekliyor'a döndü; kasada satış geri alındı, pozisyon yeniden açık (vade 04.01 18:00).
- **Takvim:** 2027 resmî tatilleri eklendi (dinî bayram tarihleri hesapla alındı, Borsa İstanbul duyurusuyla doğrulanmalı).
- **Sınama:** 30.12, 31.12, 04.01.2027 (17:16 ve 18:16) ve 15.06.2027 anları benzetildi; kasa adımı onarılmış veride BTCIM'i 04.01 sabahına kadar açık tuttu.

### 01.01.2027 Tatil takvimi doğrulaması

- 2027 listesi, Borsa İstanbul'un 2027 tatil duyurusunu aktaran haberlerle karşılaştırıldı (resmî site bu ortamdan açılmıyor). Tam gün kapalı 11 gün: 01.01, 09-11.03 (Ramazan Bayramı), 23.04, 17-19.05 (Kurban Bayramı, 15-16.05 hafta sonu), 15.07, 30.08, 29.10. Motor ve sayfadaki liste bununla aynı.
- Yarım gün 2 gün: 08.03 ve 28.10 (seans öğlen kapanır). `YARIM` eklendi: bu günlerde seçim saatleri kapanıştan sonraya düştüğü için yeni seçim yapılmaz; gün işlem günü sayılmaya devam eder.

## 02.01.2027 Stop ve çıkış kuralı: stop %2, sabit +%5 satışı yerine iz süren stop (kullanıcı kararı)

**Neden.** Kasa 50 günde +%3,4 yaptı; aynı sürede aylık %3 faiz +%5,05 getirirdi. 37 stopun ortalama kaybı -%4,07 idi (stop seviyesi %2,5), kazananlar ise +%5'te satılıyordu (ISCTR, ASELS gibi yürüyen hisselerde kârın çoğu masada kaldı). Kullanıcı: "kâr marjını %2,5'a çekelim, %2,5'a gelen hisseyi satmak yerine iz süren stopla takip edelim".

**Sınama.** Sistemin gerçek seçimleri (history 316 + gölge 36 kayıt) Yahoo 15 dk mumlarıyla yeniden oynatıldı (canlı sonuçla uyum 300/304). İşlem başına net getiri, komisyon dahil:
- Canlı kural (saatlik kapanış stopu %2,5, hedef +%5): +%0,46. Saatlik kapanış %2,0: +%0,60 (fark +0,13, t 2,3; Aralık model seçimlerinde +0,34, t 3,1). %3 ve üstü daha kötü; %2 altı ek kazanç vermiyor. Bir yıllık saatlik veride 212 bin hisse-günde de yön aynı (dar stop az farkla iyi, geniş stop belirgin kötü).
- Fiyat stopa DEĞDİĞİ AN satış (%1,5-%5), 15 ve 30 dk kapanış onayı, ek sert stop (%3,5-%7), başabaş stopu: hepsi canlı kuraldan kötü ya da farksız (değdiği an satışta stop oranı %46 → %56, hedef %45 → %37). Stop kaybını büyüten saatlik kapanışı beklemek ama bekleme iğnelerde kurtarıyor; net etkisi olumlu.
- Sabit hedef +%2,5: kârlı işlem %48 → %62 ama işlem başına +%0,22 (fark -0,38, t -2,6). Tek başına uygulanmadı.
- İz süren stop (+%2,5'ta başlar, zirveden %1; +%5 sonrası %2; iz etkinken vade +8 gün): +%0,95 (fark +0,36, t 1,6), kârlı işlem %48 → %59, stop %48 → %37. Dönemlere göre fark: 06-12 Kasım +0,07, 13-20 Kasım +1,00, Aralık model seçimleri +0,13, kasanın son 34 seçimi +0,50. Hiçbir dönemde eski kuraldan kötü değil; kazanç trendli dönemlerde büyük, istatistik henüz kesin değil.
- Örnekler (eski → yeni): ISCTR 21.12 +%4,8 → +%16,6; ASELS 28.12 +%4,8 → +%6,5; UFUK 24.12 -%3,0 → -%2,5.

**Kural (radar.py `STOP_TAVAN = 0.02`, `IZ`, `_iz_sonuc`).**
1. Stop: alışın %2 altı; kapanmış 1 saatlik mum bu seviyenin altında kapanırsa o kapanıştan satılır (iğne sayılmaz). Yalnız iz başlamadan önce geçerlidir.
2. Fiyat +%2,5'a ulaşınca satılmaz; iz süren stop başlar: zirvenin %1 altı. Zirve +%5'i geçince mesafe %2 olur. Seviye yalnız yükselir. 15 dk mumda fiyat seviyeye değerse o seviyeden (binde 1,5 kayma payıyla) satılır.
3. İz başlamadıysa vade 2 işlem günü (kapanıştan çıkış, "süre doldu"). İz etkinse vade dolsa da pozisyon taşınır, vadeden sonra en çok 8 işlem günü.
4. Sonuç adları: stop → "Stop"; iz süren stopla çıkış +%5 ve üstüyse "Başarılı", altındaysa "Kâr korundu" (`kar_koruma: {fiyat, zaman, tur, zirve}`); `degisim` gerçekleşen çıkış yüzdesidir. Kasa "Başarılı"da da gerçek çıkış fiyatını kullanır. Açık kayıtta `iz: {aktif, zirve, seviye, seviye_yuzde}` tutulur; kasadaki açık pozisyonun "stop"u etkin iz seviyesidir.
5. Yalnız `cikis_kural: "iz"` taşıyan kayıtlara uygulanır (02.01'den sonraki seçimler, history ve gölge). Önceki açık kayıtlar (BTCIM 30.12) eski kuralla sonuçlanır. ABD ve kripto eski kuraldadır.
6. `kontrol` komutu BIST kayıtları için 15 dk mumları bir kez indirir, saatlik mumları onlardan toplar (`_saatlik_topla`).

**Model ve ölçümler.** `egit.py` etiketi aynı kuralı saatlik mumlarla benzetir (`oyna_iz`, ölçü 4); eski sabit hedef kuralı "çıkış kıyası" tablosunda ölçülmeye devam eder. `model_canli.py` de aynı kuralı kullanır; iz etkin olup henüz kapanmamış hisseler kilitlenen iz seviyesinden sayılır (geçici). "Hedef" sütunları artık "kârla çıkış" anlamındadır. Öğrenme aşaması kuralı, kalite kapısı eşiği ve yasaklı liste DEĞİŞMEDİ; sayaç aynı kayıtlarla sürer.

**Gerçek işlemde.** Kural, aracı kurumda "iz süren stop" emriyle uygulanabilir; sanal kasa 15 dk mumlarla aynı şeyi geriye dönük hesaplar. Sistem saatte bir çalıştığı için çıkışlar sayfaya en geç bir saat gecikmeyle düşer, fiyat ise iz seviyesidir.

**Açık kalanlar.** Boştaki nakde para piyasası fonu getirisi ve günde 3 hisseye kadar alım (canlı sınamada ilk 3: işlem başına +%1,18) ayrıca ele alınacak.

**Ek (02.01 13:22, kullanıcı düzeltmesi).** Günlük işlem sayısı sınırı yoktur; sınır aynı anda en fazla 5 açık pozisyondur (`PORTFOY_MAX = 5`, hisse başına 20.000 ₺). `rules.json secim.gunluk_max = 10` yalnızca emniyet sınırıdır; seçim 10:16-16:16 taramalarında, her taramada yalnız 1. sıra. Satılan hisse aynı gün yeniden seçilebilir (tek engel hissenin o an açık takipte olması).

**Boştaki nakit para piyasası fonunda (02.01.2027, kullanıcı kararı).** Kasada hissede olmayan nakit, büyük banka para piyasası fonlarında durduğu varsayımıyla değerlenir: `kasa.nakit_getiri_aylik = 0.025` (aylık net %2,5). Dayanak (01.01.2027): Ak Portföy ALE aylık %3,22, Vakıfbank VK6 %3,20, İş Portföy para piyasası fonları %3,05-3,11 brüt; stopaj sonrası yaklaşık %2,5-2,7. TCMB politika faizi %36. Getiri `cmd_kasa` içinde takvim günü başına bileşik işler (`kasa.fon_son`, `kasa.fon_toplam`, `ozet.fon_tl`), geriye dönük uygulanmaz. Faiz düştükçe oran elle güncellenmelidir. Fon krizi notu: SPK 17.09.2026'da yedi küçük portföy şirketinin (Tera, Pusula, Hedef, Atlas, A1 Capital, Pardus, Bulls) 131 fonunu tasfiyeye aldı; sorun, fonların halka açıklığı düşük hisselere yüklenmesiydi. Varsayım yalnızca mevduat, ters repo ve devlet tahvili tutan büyük banka para piyasası fonları içindir.

## 02.01.2027 Araştırma: yeni teknik ölçümler ve model ayarları (sonuç: hiçbiri alınmadı)

Kullanıcı isteği: destek, direnç, formasyon ve benzeri başka hangi ölçümler skoru iyileştirir, araştır. Betikler ve ham çıktılar `lab/arastirma_0201/` altında (yeniden çalıştırılabilir; canlı motora bağlı değil).

Yöntem: 540 hisse, 355-360 işlem günü (07.2025 - 12.2026), etiket canlı çıkış kuralı (iz süren stop, saatlik mumlarla). İleri test: 7 blok x 30 gün, eğitim ile test arasında 11 gün boşluk, egit.py ile aynı model ayarı ve aynı alınabilir evren (tavana yakın, sığ ve aşırı oynak tahtalar hariç). Kıyas günlük eşli farkla: ilk 5, ilk 10 ortalaması ve sıra korelasyonu (IC). İki ayrı anda bakıldı: kapanış ve 14:00 (gün içi ölçümler bir gün gecikmeli, sızıntı olmasın diye).

Denenen 9 grup, 106 yeni ölçüm: destek-direnç (pivot tepe ve diplere ATR cinsinden uzaklık, dokunuş sayısı, taze kırılım), Fibonacci (60 ve 120 günlük salınımda geri çekilme, seviyeye yakınlık), formasyon (çift dip, çift tepe, yükselen tepe-dip, bayrak, üçgen, sıkışma, kanal), hacim yapısı, oynaklık ve getiri yapısı, göreli güç (kesit sırası, endekse ve sektöre göre), piyasa genişliği, takvim, saatlik mum yapısı.

Sonuç: hiçbir grup iki anda birden anlamlı iyileşme vermedi. 14:00 anında taban ilk 1 +0,94, ilk 5 +0,31; grupların ilk 5 farkı -0,03 ile -0,13 arası (t -0,3 .. -1,3). Fibonacci 14:00'te IC +0,011 (t 3,3) ve ilk 10 +0,14 (t 2,3) verdi ama kapanışta IC -0,002 ve ilk 10 +0,01: tekrarlanmadı, ilk 1-5 sıraya da yansımadı. Bu ölçümlerin taşıdığı bilgi mevcut 82 ölçümde zaten var.

Model ayarları (11 seçenek): etiket kırpma kapanışta iyi göründü (IC +0,021, t 4,3; ilk 5 +0,26) ama 14:00 anında ilk 5 -0,24 .. -0,33 (t -2,0 .. -2,8) ile TERS çıktı: alınmadı. Derin ağaç, 5 modelin ortalaması, yakın tarihe ağırlık, sıra etiketi, mutlak hata, sınıflandırma: tekrarlanan kazanç yok. Ders: tek anda görülen iyileşme ikinci anda doğrulanmadan modele girmez.

Listede kalıcılık: 14:00 ilk 5'teki hisse dün kapanışta da evrenin ilk %10'undaysa ortalama +0,45, değilse +0,28 (t 0,6): yön olumlu, kanıt yetersiz. model_izi kaydı biriktikçe canlı veriyle yeniden bakılacak.

Bundan sonra araştırılacaklar (fiyat grafiği dışı veri; öncelik sırasıyla): 1) bilanço takvimi ve sürprizi (açıklama sonrası sürüklenme), 2) KAP'ta olumlu bildirim türleri (pay geri alım, yeni iş, bedelsiz) ve açıklama saati, 3) yabancı payı ve takas değişimi, 4) çıkışta destek seviyesine göre stop (seçimde değil çıkışta), 5) listede kalıcılık (model_izi birikince).
