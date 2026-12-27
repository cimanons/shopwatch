import json, os, urllib.request

def get_shop():
    req = urllib.request.Request("https://fortnite-api.com/v2/shop", headers={"User-Agent": "shop-watch"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["data"]["entries"]

def names(e):
    out = [(e.get("bundle") or {}).get("name")]
    for k in ("brItems", "tracks", "instruments", "cars", "legoKits"):
        out += [i.get("name") or i.get("title") for i in e.get(k) or []]
    return [n for n in out if n]

wanted = [w.strip().lower() for w in json.load(open("wishlist.json", encoding="utf-8")) if w.strip()]
found = {}
for e in get_shop():
    for n in names(e):
        if any(w in n.lower() for w in wanted):
            found[n] = min(e["finalPrice"], found.get(n, e["finalPrice"]))

# A price is for the cheapest offer that contains the item (it may be a bundle)
msg = "\n".join(f"{n}: {p} V-Bucks offer" for n, p in sorted(found.items()))
if not msg and os.getenv("TEST") == "true":
    msg = "Test: notifications work. Nothing from your wishlist is in the shop today."
print(msg or "No matches today.")
if msg:
    urllib.request.urlopen(urllib.request.Request(
        "https://ntfy.sh/" + os.environ["NTFY_TOPIC"], data=msg.encode(),
        headers={"Title": "Fortnite Item Shop"}), timeout=30)
