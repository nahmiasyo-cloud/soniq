# Klivox: TestFlight status + ship latest build to the external "Students" group.
# Uses the App Store Connect API key already stored in GitHub secrets.
import os, sys, time, json, jwt, requests
KID, ISS, P8 = os.environ["ASC_KEY_ID"], os.environ["ASC_ISSUER_ID"], os.environ["ASC_KEY_P8"]
ACTION = os.environ.get("ACTION", "status")
BUNDLE = "com.yonatino.klivox"
API = "https://api.appstoreconnect.apple.com"
def tok():
    now = int(time.time())
    return jwt.encode({"iss": ISS, "iat": now, "exp": now + 1100, "aud": "appstoreconnect-v1"}, P8, algorithm="ES256", headers={"kid": KID})
def req(m, path, body=None, ok=(200, 201, 204)):
    r = requests.request(m, API + path, headers={"Authorization": "Bearer " + tok(), "Content-Type": "application/json"}, data=json.dumps(body) if body else None)
    if r.status_code not in ok:
        print(f"!! {m} {path} -> {r.status_code}: {r.text[:800]}")
        return None
    return r.json() if r.text else {}
app = req("GET", f"/v1/apps?filter[bundleId]={BUNDLE}")["data"][0]
# after a fresh upload: wait (up to 60 min) until Apple has processed build WAIT_BUILD, then ship that one
WAIT = os.environ.get("WAIT_BUILD")
if WAIT:
    for i in range(60):
        bs = req("GET", f"/v1/builds?filter[app]={app['id']}&filter[version]={WAIT}&limit=1")
        st = bs["data"][0]["attributes"]["processingState"] if bs and bs["data"] else "NOT YET UPLOADED"
        print(f"build {WAIT}: {st}", flush=True)
        if st == "VALID": break
        if st in ("FAILED", "INVALID"): sys.exit(1)
        time.sleep(60)
    else:
        sys.exit(1)
AID = app["id"]; print("App:", app["attributes"]["name"])
builds = req("GET", f"/v1/builds?filter[app]={AID}&sort=-uploadedDate&limit=8&include=preReleaseVersion")
ver = {i["id"]: i["attributes"]["version"] for i in builds.get("included", []) if i["type"] == "preReleaseVersions"}
print("\nBuilds (newest first):")
for b in builds["data"]:
    a = b["attributes"]; pv = ver.get(b["relationships"]["preReleaseVersion"]["data"]["id"], "?")
    rs = req("GET", f"/v1/betaAppReviewSubmissions?filter[build]={b['id']}")
    st = rs["data"][0]["attributes"]["betaReviewState"] if rs and rs["data"] else "not submitted"
    print(f"  {pv} ({a['version']}) uploaded {a['uploadedDate'][:16]} processing={a['processingState']} expired={a['expired']} encryption={a.get('usesNonExemptEncryption')} betaReview={st}")
groups = req("GET", f"/v1/betaGroups?filter[app]={AID}")["data"]
print("\nGroups:")
for g in groups:
    ga = g["attributes"]; n = req("GET", f"/v1/betaGroups/{g['id']}/builds?limit=50")
    nb = [x["attributes"]["version"] for x in n["data"]] if n else "?"
    print(f"  {ga['name']} internal={ga['isInternalGroup']} link={ga.get('publicLink')} linkOn={ga.get('publicLinkEnabled')} builds={nb}")
# how many testers, by state. Counts only: the run log can be read by others, so no names or addresses
from collections import Counter
print("\nTesters:")
for g in groups:
    c, path = Counter(), f"/v1/betaTesters?filter[betaGroups]={g['id']}&limit=200"
    while path:
        d = req("GET", path)
        if not d: break
        c.update((x["attributes"].get("state") or x["attributes"].get("inviteType") or "?") for x in d["data"])
        nx = d.get("links", {}).get("next"); path = nx.replace(API, "") if nx else None
    print(f"  {g['attributes']['name']}: {sum(c.values())} {dict(c)}")
if ACTION != "ship":
    sys.exit(0)
stu = next((g for g in groups if g["attributes"]["name"] == "Students"), None)
latest = next((b for b in builds["data"] if b["attributes"]["processingState"] == "VALID" and not b["attributes"]["expired"]), None)
if not stu or not latest:
    print("!! missing Students group or valid build"); sys.exit(1)
bid = latest["id"]; print("\nShipping build", latest["attributes"]["version"], "to Students")
if latest["attributes"].get("usesNonExemptEncryption") is None:
    req("PATCH", f"/v1/builds/{bid}", {"data": {"type": "builds", "id": bid, "attributes": {"usesNonExemptEncryption": False}}})
loc = req("GET", f"/v1/builds/{bid}/betaBuildLocalizations")
txt = "Klivox: tuner, metronome, fretboard map, ear training, jam tracks, drums, beats and singing. Try everything and send feedback from the TestFlight app."
if loc is not None and not loc["data"]:
    req("POST", "/v1/betaBuildLocalizations", {"data": {"type": "betaBuildLocalizations", "attributes": {"locale": "en-US", "whatsNew": txt}, "relationships": {"build": {"data": {"type": "builds", "id": bid}}}}})
req("POST", f"/v1/betaGroups/{stu['id']}/relationships/builds", {"data": [{"type": "builds", "id": bid}]})
rs = req("GET", f"/v1/betaAppReviewSubmissions?filter[build]={bid}")
if rs and not rs["data"]:
    r = req("POST", "/v1/betaAppReviewSubmissions", {"data": {"type": "betaAppReviewSubmissions", "relationships": {"build": {"data": {"type": "builds", "id": bid}}}}})
    print("Submitted for beta review:", r["data"]["attributes"]["betaReviewState"] if r else "FAILED")
else:
    print("Beta review state:", rs["data"][0]["attributes"]["betaReviewState"] if rs else "?")
if not stu["attributes"].get("publicLinkEnabled"):
    req("PATCH", f"/v1/betaGroups/{stu['id']}", {"data": {"type": "betaGroups", "id": stu["id"], "attributes": {"publicLinkEnabled": True}}})
print("Public link:", stu["attributes"].get("publicLink"))
