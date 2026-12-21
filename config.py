
# Search keywords (Persian used for searching only
KEYWORDS = [
    "سکه پارسیان",
    "سکه پارسیان 250 سوت",
    "سکه پارسیان 500 سوت",
    "سکه پارسیان نیم گرمی",
    "سکه پارسیان 1 گرمی",
    "سکه پارسیان یک گرمی",
    "سکه پارسیان 1.5 گرمی",
    "سکه پارسیان یک و نیم گرمی",]
COMMON_INCLUDE = ["پارسیان"]
COMMON_EXCLUDE = ["تمام سکه", "بهار آزادی", "زردیس", "کسری"]
# Brand spellings accepted in product titles
BRAND_WORDS = ["پارسیان", "parsian"]

# Words that disqualify a product (jewelry, not coins)
EXCLUDE_WORDS = ["گردنبند", "آویز", "دستبند", "پلاک", "انگشتر"]

# Shops to extract from Torob (shop names are normalized: ZWNJ -> space)
TOROB_SHOPS = {
    "SnappPay": ["اسنپ", "snapp"],
    "Digikala": ["دیجی کالا", "دیجیکالا", "digikala"],
}

# Direct Digikala API candidates (first working one is used)
DIGIKALA_SEARCH_URLS = [
    "https://api.digikala.com/v1/search/",
    "https://api.digikala.com/v2/search/",
]
# Product rules: weight in grams, price in Toman
RULES = [
    {
        "name": "Parsian-250sowt",
        "weight": 0.25,
        "weight_patterns": [r"\b250\s*سوت", r"\b0?\.25\s*گرم", r"ربع\s*گرم"],
        "min_price": 6_400_000,   # استفاده نمی‌شود
        "max_price": 6_900_000,
    },
    {
        "name": "Parsian-500sowt",
        "weight": 0.5,
        "weight_patterns": [r"\b500\s*سوت", r"\b0?\.5\s*گرم", r"نیم\s*گرم"],
        "min_price": 12_500_000,
        "max_price": 13_000_000,
    },
    {
        "name": "Parsian-1g",
        "weight": 1.0,
        "weight_patterns": [r"(?<![\d.])1\s*گرم", r"یک\s*گرم", r"1000\s*سوت"],
        "min_price": 25_000_000,
        "max_price": 25_500_000,
    },
    {
        "name": "Parsian-1.5g",
        "weight": 1.5,
        "weight_patterns": [r"\b1\.5\s*گرم", r"یک\s*و\s*نیم\s*گرم", r"1500\s*سوت"],
        "min_price": 37_300_000,
        "max_price": 37_600_000,
    },
]
WEIGHT_TOLERANCE_G = 0.001

MAX_PAGES_PER_KEYWORD = 2
REQUEST_DELAY_SEC = 4
PRICE_CHANGE_ALERT_PCT = 1.5
DISCOUNT_PCT = 3
MAX_PRICE_PER_GRAM = None
# ===== تنظیمات شرط قیمت =====
# درصد زیر میانه بازار (0.97 یعنی 3٪ زیر میانه) — همان رفتار فعلی
ALERT_RATIO = 0.97

# مقدار کسر از سقف قیمت (تومان)
PRICE_OFFSET_TOMAN = 1_000_000
# فقط برای رد کردن وزن‌هایی که اشتباه تشخیص داده شده‌اند (نسبت به میانه‌ی بازار)
SANITY_LOW_RATIO = 0.5
# "unit"  = از قیمت هر واحد کم شود
# "gram"  = از آستانه هر گرم کم شود (متناسب با وزن)
PRICE_OFFSET_MODE = "unit"
