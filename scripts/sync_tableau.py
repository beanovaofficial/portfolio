"""Sync the Dashboards section with the Tableau Public profile.

Reads every visible workbook on the profile, downloads a preview image for
new ones, and rewrites the DASHBOARDS list in index.html between the
DASHBOARDS:start and DASHBOARDS:end markers. Runs daily from
.github/workflows/sync-tableau.yml; it can also be run by hand:

    python scripts/sync_tableau.py

Titles and topics written in scripts/tableau-meta.json win over Tableau's.
To keep a workbook off the site, hide it on the Tableau Public profile.
"""
import io
import json
import pathlib
import sys
import urllib.parse
import urllib.request

PROFILE = "rahmat.dipo.setyadin2576"
ROOT = pathlib.Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
META = ROOT / "scripts" / "tableau-meta.json"
THUMBS = ROOT / "assets" / "tableau"
START, END = "/* DASHBOARDS:start */", "/* DASHBOARDS:end */"
UA = {"User-Agent": "portfolio-sync"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def workbooks():
    out, start = [], 0
    while True:
        q = urllib.parse.urlencode({"profileName": PROFILE, "start": start, "count": 50, "visibility": "NON_HIDDEN"})
        page = json.loads(get(f"https://public.tableau.com/public/apis/workbooks?{q}"))
        items = page.get("contents") or []
        out += items
        if len(items) < 50:
            return out
        start += 50


def preview(wb, sheet):
    """Save assets/tableau/<wb>.webp; return the viz size, or None if Tableau has no image."""
    from PIL import Image
    url = f"https://public.tableau.com/views/{urllib.parse.quote(wb)}/{urllib.parse.quote(sheet)}.png?:showVizHome=no"
    try:
        im = Image.open(io.BytesIO(get(url)))
    except Exception as e:  # missing image or not a picture
        print(f"  no preview for {wb}: {e}")
        return None
    size = im.size
    im = im.convert("RGB")
    if im.width > 1200:
        im = im.resize((1200, round(im.height * 1200 / im.width)))
    im.save(THUMBS / f"{wb}.webp", "WEBP", quality=80, method=6)
    return size


def js(s):
    return json.dumps(s, ensure_ascii=False)


def main():
    meta = json.loads(META.read_text(encoding="utf-8"))
    books = workbooks()
    if not books:
        sys.exit("Tableau returned no workbooks; leaving the site as it is.")
    lines = []
    for b in books:
        wb = b["workbookRepoUrl"]
        sheet = b["defaultViewRepoUrl"].split("/sheets/", 1)[1]
        m = meta.setdefault(wb, {})
        has_img = (THUMBS / f"{wb}.webp").exists()
        if not has_img or "w" not in m:
            size = preview(wb, sheet)
            if size:
                m["w"], m["h"] = size
                has_img = True
        title = m.get("t") or (b["title"].title() if b["title"].isupper() else b["title"])
        parts = [f"t:{js(title)}", f"wb:{js(wb)}", f"sheet:{js(sheet)}", f"w:{m.get('w', 1000)}", f"h:{m.get('h', 800)}"]
        if m.get("topic"):
            parts.append(f"topic:[{js(m['topic'][0])},{js(m['topic'][1])}]")
        if not has_img:
            parts.append("noimg:1")
        lines.append("  {" + ", ".join(parts) + "}")
    block = f"{START}\nconst DASHBOARDS = [\n" + ",\n".join(lines) + f"\n];\n{END}"
    html = INDEX.read_text(encoding="utf-8")
    a, z = html.index(START), html.index(END) + len(END)
    new = html[:a] + block + html[z:]
    META.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if new != html:
        INDEX.write_text(new, encoding="utf-8")
        print(f"Updated: {len(lines)} dashboards.")
    else:
        print(f"No change: {len(lines)} dashboards.")


if __name__ == "__main__":
    main()
