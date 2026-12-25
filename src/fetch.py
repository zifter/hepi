"""Downloads the open datasets, one tier at a time. By default only the first tier: 74 MB, enough for all text work.

  fetch.py                     tier 1, start
  fetch.py --list              all tiers and items with sizes; downloads nothing
  fetch.py text                tier 2, about 2.4 GB
  fetch.py photos              tier 3, about 14 GB
  fetch.py photos --only ID    one item of a tier
  fetch.py 3d --only ID        tier 4: always name the items you need
  fetch.py 3d --parts 2,3      single parts of HeiCuBeDa part C (5.6 to 34.7 GB each)

Files go to JOINS_DATA. Interrupted downloads resume; checksums are verified; one connection at a time.
This script never contacts the eBL site. See SOURCES.md for licences and authors."""

import argparse, hashlib, json, re, shutil, subprocess, sys, time, urllib.request
from pathlib import Path
from common import DATA

UA = "research-script"
SPARE = 5e9  # always leave this much disk space free
# id: (tier, kind, argument, folder, size in GB, what it is)
ITEMS = {
    "snapshot": ("start", "zenodo", (10018951, r"fragments\.json$"), ".", 0.074, "eBL text snapshot, 2023: texts and scholars' remarks"),
    "cdli": ("text", "cdli", None, "cdli", 0.242, "CDLI catalogue and transliterations, 2022 dump"),
    "oracc": ("text", "oracc", None, "oracc", 1.8, "ORACC projects as JSON, one archive per project"),
    "cuneiml": ("text", "zenodo", (10806319, ""), "cuneiml", 0.205, "CuneiML"),
    "tlhdig": ("text", "zenodo", (24373727, r"TLHbasis.*\.zip$"), "tlhdig", 0.079, "TLHdig 0.4: Hittite tablets, transliterated"),
    "evacun": ("text", "zenodo", (17220688, ""), "evacun", 0.015, "EvaCun Akkadian-English corpus"),
    "readings": ("photos", "zenodo", (14009952, ""), "readings", 0.22, "automatic sign readings of eBL photos, 2024"),
    "readings-filtered": ("photos", "zenodo", (17871055, ""), "readings-filtered", 0.008, "filtered automatic readings"),
    "sign-images": ("photos", "zenodo", (17949595, ""), "sign-images", 12.06, "158,946 labelled sign images (non-commercial)"),
    "ob-signs": ("photos", "zenodo", (18335468, ""), "ob-signs", 1.49, "Old Babylonian sign images"),
    "detector": ("photos", "zenodo", (17395154, r"detr-173"), "detector", 0.541, "trained sign detector, 173 classes"),
    "wedges-3d": ("3d", "zenodo", (6506560, ""), "wedges-3d", 0.32, "annotated 3D models"),
    "w3dge": ("3d", "zenodo", (20608307, ""), "w3dge", 19.8, "modern wedge impressions in 3D"),
    "heicubeda-info": ("3d", "heicubeda", r"_00_|_B_Hilprecht", "heicubeda", 0.04, "HeiCuBeDa documentation and tablet list"),
    "heicubeda-views": ("3d", "heicubeda", r"_A2_", "heicubeda", 10.64, "HeiCuBeDa side views"),
}
say = lambda *a: print(time.strftime("%H:%M:%S"), *a, flush=True)


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90).read()


def digest(path, algo):
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        while b := f.read(1 << 22):
            h.update(b)
    return h.hexdigest()


