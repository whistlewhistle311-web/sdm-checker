"""샵별 가격 페이지 만들기: shops.json → s/<구분>/<이름>/index.html, s/index.html, sitemap.xml
원칙(소비자원 자료 조건, 2026-10-08): 원문 그대로, 공개일·원문 링크, 구성 다르면 같은 줄 비교 안 함, 최신 정보는 참가격 안내.
대행사끼리 계산한 차이·순위·"가장 싼 곳"은 만들지 않는다.
    python tools/build_shop_pages.py
"""
import datetime, html, json, pathlib, re, shutil

ROOT = pathlib.Path(__file__).resolve().parents[1]
D = json.loads((ROOT / "shops.json").read_text(encoding="utf-8"))
A = {a["n"]: a for a in D["a"]}
TODAY = datetime.date.today()
CAT = {"studio": "스튜디오", "dress": "드레스", "makeup": "메이크업"}
SITE = "https://sdmcheck.kr"
e = html.escape


def slug(n):
    return re.sub(r"[^0-9A-Za-z가-힣]+", "-", n).strip("-").lower()


def josa(n):
    """이름 뒤 '이/가': 마지막 글자에 받침이 있으면 '이'."""
    n = re.sub(r"\s*\([^)]*\)\s*$", "", n).strip()  # 끝 괄호(옛 이름)는 읽지 않으니 빼고 본다
    c = n[-1:]
    if "가" <= c <= "힣":
        return "이" if (ord(c) - 0xAC00) % 28 else "가"
    return "이" if c.isdigit() or c.isalpha() and c.lower() in "lmnr" else "가"


def url(x):
    return f"/s/{x['c']}/{slug(x['n'])}/"


def old(p):
    try:
        return (TODAY - datetime.date.fromisoformat(p)).days > 180
    except ValueError:
        return False


