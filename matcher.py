import re
import statistics
import config

FA = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
BRAND = getattr(config, "BRAND_KEYWORD", "پارسیان")
OFFSET = getattr(config, "PRICE_OFFSET_TOMAN", 0)          # کسر از max_price
TOL = getattr(config, "WEIGHT_TOLERANCE_G", 0.001)
SANITY_LOW = getattr(config, "SANITY_LOW_RATIO", 0.5)
SANITY_HIGH = getattr(config, "SANITY_HIGH_RATIO", 1.4)
RULES = [r for r in config.RULES if r.get("weight")]
SOWT = {50, 100, 150, 200, 250, 300, 350, 400, 500, 600, 750, 800, 1000, 1200, 1500, 2000}


def norm(t):
    return (t or "").translate(FA).replace("\u200c", " ")


def parse_pack(t):
    m = re.search(r"(?:بسته|مجموعه)\s*(\d+)\s*عدد", t) or re.search(r"(\d+)\s*عددی", t)
    n = int(m.group(1)) if m else 1
    return n if 1 <= n <= 50 else 1


def parse_weight(t):
    """Weight of ONE coin in grams, or None."""

    # Numeric weight: 0.25 gram, 1.5 gr, etc.
    m = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:گرم(?:ی)?|[gG](?![a-zA-Z]))",
        t
    )
    if m:
        return float(m.group(1))

    # Persian word-based weights.
    if re.search(r"یک\s*و\s*نیم\s*گرم(?:ی)?", t):
        return 1.5

    if re.search(r"نیم\s*گرم(?:ی)?", t):
        return 0.5

    if re.search(r"یک\s*گرم(?:ی)?", t):
        return 1.0

    # Weight expressed in sowt.
    m = re.search(r"(\d+)\s*سوت", t)
    if m:
        return int(m.group(1)) / 1000

    # Decimal weights without an explicit unit.
    for d in re.findall(r"(\d+\.\d+)", t):
        if 0 < float(d) < 10:
            return float(d)

    # Common sowt values without the word "سوت".
    ints = [
        int(x)
        for x in re.findall(r"(?<![\d.])(\d{2,4})(?![\d.])", t)
    ]
    cands = [x for x in ints if x in SOWT]
    return cands[-1] / 1000 if cands else None


def find_rule(w):
    for r in RULES:
        if abs(r["weight"] - w) <= TOL:
            return r
    return None


def rule_cap(r):
    """Maximum acceptable price for ONE coin (inclusive)."""
    return max(r["max_price"] - OFFSET, 0)


def match_all(offers, debug=False):
    parsed = []
    for o in offers:
        t = norm(o.get("title"))
        if BRAND not in t or not o.get("price"):
            continue
        w = parse_weight(t)
        if not w:
            if debug:
                print(f"[SKIP no-weight] {o['title'][:60]}")
            continue
        pack = parse_pack(t)
        unit = o["price"] // pack
        parsed.append((o, w, pack, unit, unit / w))

    if not parsed:
        return []

    ref = statistics.median(p[4] for p in parsed)
    caps = " | ".join(f"{r['name']}: <= {rule_cap(r):,}" for r in RULES)
    print(f"[INFO] Market median: {ref:,.0f} T/g (info only) | offset: -{OFFSET:,} T")
    print(f"[INFO] Caps: {caps}")

    result = []
    for o, w, pack, unit, ppg in parsed:
        rule = find_rule(w)
        if not rule:
            if debug:
                print(f"[SKIP no-rule] {w}g | {o['title'][:55]}")
            continue
        floor = max(rule["min_price"] - OFFSET, 0)
        cap = rule_cap(rule)

        o.update(
            rule=rule["name"],
            weight=w,
            pack=pack,
            unit_price=unit,
            ppg=ppg,
            in_range=floor <= unit <= cap,
            range_text=f"{floor:,} - {cap:,} Toman",
        )
        o.setdefault("key", o.get("url") or o["title"])
        result.append(o)
    return result


def match_rule(o):
    """Backward compatibility."""
    return bool(match_all([o]))
