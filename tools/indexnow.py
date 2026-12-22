"""새 글·고친 글을 네이버와 Bing에 알린다(IndexNow). 게시(병합)하고 실사이트에서 열리는 걸 확인한 뒤 돌린다.
    python tools/indexnow.py            # sitemap.xml 전체
    python tools/indexnow.py /helper-fee/ /cost/   # 몇 쪽만
같은 주소를 날마다 되풀이해 보내지 않는다. 바뀐 쪽만 보낸다.
"""
import json, pathlib, re, sys, urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
HOST = "sdmcheck.kr"
KEY = next(p.stem for p in ROOT.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", p.stem))
ENDPOINTS = ["https://searchadvisor.naver.com/indexnow", "https://api.indexnow.org/indexnow"]

if sys.argv[1:]:
    urls = [f"https://{HOST}{p}" for p in sys.argv[1:]]
else:
    urls = re.findall(r"<loc>(.*?)</loc>", (ROOT / "sitemap.xml").read_text(encoding="utf-8"))
urls = [urllib.parse.quote(u, safe=":/%") for u in urls]
body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": urls}).encode()
for ep in ENDPOINTS:
    req = urllib.request.Request(ep, data=body, headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            print(ep, r.status, len(urls), "개")
    except urllib.error.HTTPError as e:
        print(ep, e.code, e.read()[:200])