CSS = """:root{--bg:#FAF4F7;--paper:#FFFFFF;--ink:#1E2032;--muted:#5E5C72;--line:#F0DCE6;--accent:#8C2B50;--accent-soft:#FADCE8;--accent-ink:#FFFFFF;--warn:#9A5E06;--warn-soft:#FBF0DD;--band:#F5E3EC;--r:20px}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#17141A;--paper:#211C24;--ink:#F1ECF2;--muted:#B3A9B8;--line:#3A3040;--accent:#E68DB1;--accent-soft:#3A2431;--accent-ink:#1A0F15;--warn:#E9B556;--warn-soft:#352915;--band:#2C2430;color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-family:"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",system-ui,sans-serif;font-size:15.5px;line-height:1.6;letter-spacing:-.01em;word-break:keep-all;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}
a{color:var(--accent)}.wrap{max-width:760px;margin:0 auto;padding:20px 16px 64px;display:grid;gap:20px}
.top{display:flex;justify-content:space-between;align-items:center}.logo{font-weight:800;font-size:20px;color:var(--accent);text-decoration:none}
.pill{background:var(--accent-soft);color:var(--ink);border-radius:999px;padding:8px 14px;font-weight:700;font-size:14px;text-decoration:none}
.crumb{font-size:13px;color:var(--muted)}.crumb a{color:var(--muted)}
.band{background:var(--band);border-radius:28px;padding:24px 20px;display:grid;gap:10px}
.eyebrow{font-size:13px;font-weight:700;color:var(--muted)}h1{margin:0;font-size:clamp(26px,6vw,36px);line-height:1.25;font-weight:800;letter-spacing:-.03em}
h2{margin:0;font-size:19px;font-weight:800}.lead{margin:0;color:var(--ink)}
.card{background:var(--paper);border-radius:var(--r);padding:8px 20px}
.row{padding:16px 0;border-bottom:1px solid var(--line);display:grid;gap:4px}.row:last-child{border-bottom:0}
.rt{display:flex;justify-content:space-between;gap:12px;align-items:baseline}.rt b{font-size:15.5px}.rt span{font-size:13px;color:var(--muted);white-space:nowrap}
.pr{font-weight:700;white-space:pre-line}.alias{font-size:13px;color:var(--muted)}.src{font-size:13px}
.old{font-size:12px;font-weight:700;color:var(--warn);background:var(--warn-soft);border-radius:999px;padding:1px 8px;margin-left:6px}
.note{background:var(--warn-soft);color:var(--warn);border-radius:16px;padding:12px 16px;font-size:14px}
.cta{display:grid;gap:10px}.btn{display:block;text-align:center;background:var(--accent);color:var(--accent-ink);border-radius:999px;padding:14px 18px;font-weight:800;text-decoration:none}
.btn.sub{background:var(--accent-soft);color:var(--ink)}
.ask{background:var(--paper);border:2px solid var(--accent);border-radius:var(--r);padding:16px 18px;display:grid;gap:8px}.ask p{margin:0}.ask .t{font-weight:800;font-size:16.5px}.ask small{color:var(--muted);font-size:13px}
.ask .next{font-size:14px;margin-top:6px}
.msg{background:var(--paper);border-radius:var(--r);padding:18px 20px;display:grid;gap:14px;scroll-margin-top:12px}.msg p{margin:0}
.msg fieldset{border:0;padding:0;margin:0;min-width:0}.msg legend,.msg label.l{font-size:14px;font-weight:700;padding:0;margin-bottom:6px;display:block}
.opts{display:flex;flex-wrap:wrap;gap:8px}.opts label{position:relative;display:flex;align-items:center;min-height:44px;padding:0 16px;border:1px solid var(--muted);border-radius:999px;font-size:14.5px;cursor:pointer}
.opts input{position:absolute;opacity:0;inset:0;width:100%;height:100%;margin:0;cursor:pointer}.opts label:has(input:checked){background:var(--accent-soft);border-color:var(--accent);font-weight:700}
.opts label:has(input:focus-visible),.msg select:focus-visible,.msg textarea:focus-visible,.msg button:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.msg select{width:100%;max-width:260px;min-height:44px;padding:0 12px;font:inherit;font-size:16px;color:var(--ink);background:var(--paper);border:1px solid var(--muted);border-radius:12px}
.msg textarea{display:block;width:100%;font:inherit;font-size:16px;line-height:1.6;color:var(--ink);background:var(--bg);border:1px solid var(--line);border-radius:14px;padding:14px;resize:vertical;field-sizing:content;min-height:300px}
.msg button{font:inherit;font-weight:800;border:0;cursor:pointer;width:100%}.msg small{color:var(--muted);font-size:13px}
.done{scroll-margin-bottom:12px;background:var(--accent-soft);border-radius:16px;padding:14px 16px;display:grid;gap:10px}[hidden]{display:none!important}
.rel{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:10px}.rel a{background:var(--paper);border-radius:16px;padding:12px 14px;text-decoration:none;color:var(--ink);display:grid}.rel small{color:var(--muted)}
footer{font-size:12.5px;color:var(--muted);display:grid;gap:6px}"""

HEAD = """<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{canon}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{canon}"><meta property="og:image" content="https://sdmcheck.kr/og-v2.png"><meta property="og:type" content="website"><meta property="og:locale" content="ko_KR">
<link rel="icon" href="/icon.png"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700;800&display=swap">
<style>{css}</style>{ld}
<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "{cf}", "spa": true}}'></script>
</head><body><div class="wrap">
<div class="top"><a class="logo" href="/">스드메체크</a><a class="pill" href="/s/">샵별 가격</a></div>"""

FOOT = """<footer><p>출처: 한국소비자원 참가격 '결혼서비스 중요정보 공개'에 각 결혼준비대행 업체가 낸 자료예요. 가격은 원문을 고치지 않고 옮겼고, 업체가 자료를 고치면 달라질 수 있어요. 성수기·요일·시간대·구성에 따라 실제 계약 금액은 다를 수 있으니 최신 정보는 <a href="https://www.price.go.kr/" rel="noopener">참가격</a>에서 확인하세요.</p>
<p>스드메체크는 특정 웨딩 업체나 대행사와 관계가 없고, 이 페이지는 광고가 아니에요. 자료 기준일 {today}.</p>
<p><a href="/next/">계약 뒤 준비: 혼수 체크리스트·신혼집 이사·신혼여행</a> (제휴 광고가 있는 페이지)</p></footer></div></body></html>"""


def cf_token():
    m = re.search(r'data-cf-beacon=\'\{"token": "([^"]+)"', (ROOT / "index.html").read_text(encoding="utf-8"))
    return m.group(1) if m else ""


CF = cf_token()


