# Klivox: read-only look at the App Store page (what is filled in, what is missing). ACTION=listing-status
import os, time, json, jwt, requests
KID, ISS, P8 = os.environ["ASC_KEY_ID"], os.environ["ASC_ISSUER_ID"], os.environ["ASC_KEY_P8"]
API = "https://api.appstoreconnect.apple.com"
def get(path):
    now = int(time.time())
    t = jwt.encode({"iss": ISS, "iat": now, "exp": now + 1100, "aud": "appstoreconnect-v1"}, P8, algorithm="ES256", headers={"kid": KID})
    r = requests.get(API + path, headers={"Authorization": "Bearer " + t})
    if r.status_code != 200: print("!!", path, r.status_code, r.text[:300]); return {"data": []}
    return r.json()
def show(name, d):
    for x in (d["data"] if isinstance(d["data"], list) else [d["data"]] if d["data"] else []):
        a = {k: (v[:60] + "…" if isinstance(v, str) and len(v) > 60 else v) for k, v in (x.get("attributes") or {}).items()}
        print(f"{name} {x['id']}: {json.dumps(a, ensure_ascii=False)}")
app = get("/v1/apps?filter[bundleId]=com.yonatino.klivox")["data"][0]; A = app["id"]
show("app", {"data": app})
for inf in get(f"/v1/apps/{A}/appInfos")["data"]:
    show("info", {"data": inf}); I = inf["id"]
    show("  infoLoc", get(f"/v1/appInfos/{I}/appInfoLocalizations"))
    show("  category", get(f"/v1/appInfos/{I}/primaryCategory"))
    show("  category2", get(f"/v1/appInfos/{I}/secondaryCategory"))
    show("  age", get(f"/v1/appInfos/{I}/ageRatingDeclaration"))
for v in get(f"/v1/apps/{A}/appStoreVersions")["data"]:
    show("version", {"data": v}); V = v["id"]
    show("  build", get(f"/v1/appStoreVersions/{V}/build"))
    # the reviewer contact holds personal details: say only whether it exists
    rd = get(f"/v1/appStoreVersions/{V}/appStoreReviewDetail").get("data")
    ra = (rd or {}).get("attributes") or {} if isinstance(rd, dict) else {}
    print("  review contact:", {k: bool(ra.get(k)) for k in ("contactFirstName", "contactLastName", "contactPhone", "contactEmail", "notes")})
    for l in get(f"/v1/appStoreVersions/{V}/appStoreVersionLocalizations")["data"]:
        show("  loc", {"data": l})
        show("    shots", get(f"/v1/appStoreVersionLocalizations/{l['id']}/appScreenshotSets"))
show("price", get(f"/v1/apps/{A}/appPriceSchedule"))
print("manual prices", len(get(f"/v1/appPriceSchedules/{A}/manualPrices")["data"]))
show("availability", get(f"/v1/apps/{A}/appAvailabilityV2"))
