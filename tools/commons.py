import json, sys, urllib.parse, urllib.request, urllib.error, re
UA = {"User-Agent": "ReversVideoBot/1.0 (educational short videos)"}
OK = re.compile(r"^(Public domain|CC0|PDM)", re.I)
def search(q, n=12, minw=1000):
    url = ("https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6"
           f"&gsrlimit={n}&gsrsearch={urllib.parse.quote(q)}&prop=imageinfo&iiprop=url|size|extmetadata"
           "&iiurlwidth=2400&iiextmetadatafilter=LicenseShortName|Artist")
    import time
    for k in range(5):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30)); break
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(8 * (k + 1))
    else:
        return []
    time.sleep(3)
    out = []
    for p in (d.get("query", {}).get("pages", {}) or {}).values():
        ii = p["imageinfo"][0]; m = ii.get("extmetadata", {})
        lic = m.get("LicenseShortName", {}).get("value", "")
        art = re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "")).strip()
        if ii["width"] >= minw and OK.match(lic) and "SA" not in lic and p["title"].lower().endswith((".jpg", ".jpeg", ".png")):
            out.append((p["title"], ii["width"], ii["height"], lic, art[:40], ii.get("thumburl") or ii["url"]))
    return out
if __name__ == "__main__":
    for q in sys.argv[1:]:
        print("==", q)
        for r in search(q):
            print(" |".join(str(x) for x in r[:5]), "\n   ", r[5])