def data_date():
    """자료 기준일 = compare.html 원문 자료를 모은 날(built). 페이지를 다시 만든 날이 아니다."""
    m = re.search(r'"built":\s*"([0-9-]+)"', (ROOT / "compare.html").read_text(encoding="utf-8"))
    return m.group(1) if m else TODAY.isoformat()


ASOF = data_date()


FEE = {"studio": "사진 원본, 수정본 추가, 작가 지정비", "dress": "피팅비, 헬퍼비, 드레스 지정비", "makeup": "얼리스타트비, 담당자 지정비"}
HAS = {"studio": "촬영 시간, 의상 벌수, 앨범, 보정본 수가 어떻게 들어 있나요?",
       "dress": "드레스는 몇 벌이고, 고르는 드레스에 따라 금액이 달라지나요?",
       "makeup": "담당자 직급별(실장, 부원장, 원장) 금액은 각각 얼마인가요? 헤어도 들어 있나요?"}


def ask_text(x, scope, times):
    """대행사나 샵에 보낼 문의 글. scope: all(스드메) / dm(드레스+메이크업) / one(이 샵만). 첫 줄 뒤 예식 시기는 화면에서 바꾼다."""
    c = x["c"]
    what = {"all": "스드메 전체", "dm": "드레스+메이크업", "one": CAT[c] + "만"}[scope]
    if scope != "all" and c != "studio":
        what += f" ({times.replace('본식만', '본식 1회')})"
    has = {"all": "촬영 시간과 앨범, 드레스 벌수, 메이크업 횟수와 담당자 직급이 어떻게 들어 있나요?",
           "dm": "드레스 벌수, 메이크업 횟수와 담당자 직급이 어떻게 들어 있나요?", "one": HAS[c]}[scope]
    fee = {"all": "사진 원본, 드레스 피팅비, 헬퍼비, 메이크업 얼리스타트비", "dm": "드레스 피팅비, 헬퍼비, 메이크업 얼리스타트비", "one": FEE[c]}[scope]
    return f"""안녕하세요. 견적 문의드려요.
- 예식: 날짜 미정
- 원하는 곳: {x["n"]} ({CAT[c]})
- 알아보는 것: {what}

아래 내용을 글로 답해 주시면 감사하겠습니다.
1. 총액은 얼마이고, 부가세가 들어간 금액인가요?
2. {has}
3. {fee}는 총액에 들어 있나요? 따로 낸다면 각각 얼마이고 누구에게 내나요? 계약서에도 적어 주실 수 있나요?
4. 계약금과 잔금은 얼마이고 언제 내나요? 취소하면 얼마를 돌려받고, 날짜를 바꾸면 돈을 더 내나요?
5. 참가격에 공개한 가격이 있다면 지금도 같은 금액인가요? 이번 견적은 언제까지 유효한가요?"""


