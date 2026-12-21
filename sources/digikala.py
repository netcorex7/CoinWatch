import json
import time
import requests
import config

URL = "https://api.digikala.com/discovery/api/v2/search"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
    "Accept": "application/json",
    "Referer": "https://www.digikala.com/",
    "Origin": "https://www.digikala.com",
}


def _get(params):
    for attempt in range(3):
        try:
            r = requests.get(URL, params=params, headers=HEADERS, timeout=30)
            if r.status_code == 200:
                return r.json()
            print(f"[WARN] Digikala HTTP {r.status_code}")
            if r.status_code in (401, 403, 404):
                return None
        except (requests.RequestException, ValueError) as e:
            print(f"[WARN] Digikala error ({attempt + 1}/3): {e}")
        time.sleep(3 * (attempt + 1))
    return None


def _find_products(obj):
    """
    Products are wrapped as widgets: {"type": "product", "data": {...product...}}.
    Walk the whole JSON and collect every product's inner data dict.
    """
    found = []
    if isinstance(obj, dict):
        if obj.get("type") == "product" and isinstance(obj.get("data"), dict):
            found.append(obj["data"])
            return found
        if "id" in obj and "title_fa" in obj and "default_variant" in obj:
            found.append(obj)
            return found
        for k, v in obj.items():
            if k in ("filters", "sort_options", "quick_filters"):
                continue
            found += _find_products(v)
    elif isinstance(obj, list):
        for item in obj:
            found += _find_products(item)
    return found


def _total_pages(raw):
    try:
        for w in raw["data"]["widgets"]:
            pager = (w.get("data") or {}).get("pager") or {}
            if pager.get("total_pages"):
                return int(pager["total_pages"])
    except (KeyError, TypeError, ValueError):
        pass
    return None


def _to_offer(p):
    pid = p.get("id")
    variant = p.get("default_variant") or {}
    if isinstance(variant, list):          # out-of-stock products may have []
        variant = variant[0] if variant else {}
    price_info = variant.get("price") or {}
    price_rial = int(price_info.get("selling_price") or 0)
    seller = variant.get("seller") or {}
    status = p.get("status") or "marketable"
    return {
        "source": "Digikala",
        "store": "Digikala",
        "key": f"dk|{pid}",
        "title": p.get("title_fa") or "",
        "shop": seller.get("title") or "Digikala",
        "price": price_rial // 10,                     # Rial -> Toman
        "in_stock": price_rial > 0 and status == "marketable",
        "url": f"https://www.digikala.com/product/dkp-{pid}/",
    }


def fetch(debug=False):
    seen, offers, last_raw = set(), [], None
    for kw in config.KEYWORDS:
        page = 1
        while page <= config.MAX_PAGES_PER_KEYWORD:
            raw = _get({"q": kw, "page": page})
            if not raw:
                break
            last_raw = raw
            new = [p for p in _find_products(raw) if p.get("id") not in seen]
            if not new:
                break
            for p in new:
                seen.add(p["id"])
                offers.append(_to_offer(p))
            total = _total_pages(raw)
            if total and page >= total:
                break
            page += 1
            time.sleep(config.REQUEST_DELAY_SEC)
        time.sleep(config.REQUEST_DELAY_SEC)

    print(f"[INFO] Digikala: offers={len(offers)}")
    if debug:
        for o in offers[:40]:
            print(f"[DEBUG] DK | {o['price']:,} T | stock={o['in_stock']} | {o['shop']} | {o['title']}")
        if not offers and last_raw:
            with open("dk_last.json", "w", encoding="utf-8") as f:
                json.dump(last_raw, f, ensure_ascii=False, indent=1)
            print("[DEBUG] No products parsed. Raw response saved to dk_last.json")
    return offers