def fetch(url, path, size=None, algo=None, want=None):
    if path.exists():
        say("already here", path.name)
        return True
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    have = lambda: part.stat().st_size if part.exists() else 0
    tries = 0
    if shutil.disk_usage(path.parent).free - (size or 0) < SPARE:
        say("not enough disk space for", path.name)
        return False
    say("downloading", path.name, f"{(size or 0) / 1e9:.2f} GB" if size else "")
    while size is None or have() < size:
        before = have()
        code = subprocess.run(
            ["curl", "-fsSL", "-C", "-", "-A", UA, "--speed-limit", "5000", "--speed-time", "120", "-o", str(part), url]
        ).returncode
        if size is None and code == 0:
            break
        if code == 22:
            say("the server refused", path.name)
            return False  # an HTTP error: do not hammer the server
        tries = 0 if have() > before else tries + 1
        if tries >= 5:
            say("gave up on", path.name, "- run again to resume")
            return False
        if size is None or have() < size:
            time.sleep(20)
    if want and digest(part, algo) != want:
        part.unlink()
        say("CHECKSUM MISMATCH, removed", path.name)
        return False
    if not have():
        part.unlink(missing_ok=True)
        return False
    part.rename(path)
    say("done", path.name, "checksum verified" if want else "(the source gives no checksum)")
    return True


def zenodo(arg, folder):
    record, pattern = arg
    ok = True
    for f in json.loads(get(f"https://zenodo.org/api/records/{record}"))["files"]:
        if re.search(pattern, f["key"]):
            algo, want = f["checksum"].split(":")
            ok &= fetch(f["links"]["self"], folder / Path(f["key"]).name, f["size"], algo, want)
    return ok


def cdli(_, folder):
    ok = True
    for n in ("cdli_cat.csv", "cdliatf_unblocked.atf"):
        p = get(f"https://raw.githubusercontent.com/cdli-gh/data/master/{n}").decode()  # Git LFS pointer: holds the size and the sha256
        ok &= fetch(
            f"https://media.githubusercontent.com/media/cdli-gh/data/master/{n}",
            folder / n,
            int(re.search(r"size (\d+)", p)[1]),
            "sha256",
            re.search(r"sha256:(\w+)", p)[1],
        )
    return ok


def oracc(_, folder):
    missing = []
    for p in json.loads(
        subprocess.run(["curl", "-fsS", "-A", UA, "https://oracc.museum.upenn.edu/projects.json"], capture_output=True, check=True).stdout
    )["public"]:
        n = p.replace("/", "-") + ".zip"
        had = (folder / n).exists()
        if not fetch(f"https://oracc.museum.upenn.edu/json/{n}", folder / n):
            missing.append(p)
        time.sleep(0 if had else 5)
    say("ORACC projects without an archive:", " ".join(missing) or "none")
    return True


def heicubeda(pattern, folder):
    api = "https://heidata.uni-heidelberg.de/api/"
    ok = True
    for f in json.loads(get(api + "datasets/:persistentId/?persistentId=doi:10.11588/data/IE8CCN"))["data"]["latestVersion"]["files"]:
        d = f["dataFile"]
        if re.search(pattern, f["label"]):
            ok &= fetch(f"{api}access/datafile/{d['id']}?format=original", folder / f["label"], d["filesize"], "md5", d["md5"])
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tier", nargs="?", default="start", choices=["start", "text", "photos", "3d"])
    ap.add_argument("--only")
    ap.add_argument("--parts")
    ap.add_argument("--list", action="store_true")
    A = ap.parse_args()
    if A.list:
        for i, (tier, _, _, _, gb, what) in ITEMS.items():
            print(f"{tier:7}{i:19}{gb:7.2f} GB  {what}")
        sys.exit("3d     --parts 1..20        5.6-34.7 GB each  HeiCuBeDa part C, 3D models")
    if A.parts:
        if A.tier != "3d":
            sys.exit("--parts belongs to tier 3d")
        sys.exit(
            0 if heicubeda("_C_.*part(" + "|".join(f"{int(k):02d}" for k in A.parts.split(",")) + r")\.zip$", DATA / "heicubeda") else 1
        )
    chosen = [i for i, v in ITEMS.items() if v[0] == A.tier and A.only in (None, i)]
    if not chosen:
        sys.exit(f"no item {A.only} in tier {A.tier}; see --list")
    if A.tier == "3d" and not A.only:
        sys.exit("tier 3d is very large: name an item with --only or parts with --parts (see --list)")
    sys.exit(0 if all([globals()[ITEMS[i][1]](ITEMS[i][2], DATA / ITEMS[i][3]) for i in chosen]) else 1)