ASK_JS = """<script>
(()=>{const T=JSON.parse(document.getElementById("askT").textContent),f=document.getElementById("askF"),t=document.getElementById("askText"),w=document.getElementById("askWhen"),g=document.getElementById("askWhere"),n=document.getElementById("askTimes"),d=document.getElementById("askDone"),m=document.getElementById("askMsg"),S=document.querySelector("link[rel=canonical]").href;
const now=new Date();for(let i=0;i<24;i++){const a=new Date(now.getFullYear(),now.getMonth()+i,1),v=a.getFullYear()+"년 "+(a.getMonth()+1)+"월";w.add(new Option(v,v));}
const val=k=>(f.querySelector("input[name="+k+"]:checked")||{}).value;
function draw(){const s=val("scope");if(n)n.hidden=s==="all";t.value=T[s+(n&&s!=="all"?"-"+val("times"):"")].replace("날짜 미정",[w.value||"날짜 미정",g.value].filter(Boolean).join(", ")).replace("1. ",w.value?"1. 이 예식 일정에 맞춰 예약할 수 있나요? ":"1. ");document.getElementById("askNext").textContent=s==="all"?"답이 오면 이 페이지 맨 위에서 총액을 넣어 보세요. 실제 계약 금액 중 어디쯤인지 나와요.":"답이 오면 위 대행사별 가격에서 구성이 같은 줄을 찾아 비교해 보세요.";d.hidden=m.hidden=true;}
f.addEventListener("change",draw);draw();
async function copy(x,el){try{await navigator.clipboard.writeText(x);return true;}catch(e){if(!el)return false;el.focus({preventScroll:true});el.select();try{return document.execCommand("copy");}catch(e){return false;}}}
let sent=false;
document.getElementById("askCopy").addEventListener("click",async()=>{const ok=await copy(t.value,t);d.hidden=!ok;m.hidden=false;
m.textContent=ok?"복사했어요. "+(val("scope")==="one"?"샵이나 대행사":"대행사")+" 대화창에 붙여 넣고 보내세요.":"자동 복사가 안 됐어요. 글을 선택해 뒀으니 '복사'를 눌러 주세요(PC는 Ctrl+C). 선택이 풀렸으면 글을 길게 눌러 전체 선택하세요.";
(ok?d:m).scrollIntoView({block:"nearest"});
if(ok&&!sent){sent=true;try{history.pushState({},"","/ask-copied/#"+location.pathname);}catch(e){}}});
document.getElementById("askSave").addEventListener("click",async()=>{const s=document.getElementById("askSaveMsg");
if(navigator.share){try{await navigator.share({title:document.title,url:S});return;}catch(e){if(e.name==="AbortError")return;}}
s.textContent=await copy(S)?"주소를 복사했어요. 나와의 채팅에 붙여 넣어 두세요.":"주소: "+S;d.scrollIntoView({block:"nearest"});});
document.getElementById("askGo").addEventListener("click",e=>{e.preventDefault();document.getElementById("ask").scrollIntoView({behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"auto":"smooth"});document.getElementById("askH").focus({preventScroll:true});});
})();
</script>"""


def ask_box(x):
    c = x["c"]
    T = {"all": ask_text(x, "all", "")}
    for s in ("one",) if c == "studio" else ("dm", "one"):
        for k in ("",) if c == "studio" else ("본식+촬영", "본식만"):
            T[s + ("-" + k if k else "")] = ask_text(x, s, k)
    radio = lambda name, items: "".join(f'<label><input type="radio" name="{name}" value="{v}"{" checked" if i == 0 else ""}>{t}</label>' for i, (v, t) in enumerate(items))
    scope = [("all", "스드메 전체")] + ([] if c == "studio" else [("dm", "드레스+메이크업")]) + [("one", CAT[c] + "만")]
    times = "" if c == "studio" else f'<fieldset id="askTimes" hidden><legend>몇 번 하나요?</legend><div class="opts">{radio("times", [("본식+촬영", "본식+촬영"), ("본식만", "본식만")])}</div></fieldset>'
    data = json.dumps(T, ensure_ascii=False).replace("<", "\\u003c")
    return f"""<section class="msg" id="ask" aria-labelledby="askH"><h2 id="askH" tabindex="-1" style="outline:0">견적 받기 전이면, 이 글로 물어보세요</h2>
<p>빠지기 쉬운 추가금까지 한 번에 묻는 글이에요. 복사해서 보내고 답을 글로 받아 두세요. 여러 가지를 묶어 알아보면 대행사에, {CAT[c]}만 알아보면 샵이나 대행사에 보내면 돼요. 위 표에 나온 대행사 두세 곳에 같은 글을 보내면 답을 비교하기 쉬워요.</p>
<form id="askF" style="display:grid;gap:14px"><fieldset><legend>무엇을 알아보나요?</legend><div class="opts">{radio("scope", scope)}</div></fieldset>{times}
<div><label class="l" for="askWhen">예식은 언제쯤인가요?</label><select id="askWhen"><option value="">아직 안 정했어요</option></select></div>
<div><label class="l" for="askWhere">어디에서 하나요?</label><select id="askWhere"><option value="">아직 안 정했어요</option>{"".join(f"<option>{v}</option>" for v in "서울 경기 인천 강원 대전 세종 충북 충남 대구 경북 부산 울산 경남 광주 전북 전남 제주".split())}</select></div></form>
<textarea id="askText" readonly aria-label="보낼 문의 글" rows="17">{e(T["all"])}</textarea>
<button type="button" class="btn" id="askCopy">문의 글 복사하기</button>
<div role="status"><p id="askMsg" style="font-weight:700;scroll-margin:120px" hidden></p></div>
<div class="done" id="askDone" hidden><p id="askNext"></p><button type="button" class="btn" style="background:var(--paper);color:var(--accent)" id="askSave">이 페이지 주소 저장해 두기</button><p id="askSaveMsg" role="status" style="font-size:14px"></p></div>
<small>고른 내용은 이 기기에서만 쓰고 저장하지 않아요. 복사한 횟수만 이름 없이 세요.</small>
<p style="font-size:14px">대행사와 계약한다면 3번 답을 꼭 확인하세요. 대행사용 표준약관은 사진 원본·수정본, 드레스 피팅비, 메이크업 얼리스타트비를 기본서비스에 넣도록 했어요. 권고라서 안 쓰는 대행사도 있을 수 있어요. (<a href="https://www.korea.kr/news/policyNewsView.do?newsId=148941326" target="_blank" rel="noopener">정책브리핑 2025-04-03 ↗</a>)</p>
<p style="font-size:14px">먼저 볼 것: <a href="/sdm-cost/">지역별 스드메 비용</a> · <a href="/wedding-checklist/">결혼 준비 순서와 날짜</a></p></section>
<script type="application/json" id="askT">{data}</script>"""


