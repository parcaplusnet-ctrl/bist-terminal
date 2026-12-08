#!/usr/bin/env python3
"""Amazon MX <- Amazon US urun tarayici (Amazon SP-API ile).

Kullanim:
  python tarayici.py kontrol     # anahtarlar calisiyor mu, hangi pazarlara erisim var
  python tarayici.py tara        # gercek tarama
  python tarayici.py tara --demo # sahte veriyle deneme (anahtar gerekmez)
"""
import argparse
import datetime as dt
import json
import math
import os
import random
import re
import sys
import time
import unicodedata
from pathlib import Path

KLASOR = Path(__file__).resolve().parent
MX = "A1AM78C64UM0Y8"
US = "ATVPDKIKX0DER"
AMAZON_SATICI = {MX: "AVDBXBAVVSXLQ", US: "ATVPDKIKX0DER"}
API = "https://sellingpartnerapi-na.amazon.com"

# Uc nokta basina iki cagri arasi en az bekleme (saniye) - Amazon'un limitlerine gore
BEKLEME = {"katalog": 0.6, "teklif_toplu": 10.5, "ucret": 1.1, "kisit": 0.25, "satici": 60}


# ---------------------------------------------------------------- yardimcilar
def duz(s):
    """Kucuk harf + aksansiz metin (colageno == colágeno)."""
    s = unicodedata.normalize("NFKD", str(s or "").lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def kelime_var(metin, kelimeler):
    """Tam kelime eslesmesi: 'led' kelimesi 'sealed' icinde eslesmez."""
    m = duz(metin)
    for k in kelimeler:
        if re.search(r"(?<![a-z0-9])" + re.escape(duz(k)) + r"(?![a-z0-9])", m):
            return k
    return None


def env_yukle():
    p = KLASOR / ".env"
    if p.exists():
        for satir in p.read_text().splitlines():
            if "=" in satir and not satir.strip().startswith("#"):
                k, v = satir.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


AGIRLIK = {"pounds": 0.45359237, "ounces": 0.0283495, "kilograms": 1, "grams": 0.001}
UZUNLUK = {"inches": 2.54, "centimeters": 1, "millimeters": 0.1, "meters": 100}


def olcu(d, tablo):
    if not d or d.get("value") is None:
        return None
    carpan = tablo.get(str(d.get("unit", "")).lower())
    return float(d["value"]) * carpan if carpan else None


# ---------------------------------------------------------------- SP-API
class SpApi:
    def __init__(self):
        import requests
        self.s = requests.Session()
        eksik = [k for k in ("SPAPI_CLIENT_ID", "SPAPI_CLIENT_SECRET", "SPAPI_REFRESH_TOKEN") if not os.environ.get(k)]
        if eksik:
            sys.exit("Eksik anahtar: " + ", ".join(eksik) + "  (.env dosyasini doldur, bkz. README)")
        self.token, self.token_bitis, self.son = None, 0, {}

    def _token(self):
        if self.token and time.time() < self.token_bitis:
            return self.token
        r = self.s.post("https://api.amazon.com/auth/o2/token", data={
            "grant_type": "refresh_token",
            "refresh_token": os.environ["SPAPI_REFRESH_TOKEN"],
            "client_id": os.environ["SPAPI_CLIENT_ID"],
            "client_secret": os.environ["SPAPI_CLIENT_SECRET"]}, timeout=30)
        if r.status_code != 200:
            sys.exit(f"Amazon girisi basarisiz ({r.status_code}): {r.text[:300]}")
        j = r.json()
        self.token, self.token_bitis = j["access_token"], time.time() + j.get("expires_in", 3600) - 300
        return self.token

    def cagri(self, tur, method, yol, params=None, body=None):
        for deneme in range(7):
            bekle = self.son.get(tur, 0) + BEKLEME[tur] - time.time()
            if bekle > 0:
                time.sleep(bekle)
            self.son[tur] = time.time()
            r = self.s.request(method, API + yol, params=params, json=body, timeout=60,
                               headers={"x-amz-access-token": self._token(), "user-agent": "mx-tarayici/1.0"})
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(min(60, 2 ** deneme + BEKLEME[tur]))
                continue
            if r.status_code >= 400:
                raise RuntimeError(f"{yol} -> {r.status_code}: {r.text[:300]}")
            return r.json()
        raise RuntimeError(f"{yol}: Amazon surekli limit/sunucu hatasi veriyor")

    def pazarlar(self):
        return self.cagri("satici", "GET", "/sellers/v1/marketplaceParticipations")

    def katalog_ara(self, kelime, sayfa_token=None):
        p = {"marketplaceIds": MX, "keywords": kelime, "pageSize": 20,
             "includedData": "summaries,salesRanks,dimensions"}
        if sayfa_token:
            p["pageToken"] = sayfa_token
        return self.cagri("katalog", "GET", "/catalog/2022-04-01/items", params=p)

    def teklifler(self, asinler, pazar):
        """En fazla 20 ASIN -> {asin: payload}"""
        body = {"requests": [{"uri": f"/products/pricing/v0/items/{a}/offers", "method": "GET",
                              "MarketplaceId": pazar, "ItemCondition": "New"} for a in asinler]}
        j = self.cagri("teklif_toplu", "POST", "/batches/products/pricing/v0/itemOffers", body=body)
        sonuc = {}
        for x in j.get("responses", []):
            if x.get("status", {}).get("statusCode") == 200:
                pl = x.get("body", {}).get("payload") or {}
                if pl.get("ASIN"):
                    sonuc[pl["ASIN"]] = pl
        return sonuc

    def ucret(self, asin, fiyat_mxn):
        body = {"FeesEstimateRequest": {"MarketplaceId": MX, "IsAmazonFulfilled": False, "Identifier": asin,
                "PriceToEstimateFees": {"ListingPrice": {"CurrencyCode": "MXN", "Amount": round(fiyat_mxn, 2)}}}}
        j = self.cagri("ucret", "POST", f"/products/fees/v0/items/{asin}/feesEstimate", body=body)
        res = j.get("payload", {}).get("FeesEstimateResult", {})
        if res.get("Status") != "Success":
            return None
        return float(res["FeesEstimate"]["TotalFeesEstimate"]["Amount"])

    def kisit(self, asin):
        sid = os.environ.get("SPAPI_SELLER_ID")
        if not sid:
            return None
        j = self.cagri("kisit", "GET", "/listings/2021-08-01/restrictions",
                       params={"asin": asin, "sellerId": sid, "marketplaceIds": MX, "conditionType": "new_new"})
        nedenler = [n.get("reasonCode") or n.get("message", "?")
                    for k in j.get("restrictions", []) for n in k.get("reasons", [])]
        return nedenler  # bos liste = satabilirsin


class DemoApi:
    """Gercek API ile ayni bicimde sahte veri uretir; hatti anahtarsiz denemek icin."""

    def __init__(self):
        self.r = random.Random(7)
        self.u = {}

    def pazarlar(self):
        return {"payload": [{"marketplace": {"id": MX, "name": "Amazon.com.mx"}, "participation": {"isParticipating": True}},
                            {"marketplace": {"id": US, "name": "Amazon.com"}, "participation": {"isParticipating": True}}]}

    def katalog_ara(self, kelime, sayfa_token=None):
        r, items = self.r, []
        ekler = ["", "", "", " con bateria recargable", " de vidrio", " LED", " premium", " 6 piezas"]
        markalar = ["Genérico", "HomeMax", "Kivo", "Stanley", "Lumora", "Nike", "Ordena", "PetJoy"]
        for i in range(10):
            asin = "B0" + "".join(r.choice("ABCDEFGHJKLMNPQRSTUVWXYZ0123456789") for _ in range(8))
            mxf = r.uniform(180, 1800)
            self.u[asin] = dict(mx=mxf, us=mxf / 18.2 * r.uniform(0.12, 0.7), satici=r.randint(1, 16),
                                amazon=r.random() < 0.15, usvar=r.random() < 0.9, kisit=r.random() < 0.12)
            items.append({"asin": asin,
                          "summaries": [{"marketplaceId": MX, "brand": r.choice(markalar),
                                         "itemName": kelime.title() + r.choice(ekler) + f" modelo {i + 1}",
                                         "browseClassification": {"displayName": "Hogar y Cocina"}}],
                          "salesRanks": [{"marketplaceId": MX, "displayGroupRanks": [
                              {"title": "Hogar y Cocina", "rank": int(10 ** r.uniform(2, 5))}]}],
                          "dimensions": [{"marketplaceId": MX, "package": {
                              "weight": {"unit": "pounds", "value": round(r.uniform(0.2, 3.2), 2)},
                              "length": {"unit": "inches", "value": r.uniform(4, 14)},
                              "width": {"unit": "inches", "value": r.uniform(3, 9)},
                              "height": {"unit": "inches", "value": r.uniform(1, 5)}}}]})
        return {"items": items}

    def teklifler(self, asinler, pazar):
        s = {}
        for a in asinler:
            u = self.u[a]
            if pazar == US and not u["usvar"]:
                continue
            f, cur = (u["mx"], "MXN") if pazar == MX else (u["us"], "USD")
            teklif = [{"SellerId": "A" + a[2:], "IsBuyBoxWinner": True, "IsFulfilledByAmazon": pazar == US}]
            if u["amazon"] and pazar == MX:
                teklif.append({"SellerId": AMAZON_SATICI[MX], "IsBuyBoxWinner": False})
            s[a] = {"ASIN": a, "Offers": teklif, "Summary": {"TotalOfferCount": u["satici"],
                    "BuyBoxPrices": [{"condition": "New", "LandedPrice": {"Amount": round(f, 2), "CurrencyCode": cur}}]}}
        return s

    def ucret(self, asin, fiyat):
        return round(fiyat * self.r.choice([0.10, 0.15, 0.15, 0.15]) * 1.16, 2)

    def kisit(self, asin):
        return ["APPROVAL_REQUIRED"] if self.u[asin]["kisit"] else []


# ---------------------------------------------------------------- analiz
def katalog_oku(it):
    """Katalog kaydindan sade urun bilgisi."""
    def pazar_kaydi(liste):
        for x in liste or []:
            if x.get("marketplaceId") == MX:
                return x
        return (liste or [{}])[0]
    oz = pazar_kaydi(it.get("summaries"))
    sr = pazar_kaydi(it.get("salesRanks"))
    siralar = sr.get("displayGroupRanks") or sr.get("classificationRanks") or []
    paket = pazar_kaydi(it.get("dimensions")).get("package") or pazar_kaydi(it.get("dimensions")).get("item") or {}
    kg = olcu(paket.get("weight"), AGIRLIK)
    boy = [olcu(paket.get(k), UZUNLUK) for k in ("length", "width", "height")]
    return {"asin": it["asin"], "baslik": oz.get("itemName", ""), "marka": oz.get("brand") or oz.get("brandName") or "",
            "kategori": (siralar[0].get("title") if siralar else None)
                        or (oz.get("browseClassification") or {}).get("displayName", ""),
            "sira": siralar[0].get("rank") if siralar else None,
            "kg": kg, "hacim_cm3": boy[0] * boy[1] * boy[2] if all(boy) else None}


def teklif_oku(pl, pazar):
    oz = pl.get("Summary") or {}
    def tutar(liste):
        yeni = [x for x in liste or [] if str(x.get("condition", "New")).lower() == "new"]
        fiyatlar = [float((x.get("LandedPrice") or x.get("ListingPrice") or {}).get("Amount", 0)) for x in yeni]
        fiyatlar = [f for f in fiyatlar if f > 0]
        return min(fiyatlar) if fiyatlar else None
    bb = tutar(oz.get("BuyBoxPrices"))
    teklifler = pl.get("Offers") or []
    kazanan = next((o for o in teklifler if o.get("IsBuyBoxWinner")), {})
    return {"fiyat": bb or tutar(oz.get("LowestPrices")), "buybox_var": bb is not None,
            "satici": oz.get("TotalOfferCount") or len(teklifler),
            "amazon": any(o.get("SellerId") == AMAZON_SATICI[pazar] for o in teklifler),
            "fba": bool(kazanan.get("IsFulfilledByAmazon"))}


def kar_hesapla(mx_fiyat, us_fiyat, kg, hacim_cm3, m, kur, amazon_ucreti=None):
    """Tum sonuclar MXN. amazon_ucreti verilirse (API'den gercek ucret) varsayilan komisyon yerine kullanilir."""
    net_satis = mx_fiyat / (1 + m["iva_orani"]) if m["satis_fiyati_iva_dahil"] else mx_fiyat
    if amazon_ucreti is None:
        amazon_ucreti = mx_fiyat * m["varsayilan_komisyon"] * (1 + m["iva_orani"] if m["komisyona_iva_ekle"] else 1)
    isr = net_satis * m["isr_stopaj"]
    kargo_kg = max(kg, (hacim_cm3 or 0) / m["hacim_boleni"], m["min_kargo_agirligi_kg"])
    maliyet_usd = (us_fiyat * (1 + m["us_satis_vergisi"] + m["gumruk_orani"])
                   + m["depo_paket_ucreti_usd"] + kargo_kg * m["kargo_usd_kg"])
    maliyet = maliyet_usd * kur * (1 + m["kur_tamponu"])
    iade = mx_fiyat * m["iade_kayip_tamponu"]
    kar = net_satis - amazon_ucreti - isr - maliyet - iade
    return {"kar": kar, "maliyet": maliyet, "amazon_ucreti": amazon_ucreti, "kargo_kg": kargo_kg,
            "roi": kar / maliyet if maliyet else 0, "marj": kar / mx_fiyat if mx_fiyat else 0}


def puanla(u, t):
    """0-100: kar orani (45) + satis hizi (35) + rekabet (20)."""
    kar_p = min(u["oran"] / 0.5, 1) * 45
    hiz_p = max(0, 1 - math.log10(max(u["sira"], 1)) / math.log10(max(t["max_sales_rank"], 10))) * 56
    s = u["mx_satici"]
    rek_p = 20 if 3 <= s <= 8 else 12 if s <= 10 else 6
    return round(kar_p + min(hiz_p, 35) + rek_p, 1)


def kur_bul(m):
    if m.get("kuru_internetten_cek"):
        try:
            import requests
            return float(requests.get("https://open.er-api.com/v6/latest/USD", timeout=15).json()["rates"]["MXN"]), "canli"
        except Exception:
            pass
    return float(m["usd_mxn_kur"]), "config"


def tara(api, cfg, limit=None):
    t, m, h = cfg["tarama"], cfg["maliyet"], cfg["hedef"]
    kur, kur_kaynak = kur_bul(m)
    print(f"Kur: 1 USD = {kur:.2f} MXN ({kur_kaynak})")
    urunler, elenen = {}, []

    def ele(u, neden):
        u["neden"] = neden
        elenen.append(u)

    # 1) Kesif: Amazon MX katalog aramasi
    for kelime in t["anahtar_kelimeler"][:limit]:
        token = None
        for _ in range(t["sayfa_sayisi_kelime_basi"]):
            try:
                j = api.katalog_ara(kelime, token)
            except RuntimeError as e:
                print("  ! arama hatasi:", e)
                break
            for it in j.get("items", []):
                if it["asin"] not in urunler:
                    urunler[it["asin"]] = dict(katalog_oku(it), kelime=kelime)
            token = (j.get("pagination") or {}).get("nextToken")
            if not token:
                break
        print(f"  arandi: {kelime:35s} toplam urun: {len(urunler)}")

    # 2) On eleme (API harcamadan): risk + sira + agirlik
    aday = []
    for u in urunler.values():
        metin = u["baslik"] + " " + u["marka"]
        if (k := kelime_var(metin, cfg["yasakli_markalar"])):
            ele(u, f"riskli marka: {k}")
        elif (k := kelime_var(u["baslik"], cfg["yasakli_kelimeler"])):
            ele(u, f"riskli urun tipi: {k}")
        elif (k := kelime_var(u["kategori"], cfg["yasakli_kategori_kelimeleri"])):
            ele(u, f"riskli kategori: {k}")
        elif not u["sira"]:
            ele(u, "satis sirasi yok (satmiyor olabilir)")
        elif u["sira"] > t["max_sales_rank"]:
            ele(u, f"yavas satiyor (sira {u['sira']})")
        elif u["kg"] and u["kg"] > t["max_agirlik_kg"]:
            ele(u, f"agir ({u['kg']:.1f} kg)")
        else:
            aday.append(u)
    print(f"On elemeden gecen: {len(aday)} / {len(urunler)}")

    # 3) Amazon MX fiyat + rekabet
    def toplu(liste, pazar):
        s = {}
        for i in range(0, len(liste), 20):
            try:
                s.update(api.teklifler([u["asin"] for u in liste[i:i + 20]], pazar))
            except RuntimeError as e:
                print("  ! fiyat hatasi:", e)
        return s

    mx_t, aday2 = toplu(aday, MX), []
    for u in aday:
        o = teklif_oku(mx_t[u["asin"]], MX) if u["asin"] in mx_t else None
        if not o or not o["fiyat"]:
            ele(u, "MX'te aktif teklif yok")
            continue
        u.update(mx_fiyat=o["fiyat"], mx_satici=o["satici"], mx_buybox=o["buybox_var"])
        if o["amazon"] and t["amazon_satiyorsa_ele"]:
            ele(u, "Amazon'un kendisi satiyor")
        elif not t["min_mx_fiyat_mxn"] <= o["fiyat"] <= t["max_mx_fiyat_mxn"]:
            ele(u, f"fiyat aralik disi ({o['fiyat']:.0f} MXN)")
        elif o["satici"] < t["min_satici_sayisi"]:
            ele(u, "tek satici (marka sahibi olabilir, sikayet riski)")
        elif o["satici"] > t["max_satici_sayisi"]:
            ele(u, f"cok rakip ({o['satici']} satici)")
        else:
            aday2.append(u)
    print(f"MX fiyat/rekabet elemesinden gecen: {len(aday2)}")

    # 4) Amazon US alis fiyati + kar
    us_t, aday3 = toplu(aday2, US), []
    for u in aday2:
        o = teklif_oku(us_t[u["asin"]], US) if u["asin"] in us_t else None
        if not o or not o["fiyat"]:
            ele(u, "Amazon US'te satilmiyor")
            continue
        u.update(us_fiyat=o["fiyat"], us_fba=o["fba"], agirlik_tahmini=not u["kg"])
        kg = u["kg"] or t["varsayilan_agirlik_kg"]
        k = kar_hesapla(u["mx_fiyat"], u["us_fiyat"], kg, u["hacim_cm3"], m, kur)
        u.update(k, oran=k["roi"] if h["kar_orani_tabani"] == "maliyet" else k["marj"], ucret_kesin=False)
        if u["oran"] < h["min_kar_orani"] - 0.07:  # kesin ucretle kurtarma payi
            ele(u, f"kar dusuk (%{u['oran'] * 100:.0f})")
        else:
            aday3.append(u)
    print(f"Kar on elemesinden gecen: {len(aday3)}")

    # 5) Kesin Amazon ucreti + satis izni
    kazanan = []
    for u in aday3:
        try:
            ucret = api.ucret(u["asin"], u["mx_fiyat"])
        except RuntimeError:
            ucret = None
        if ucret:
            kg = u["kg"] or t["varsayilan_agirlik_kg"]
            k = kar_hesapla(u["mx_fiyat"], u["us_fiyat"], kg, u["hacim_cm3"], m, kur, amazon_ucreti=ucret)
            u.update(k, oran=k["roi"] if h["kar_orani_tabani"] == "maliyet" else k["marj"], ucret_kesin=True)
        if u["oran"] < h["min_kar_orani"] or u["kar"] < h["min_kar_mxn"]:
            ele(u, f"kar dusuk (%{u['oran'] * 100:.0f}, {u['kar']:.0f} MXN)")
            continue
        try:
            kisit = api.kisit(u["asin"])
        except RuntimeError:
            kisit = None
        u["izin"] = "bilinmiyor" if kisit is None else "var" if not kisit else "YOK"
        if kisit:
            ele(u, "satis iznin yok: " + ", ".join(kisit))
            continue
        u["puan"] = puanla(u, t)
        kazanan.append(u)
    kazanan.sort(key=lambda u: -u["puan"])
    return kazanan, elenen, kur


# ---------------------------------------------------------------- cikti
def yaz(kazanan, elenen, kur, cfg, demo):
    cikti = KLASOR / "sonuclar"
    cikti.mkdir(exist_ok=True)
    tarih = dt.date.today().isoformat()
    ad = ("DEMO-" if demo else "") + tarih
    sade = [{k: (round(v, 2) if isinstance(v, float) else v) for k, v in u.items()} for u in kazanan]
    (cikti / f"{ad}.json").write_text(json.dumps(
        {"tarih": tarih, "demo": demo, "kur": kur, "kazananlar": sade, "elenen_sayisi": len(elenen)},
        ensure_ascii=False, indent=1))
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
    except ImportError:
        print("openpyxl yok, sadece JSON yazildi")
        return cikti / f"{ad}.json"
    wb = Workbook()
    ws = wb.active
    ws.title = "Adaylar"
    bas = ["Puan", "ASIN", "Ürün", "Marka", "Kategori", "MX satış sırası", "MX satıcı", "MX fiyat (MXN)",
           "US fiyat (USD)", "Kargo kg", "Toplam maliyet (MXN)", "Amazon ücreti (MXN)", "Net kâr (MXN)",
           "Kâr/maliyet %", "Kâr/satış %", "Satış izni", "Notlar", "MX link", "US link"]
    ws.append(bas)
    for u in kazanan:
        not_ = [n for n, v in (("ağırlık tahmini", u["agirlik_tahmini"]), ("Amazon ücreti tahmini", not u["ucret_kesin"]),
                                ("MX buybox yok", not u["mx_buybox"]), ("US satıcısı FBA değil", not u["us_fba"])) if v]
        ws.append([u["puan"], u["asin"], u["baslik"][:90], u["marka"], u["kategori"], u["sira"], u["mx_satici"],
                   round(u["mx_fiyat"], 2), round(u["us_fiyat"], 2), round(u["kargo_kg"], 2), round(u["maliyet"]),
                   round(u["amazon_ucreti"]), round(u["kar"]), round(u["roi"] * 100, 1), round(u["marj"] * 100, 1),
                   u["izin"], "; ".join(not_), f"https://www.amazon.com.mx/dp/{u['asin']}",
                   f"https://www.amazon.com/dp/{u['asin']}"])
    ws2 = wb.create_sheet("Elenenler")
    ws2.append(["ASIN", "Ürün", "Marka", "Eleme nedeni", "Arama kelimesi"])
    for u in elenen:
        ws2.append([u["asin"], u["baslik"][:90], u["marka"], u["neden"], u["kelime"]])
    ws3 = wb.create_sheet("Ayarlar")
    ws3.append(["Kullanılan kur (USD/MXN)", kur])
    for bolum in ("maliyet", "hedef"):
        for k, v in cfg[bolum].items():
            if not k.startswith("_"):
                ws3.append([f"{bolum}.{k}", v])
    for sayfa in (ws, ws2, ws3):
        for h in sayfa[1]:
            h.font = Font(bold=True, color="FFFFFF")
            h.fill = PatternFill("solid", fgColor="1F4E78")
        sayfa.freeze_panes = "A2"
        for kol in sayfa.columns:
            sayfa.column_dimensions[kol[0].column_letter].width = min(
                60, max(10, max(len(str(c.value or "")) for c in kol[:40]) + 2))
    yol = cikti / f"{ad}.xlsx"
    wb.save(yol)
    return yol


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("komut", choices=["tara", "kontrol"])
    ap.add_argument("--demo", action="store_true", help="sahte veriyle calis")
    ap.add_argument("--limit", type=int, help="sadece ilk N anahtar kelimeyi tara")
    a = ap.parse_args()
    cfg = json.loads((KLASOR / "config.json").read_text())
    env_yukle()
    api = DemoApi() if a.demo else SpApi()

    if a.komut == "kontrol":
        j = api.pazarlar()
        aktif = {p["marketplace"]["id"]: p["marketplace"]["name"] for p in j.get("payload", [])
                 if p.get("participation", {}).get("isParticipating")}
        print("Giris basarili. Aktif pazarlar:", ", ".join(aktif.values()) or "yok")
        for pid, ad in ((MX, "Meksika"), (US, "ABD")):
            print(f"  {ad}: {'TAMAM' if pid in aktif else 'YOK - bu pazarin fiyatlari cekilemeyebilir'}")
        if not a.demo and not os.environ.get("SPAPI_SELLER_ID"):
            print("  Uyari: SPAPI_SELLER_ID yok, satis izni kontrolu atlanacak")
        return

    kazanan, elenen, kur = tara(api, cfg, a.limit)
    yol = yaz(kazanan, elenen, kur, cfg, a.demo)
    print(f"\n{len(kazanan)} aday bulundu, {len(elenen)} urun elendi. Rapor: {yol}\n")
    for u in kazanan[:15]:
        print(f"  {u['puan']:5.1f}  {u['asin']}  kar {u['kar']:5.0f} MXN (%{u['oran'] * 100:3.0f})  "
              f"sira {u['sira']:>6}  {u['baslik'][:50]}")


if __name__ == "__main__":
    main()
