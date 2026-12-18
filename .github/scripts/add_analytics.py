"""Put Google Analytics into the built site, or leave it out.

  python3 .github/scripts/add_analytics.py _site

The measurement ID comes from the GA_MEASUREMENT_ID environment variable (a repository
variable, so the ID is not written in the code). With an ID, each page's <!-- ga:head -->
marker becomes the gtag loader plus assets/js/ga.js, and that page's security policy also
allows Google's tag and collection hosts. Without one, the markers go and nothing is added.
Redirect pages (go/<id>/) carry no marker and stay untouched.
"""
import os
import re
import sys
from pathlib import Path

site = Path(sys.argv[1])
ga_id = os.environ.get("GA_MEASUREMENT_ID", "").strip()
MARKER = "<!-- ga:head -->"

if ga_id and not re.fullmatch(r"G-[A-Z0-9]{4,16}", ga_id):
    sys.exit("::error::GA_MEASUREMENT_ID 형식이 G-로 시작하는 측정 ID가 아닙니다.")

TAG = "https://www.googletagmanager.com"
EXTRA = {
    "script-src": [TAG],
    "img-src": ["https://*.google-analytics.com", "https://*.googletagmanager.com"],
    "connect-src": ["https://*.google-analytics.com", "https://*.analytics.google.com", "https://*.googletagmanager.com"],
}


def widen(policy):
    parts = [p.strip() for p in policy.split(";") if p.strip()]
    out = []
    for part in parts:
        name = part.split()[0]
        out.append(" ".join([part] + [h for h in EXTRA.get(name, []) if h not in part]))
    return "; ".join(out)


# page groups for GA's content group: one name per kind of page
GROUPS = {"index.html": "home", "picks.html": "picks", "criteria.html": "criteria",
          "content-guide.html": "content_guide", "404.html": "not_found"}


def group(page):
    rel = page.relative_to(site).as_posix()
    return "detail" if rel.startswith("webhard/") else GROUPS.get(rel, "other")


changed = 0
for page in site.rglob("*.html"):
    text = page.read_text(encoding="utf-8")
    if MARKER not in text:
        continue
    if ga_id:
        loader = (
            f'<script async src="{TAG}/gtag/js?id={ga_id}"></script>'
            f'<script src="https://site-url.invalid/assets/js/ga.js?v=2" data-ga-id="{ga_id}" data-ga-group="{group(page)}"></script>'
        )
        text = text.replace(MARKER, loader)
        text = re.sub(
            r'(<meta http-equiv="Content-Security-Policy" content=")([^"]*)(")',
            lambda m: m.group(1) + widen(m.group(2)) + m.group(3),
            text,
            count=1,
        )
    else:
        text = re.sub(r"[ \t]*" + re.escape(MARKER) + r"\n?", "", text)
    page.write_text(text, encoding="utf-8")
    changed += 1

left = [str(p) for p in site.rglob("*.html") if MARKER in p.read_text(encoding="utf-8")]
if left:
    sys.exit(f"::error::분석 자리표시가 남았습니다: {', '.join(left)}")
print(f"분석 코드: {'넣음' if ga_id else '없음(측정 ID 미설정)'} · 페이지 {changed}개")