def page(x, rel):
    c = CAT[x["c"]]
    n = x["n"]
    k = len(x["e"])
    canon = SITE + url(x)
    title = f"{n} 가격 | {c} 대행사별 공개 가격 {k}곳 (2026 참가격)"
    desc = f"{n}({c}) 가격을 서울 결혼준비대행 {k}곳이 한국소비자원 참가격에 공개한 원문 그대로 모았어요. 대행사별 공개일, 원문 링크, 상담 때 물어볼 것."
    rows = []
    any_old = False
    for en in sorted(x["e"], key=lambda en: A.get(en["a"], {}).get("p", ""), reverse=True):
        a = A.get(en["a"], {})
        p = a.get("p", "")
        o = old(p)
        any_old |= o
        names = sorted(set(en.get("n", [])) - {n})
        rows.append(
            f'<div class="row"><div class="rt"><b>{e(en["a"])}</b><span>공개일 {e(p)}{"<span class=old>6개월 넘음</span>" if o else ""}</span></div>'
            f'<div class="pr">{e(chr(10).join(en["l"]))}</div>'
            + (f'<div class="alias">대행사 자료 표기: {e(", ".join(names))}</div>' if names else "")
            + (f'<div class="alias">{e(" · ".join(D["m"][i] for i in en["t"]))}</div>' if en.get("t") else "")
            + (f'<a class="src" href="{e(a["u"])}" rel="noopener nofollow" target="_blank">참가격 원문 표 ↗</a>' if a.get("u") else "")
            + "</div>")
    ld = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "스드메체크", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "샵별 가격", "item": SITE + "/s/"},
        {"@type": "ListItem", "position": 3, "name": f"{n} 가격", "item": canon}]}, ensure_ascii=False)
    relh = "".join(f'<a href="{url(r)}"><b>{e(r["n"])}</b><small>대행사 {len(r["e"])}곳</small></a>' for r in rel)
    body = f"""
<nav class="crumb"><a href="/">스드메체크</a> › <a href="/s/">샵별 가격</a> › {c}</nav>
<section class="band"><div class="eyebrow">{c} · 대행사 {k}곳 공개 · 원문 그대로</div><h1>{e(n)} 가격</h1>
<p class="lead">서울 결혼준비대행 {k}곳이 한국소비자원 참가격에 공개한 {e(n)} 가격이에요. 최근 공개된 순서로 놓았어요.</p></section>
<section class="ask" aria-label="받은 견적 확인"><p class="t">{e(n)}{josa(n)} 들어간 견적 받으셨어요?</p><p>지역과 스드메 총액만 넣으면 실제 계약 금액 중 어디쯤인지 바로 나와요. 결과 화면에서 무료 글 검토도 신청할 수 있어요.</p><a class="btn" href="/#checker">내 견적 총액 넣어 보기</a><small>지금은 무료 · 회원가입·연락처 안 받아요</small><p class="next">아직 견적을 안 받았다면</p><a class="btn sub" href="#ask" id="askGo">물어볼 문의 글 만들기 ↓</a></section>
<section class="card" aria-label="대행사별 공개 가격">{''.join(rows)}</section>
{'<p class="note">공개일이 6개월 넘은 자료가 있어요. 지금 상담 가격과 다를 수 있으니 최근 공개된 줄을 기준으로 물어보세요.</p>' if any_old else ''}
<p class="note">대행사마다 구성(포함 항목, 횟수, 직급, 시간대)이 달라요. 가격을 나란히 비교하기 전에 원문 표에서 구성이 같은지 먼저 보세요.</p>
{ask_box(x)}
<section class="cta"><a class="btn" href="/#checker">내 견적 총액으로 비교하기</a><a class="btn sub" href="/">다른 샵 이름으로 찾기</a></section>
<section style="display:grid;gap:10px"><h2>같이 많이 보는 {c}</h2><div class="rel">{relh}</div></section>{ASK_JS}"""
    out = ROOT / url(x).strip("/")
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(
        HEAD.format(title=e(title), desc=e(desc), canon=canon, css=CSS, cf=CF,
                    ld=f'<script type="application/ld+json">{ld}</script>') + body + FOOT.format(today=ASOF),
        encoding="utf-8")


