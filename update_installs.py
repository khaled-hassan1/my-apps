"""Refreshes "installs" in apps.json from each app's public Google Play page and keeps the apps ordered by it, most
installed first. Which apps are listed is left alone."""
import json
import re
import time
import urllib.request

with open("apps.json", encoding="utf-8") as f:
    data = json.load(f)

checked = 0
exact = {}
for app in data["apps"]:
    url = "https://play.google.com/store/apps/details?id=%s&hl=en&gl=US" % app["package"]
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        page = urllib.request.urlopen(request, timeout=30).read().decode("utf-8", "replace")
    except OSError as error:
        print(app["package"], "skipped:", error)
        continue
    found = re.search(r'>([0-9.,]+[KMB]?\+)</div><div class="[^"]*">Downloads<', page)
    if found:
        checked += 1
        if found[1] != app.get("installs"):
            print(app["package"], app.get("installs"), "->", found[1])
            app["installs"] = found[1]
    number = re.search(r'\["[0-9,]+\+",\d+,(\d+),"[^"]+"\]', page)
    if number:
        exact[app["package"]] = int(number[1])
    time.sleep(1)

if data["apps"] and not checked:
    raise SystemExit("No install count could be read; Google Play's page may have changed.")
def rank(app):
    # The exact count when the page gave it, otherwise the rounded one shown in the app.
    shown = re.match(r"([0-9.,]+)([KMB]?)", app.get("installs") or "0")
    scale = {"": 1, "K": 1e3, "M": 1e6, "B": 1e9}[shown[2]] if shown else 0
    rounded = float(shown[1].replace(",", "")) * scale if shown else 0
    return exact.get(app["package"], rounded)


data["apps"].sort(key=rank, reverse=True)
with open("apps.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("checked", checked, "of", len(data["apps"]))
