"""Rebuild the portfolio statics zip from whatever statics are on the page. Run after ANY change to them.
  uv run -q --with pillow python scripts/statics_zip.py          rebuild, fix the button's count + size, copy to the vault
  uv run -q --with pillow python scripts/statics_zip.py --check  exit 1 if the zip and the page don't match
Keeps the higher-res original already in the zip when it is still the same picture."""
import html, io, os, pathlib, re, sys, zipfile
from PIL import Image, ImageChops, ImageStat
R = pathlib.Path(__file__).resolve().parents[1]
PAGE, ZIP = R / "portfolio/index.html", R / "public/portfolio/rudy-goel-static-ads.zip"
VAULT = pathlib.Path.home() / "Desktop/Second Brain/06 Me/RESUMES/Creative Strategist/Rudy Goel - Static Ads (Dec 2026).zip"
s = PAGE.read_text(encoding="utf-8")
cards = re.findall(r'<li class="static">.*?data-full="(/portfolio/[^"]+)".*?card-title">(.*?)</p>\s*<p class="card-meta">(.*?)</p>', s, re.S)
clean = lambda t: re.sub(r"\s+", " ", re.sub(r'[/:?"*<>|\\]', " ", html.unescape(re.sub("<.*?>", "", t)))).strip()
names = [f"Rudy Goel - Static Ads/{i:02d} {clean(re.split(r',| ·', m)[0])} - {clean(t)}.jpg" for i, (_, t, m) in enumerate(cards, 1)]
label = re.search(r"Download all (\d+) statics <span>ZIP, ([\d.]+) MB", s)
if "--check" in sys.argv:
    ok = ZIP.exists() and sorted(zipfile.ZipFile(ZIP).namelist()) == sorted(names) and int(label[1]) == len(cards)
    print("zip matches the page" if ok else "ZIP IS OUT OF DATE: run scripts/statics_zip.py", len(cards)); sys.exit(not ok)
small = lambda im: im.convert("RGB").resize((64, 80))
old = []
if ZIP.exists():
    with zipfile.ZipFile(ZIP) as z:
        for n in z.namelist():
            b = z.read(n); im = Image.open(io.BytesIO(b)); old.append((im.size[0], small(im), b))
kept = 0
with zipfile.ZipFile(ZIP.with_suffix(".tmp"), "w", zipfile.ZIP_DEFLATED) as z:
    for (src, _, _), n in zip(cards, names):
        im = Image.open(R / "public" / src.lstrip("/")).convert("RGB"); t = small(im)
        same = [(w, b) for w, o, b in old if w >= im.size[0] and max(ImageStat.Stat(ImageChops.difference(t, o)).mean) < 3]
        if same: data = max(same, key=lambda x: x[0])[1]; kept += 1
        else: f = io.BytesIO(); im.save(f, "JPEG", quality=88); data = f.getvalue()
        z.writestr(n, data)
os.replace(ZIP.with_suffix(".tmp"), ZIP)
mb = f"{ZIP.stat().st_size / 1e6:.1f}"
PAGE.write_text(s.replace(label[0], f"Download all {len(cards)} statics <span>ZIP, {mb} MB"), encoding="utf-8")
if VAULT.parent.exists(): VAULT.write_bytes(ZIP.read_bytes())
print(len(cards), "statics,", kept, "originals kept,", mb, "MB")