def main():
    shutil.rmtree(ROOT / "s", ignore_errors=True)
    V = D["v"]
    by = {c: sorted([x for x in V if x["c"] == c], key=lambda x: (-len(x["e"]), x["n"])) for c in CAT}
    for c, xs in by.items():
        for i, x in enumerate(xs):
            rel = [r for r in xs if r is not x][:6] if i >= 6 else [r for r in xs[:7] if r is not x][:6]
            page(x, rel)
    # 목록 페이지
    secs = []
    for c, xs in by.items():
        li = "".join(f'<a href="{url(x)}"><b>{e(x["n"])}</b><small>대행사 {len(x["e"])}곳</small></a>' for x in xs)
        secs.append(f'<section style="display:grid;gap:10px"><h2 id="{c}">{CAT[c]} {len(xs)}곳</h2><div class="rel">{li}</div></section>')
    canon = SITE + "/s/"
    title = "샵별 스드메 가격 | 스튜디오·드레스·메이크업 대행사별 공개 가격 (2026 참가격)"
    desc = f"서울 결혼준비대행 업체들이 한국소비자원 참가격에 공개한 스튜디오·드레스·메이크업 {len(V)}곳의 가격을 샵별로 모았어요. 원문 그대로, 공개일과 원문 링크 포함."
    body = f"""<nav class="crumb"><a href="/">스드메체크</a> › 샵별 가격</nav>
<section class="band"><div class="eyebrow">대행사 2곳 이상에 올라온 서울 업체 {len(V)}곳</div><h1>샵별 스드메 가격</h1>
<p class="lead">샵 이름을 누르면 대행사마다 한국소비자원에 공개한 가격을 원문 그대로 볼 수 있어요. <a href="#studio">스튜디오</a> · <a href="#dress">드레스</a> · <a href="#makeup">메이크업</a></p></section>
{''.join(secs)}"""
    (ROOT / "s").mkdir(exist_ok=True)
    (ROOT / "s" / "index.html").write_text(
        HEAD.format(title=e(title), desc=e(desc), canon=canon, css=CSS, cf=CF, ld="") + body + FOOT.format(today=ASOF),
        encoding="utf-8")
    # 사이트맵
    t = TODAY.isoformat()
    urls = [SITE + "/", SITE + "/compare.html", SITE + "/checklist.html", SITE + "/wedding-checklist/", SITE + "/photo-checklist/", SITE + "/newlywed-appliances/", SITE + "/marriage-grant/", SITE + "/newlywed-dishes/", SITE + "/newlywed-moving/", SITE + "/sdm-cost/", SITE + "/helper-fee/", SITE + "/next/", SITE + "/s/"] + [SITE + url(x) for x in V]
    # 이미 사이트맵에 있던 글은 주소와 수정일을 그대로 둔다 (/s/만 새로 씀)
    sm = ROOT / "sitemap.xml"
    had = dict(re.findall(r"<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", sm.read_text(encoding="utf-8"))) if sm.exists() else {}
    keep = {u: d for u, d in had.items() if not u.startswith(SITE + "/s/")}
    urls = list(keep) + [u for u in urls if u not in keep]
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc><lastmod>{keep.get(u, t)}</lastmod></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    print("샵 페이지", len(V), "개 + 목록 + sitemap", len(urls))


if __name__ == "__main__":
    main()
