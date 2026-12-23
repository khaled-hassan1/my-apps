"""Refreshes "installs" in apps.json from each app's public Google Play page. Which apps are listed is left alone."""
import json
import re
import time
import urllib.request

with open("apps.json", encoding="utf-8") as f:
    data = json.load(f)

checked = 0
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
    time.sleep(1)

if data["apps"] and not checked:
    raise SystemExit("No install count could be read; Google Play's page may have changed.")
with open("apps.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("checked", checked, "of", len(data["apps"]))
