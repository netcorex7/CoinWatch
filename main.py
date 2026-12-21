import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import config
from sources import digikala
from matcher import match_all
from storage import diff_and_save
from notifications.manager import send_notification

BASE_DIR = Path(__file__).resolve().parent
os.chdir(BASE_DIR)  # make relative paths (DB, state) independent of cron's cwd

ORDER = {"BACK_IN_STOCK": 0, "PRICE_CHANGE": 1, "OUT_OF_STOCK": 2}
DEBUG = "--debug" in sys.argv
DB_PATH = BASE_DIR / "coinwatch.db"
ALERTED_PATH = BASE_DIR / "alerted.json"


# ---------- alerted-offers state ----------
def load_alerted():
    try:
        return set(json.loads(ALERTED_PATH.read_text(encoding="utf-8")))
    except (FileNotFoundError, ValueError):
        return set()


def save_alerted(keys):
    tmp = ALERTED_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(sorted(keys), ensure_ascii=False), encoding="utf-8")
    tmp.replace(ALERTED_PATH)  # atomic write


# ---------- formatting ----------
def fmt_offer(o, tag=""):
    flag = "IN RANGE" if o["in_range"] else "OUT OF RANGE"
    stock = "In stock" if o["in_stock"] else "Out of stock"
    pack = ""
    if o.get("pack", 1) > 1:
        pack = f" (pack of {o['pack']}, total {o['price']:,})"
    return (f"{tag}{o['rule']} | {o['shop']}\n"
            f"{o['title']}\n"
            f"Unit price: {o['unit_price']:,} Toman{pack} [{flag}] | Target: {o['range_text']}\n"
            f"Status: {stock}\nLink: {o['url']}\n")


def was_in_range(o, old_total):
    """Check whether the previous total price was inside the current rule's range."""
    if not old_total:
        return False
    try:
        lo, hi = (int(x.replace(",", ""))
                  for x in o["range_text"].split(" Toman")[0].split(" - "))
    except (ValueError, KeyError):
        return False
    return lo <= old_total // o.get("pack", 1) <= hi


def is_relevant(ev, o, old):
    if ev == "OUT_OF_STOCK":
        return True
    if ev == "BACK_IN_STOCK":
        return o["in_range"]
    if ev == "PRICE_CHANGE":
        return o["in_range"] or was_in_range(o, old)
    return False  # NEW is shown as a tag in the in-range list


def print_match_details(matched):
    print("\n=== MATCH DETAILS ===")
    for o in sorted(matched, key=lambda o: o["unit_price"]):
        flag = "OK " if o["in_range"] else "OUT"
        print(f"[{flag}] {o['rule']:<16} | {o['unit_price']:>12,} | "
              f"pack={o.get('pack', 1):<2} | {o['title'][:60]}")
    print()


# ---------- main ----------
def main():
    started = datetime.now().strftime("%Y-%m-%d %H:%M")
    t0 = time.time()
    first_run = not os.path.exists(DB_PATH)

    print("[INFO] Fetching from Digikala... (this may take a minute)")
    offers = digikala.fetch(debug=DEBUG)
    print(f"[INFO] Fetch finished in {time.time() - t0:.0f}s")

    if not offers:
        msg = f"CoinWatch {started}\n[ERROR] No data from Digikala."
        print(msg)
        send_notification(msg)
        return

    matched = match_all(offers, debug=DEBUG)
    events = diff_and_save(matched, config.PRICE_CHANGE_ALERT_PCT)

    if DEBUG:
        print_match_details(matched)

    changes = [e for e in events if is_relevant(*e)]
    in_range = sorted(
        [o for o in matched if o["in_range"] and o["in_stock"]],
        key=lambda o: (o["rule"], o["unit_price"]),
    )

    # which in-range offers are new since the last successful alert
    current_keys = {str(o["key"]) for o in in_range}
    prev_alerted = load_alerted()

    if first_run:
        save_alerted(current_keys)          # baseline: no alerts on first run
        prev_alerted = current_keys
        print(f"[INFO] First run: baseline saved ({len(matched)} offers). No alerts sent.")
        if not DEBUG:
            return

    entered = current_keys - prev_alerted   # newly in range (incl. threshold shift)
    should_send = bool(changes or entered)

    if not should_send and not DEBUG:
        if prev_alerted != current_keys:    # drop offers that left the range
            save_alerted(current_keys)
        print("[INFO] Nothing new. No message sent.")
        return

    header = (f"CoinWatch report {started}\n"
              f"Scanned: {len(offers)} | Parsian: {len(matched)} | "
              f"In range: {len(in_range)} | New in range: {len(entered)} | "
              f"Changes: {len(changes)}\n\n")

    lines = []
    if in_range:
        lines.append("=== IN-RANGE OFFERS ===\n")
        lines += [fmt_offer(o, "[NEW] " if str(o["key"]) in entered else "")
                  for o in in_range]
    if changes:
        lines.append("=== CHANGES SINCE LAST CHECK ===\n")
        for ev, o, old in sorted(changes, key=lambda e: ORDER.get(e[0], 9)):
            extra = ""
            if old:
                extra = f"Previous unit price: {old // o.get('pack', 1):,} Toman\n"
            lines.append(f"[{ev}] " + fmt_offer(o) + extra)
    if not lines:
        lines.append("No in-range offers and no changes.")

    report_text = header + "\n".join(lines)
    print(report_text)

    sent = False
    if should_send:
        sent = send_notification(report_text)
        if sent:
            print(f"[INFO] Notification: report sent (new in range={len(entered)})")
        else:
            print("[WARN] Notification: report NOT sent; will retry next run")
    else:
        print("[INFO] Notification: nothing new, not sent")

    # add new keys only after a successful send; always drop keys that left the range
    keep = current_keys if sent else (prev_alerted & current_keys)
    if keep != prev_alerted:
        save_alerted(keep)

    print(f"[OK] Done in {time.time() - t0:.0f}s: "
          f"in_range={len(in_range)}, new_in_range={len(entered)}, "
          f"changes={len(changes)}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[INFO] Stopped by user (Ctrl+C).")
        sys.exit(130)
