import json, re, sys, os
SP = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SP)
SRC = os.path.join(ROOT, "media-timeline.html")
OUT = os.path.join(ROOT, "ai-timeline.html")
s = open(SRC).read()

def rep(a, b, count=1):
    global s
    assert s.count(a) == count, (s.count(a), a[:80])
    s = s.replace(a, b)

# ---- data ----
def span(text, start):
    """return end index of bracket starting at text[start]=='['"""
    depth = 0; i = start; ins = False; esc = False
    while True:
        c = text[i]
        if ins:
            if esc: esc = False
            elif c == "\\": esc = True
            elif c == '"': ins = False
        else:
            if c == '"': ins = True
            elif c == "[": depth += 1
            elif c == "]":
                depth -= 1
                if depth == 0: return i + 1
        i += 1

d0 = s.index("const D=[") + len("const D=")
d1 = span(s, d0)
rows = json.loads(s[d0:d1])
ai = [r for r in rows if r[0] == "ai"]

lane_map = {}
for f in ("out_text.lanes.json", "out_media.lanes.json"):
    p = os.path.join(SP, f)
    if os.path.exists(p): lane_map.update(json.load(open(p)))
lane_map.update(json.load(open(os.path.join(SP, "manual_lanes.json"))))
drop = set(json.load(open(os.path.join(SP, "drop.json"))))

out = []
for r in ai:
    if r[3] in drop: continue
    r = list(r); r[0] = lane_map.get(r[3], "ai"); out.append(r)
for f in ("out_text.json", "out_media.json", "out_2026.json", "out_media2026.json", "out_2026b.json", "out_agents.json"):
    p = os.path.join(SP, f)
    if os.path.exists(p):
        for r in json.load(open(p)):
            if r[3] in drop: continue
            out.append(r)
extra = os.path.join(SP, "extra.json")
if os.path.exists(extra): out += json.load(open(extra))
fix = json.load(open(os.path.join(SP, "fixes.json")))
for r in out:
    if r[3] in fix:
        for k, v in fix[r[3]].items(): r[int(k)] = v
out.sort(key=lambda r: (r[1]))
PX_PER_EVENT = 81.45  # px per event since 2022 (18000px held 221 events)
LAST_Y = max(r[1] for r in out)
LANES_ORDER = ["ai", "research", "computer", "writing", "audio", "images", "graphic", "video", "code", "xr"]
for r in out:
    assert r[0] in LANES_ORDER, r
    assert len(r) == 10, r
    assert r[9] in ("tool", "practice", "fix"), r
titles = [r[3] for r in out]
dups = {t for t in titles if titles.count(t) > 1}
assert not dups, dups
start = {l: min(r[1] for r in out if r[0] == l) for l in LANES_ORDER}

body = "[\n" + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in out) + "\n]"
s = s[:d0] + body + s[d1:]

# ---- lanes ----
l0 = s.index("const LANES=["); l1 = span(s, l0 + len("const LANES="))
meta = {
 "ai": ("AI models", "Root · foundations & general models"),
 "research": ("Research & documents", ""),
 "computer": ("Computer use", "Branch of AI"),
 "writing": ("Writing", "Branch of AI"),
 "audio": ("Voice & music", "Branch of AI"),
 "images": ("Images", "Branch of AI"),
 "graphic": ("Graphic design", "Branch of AI"),
 "video": ("Video", "Branch of AI"),
 "code": ("Code", "Branch of AI"),
 "xr": ("Extended reality", "Branch of AI"),
}
lanes = []
for l in LANES_ORDER:
    n, sub = meta[l]
    o = f'{{id:"{l}",name:"{n}",sub:"{sub}"' + ("" if l == "ai" else ',parent:"ai"') + f",start:{start[l]}}}"
    lanes.append(o)
s = s[:l0] + "const LANES=[\n " + ",\n ".join(lanes) + "\n]" + s[l1:]

# ---- scale ----
rep("const BP=[-320000,-60000,-10000,0,1400,1800,1900,1980,2010,2027];", "const BP=[1840,1950,1980,2012,2017,2022,2027];")
# The 2022-now segment grows with the number of events in it, so adding rows lengthens the timeline.
N_GEN = sum(1 for r in out if r[1] >= 2022)
GEN_W = round(N_GEN * PX_PER_EVENT)
print("generative-era events:", N_GEN, "segment width:", GEN_W)
NOW_Y = "%.2f" % (LAST_Y + 0.02)  # lane lines and both 'Now' markers end here
rep("endX=Xf(2026.92)", "endX=Xf(%s)" % NOW_Y)
rep("now.style.left=X(2026.92)", "now.style.left=X(%s)" % NOW_Y)
rep("OX(2026.92)", "OX(%s)" % NOW_Y, 2)
rep("const SW=[700,900,1500,1100,1700,2300,3000,3600,7400];", "const SW=[1100,1100,1700,1900,3800,%d];" % GEN_W)
rep("const STEP=[50000,10000,1000,200,50,10,5,2,1];", "const STEP=[10,5,2,1,1,1];")
e0 = s.index("const ERA=["); e1 = span(s, e0 + len("const ERA="))
s = s[:e0] + 'const ERA=[["Imagining machines","1840–1950"],["Symbolic AI","1950–1980"],["Machine learning","1980–2012"],["Deep learning","2012–2017"],["Transformers","2017–2022"],["Generative AI","2022–now"]]' + s[e1:]

# ---- reach: none on this page ----
r0 = s.index("const REACH={"); r1 = s.index("};", r0) + 2
s = s[:r0] + "const REACH={};" + s[r1:]

# ---- on the horizon ----
h0 = s.index("const HORIZON="); h1 = s.index("\n", h0)
s = s[:h0] + "const HORIZON=" + json.dumps(json.load(open(os.path.join(SP, "horizon.json"))), ensure_ascii=False) + ";" + s[h1:]

# ---- colours ----
light_old = """  --language:#22409A; --writing:#2E68CC; --audio:#08798A; --ai:#16181D;
  --visual:#A3361B; --graphic:#C85A0A; --web:#9E7200; --photo:#B8164F; --video:#D63A24; --vr:#84387D; --ar:#A44F97;"""
light_new = """  --ai:#16181D; --research:#2F7D4F; --computer:#5B45C9; --writing:#2E68CC; --audio:#08798A; --images:#B8164F;
  --graphic:#C85A0A; --video:#D63A24; --code:#9E7200; --xr:#84387D;"""
dark_old = """  --language:#8AA6FF; --writing:#6FA6FF; --audio:#3FC5CF; --ai:#F1F1F3;
  --visual:#FF7D57; --graphic:#FF9B47; --web:#E6B83A; --photo:#FF5E99; --video:#FF6E59; --vr:#D08BCB; --ar:#EAA0DD;"""
dark_new = """  --ai:#F1F1F3; --research:#6CCB8F; --computer:#A897FF; --writing:#6FA6FF; --audio:#3FC5CF; --images:#FF5E99;
  --graphic:#FF9B47; --video:#FF6E59; --code:#E6B83A; --xr:#D08BCB;"""
rep(light_old, light_new); rep(dark_old, dark_new, 2)
rep("--video);margin:0 4px}", "--video);margin:0 4px}")

# ---- text ----
rep("<title>Media Inflection Points</title>", "<title>AI Inflection Points in Media Creation</title>")
rep('<span class="brand">Media Inflection Points</span>', '<span class="brand">AI Inflection Points in Media Creation</span>')
rep("<h1>Media Inflection Points</h1>", "<h1>AI Inflection Points in Media Creation</h1>")
p0 = s.index("<p>How people have made and shared meaning"); p1 = s.index("</p>", p0) + 4
s = s[:p0] + ('<p>How machines learned to make media, from Lovelace’s 1843 notes to today’s models. One root, <b>AI models</b>, '
              'branches into how AI <b>finds and reads</b> (research &amp; documents), how it <b>operates your computer</b> (computer use), and what it <b>makes</b>: <b>writing</b>, <b>voice &amp; music</b>, <b>images</b>, <b>graphic design</b>, <b>video</b>, <b>code</b> and '
              '<b>extended reality</b>. Major model releases say what they solved. Open any point to see when <b>inventors</b>, '
              '<b>professionals</b>, and <b>the general public</b> took it up.'
              '<span class="xlink"><a href="__MEDIA_URL__" target="_top">See the guide to AI tools and models →</a></span></p>') + s[p1:]
rep('        <span><i class="lg-ai"></i>AI crosses every lane</span>\n        <span><i class="lg-reach"></i>Generative AI reaching into its medium</span>\n', "")
rep('aria-label="Media timeline, scrolls horizontally"', 'aria-label="AI timeline, scrolls horizontally"')
rep('det.open=l.id==="language"||l.id==="visual"', 'det.open=l.id==="ai"')
rep("/* Layout: two roots (language, visual) branch into swimlanes along one horizontal, piecewise-scaled time axis; AI runs across both */",
    "/* Layout: one root (AI models) branches into media swimlanes along one horizontal, piecewise-scaled time axis */")
rep('placeholder="Search events, e.g. Kodak"', 'placeholder="Search events, e.g. Whisper"')
# The intro links to the guide page published alongside this timeline.
media_url = sys.argv[1] if len(sys.argv) > 1 else "guide.html"
s = s.replace("__MEDIA_URL__", media_url)
if ".xlink{" not in s:
    rep(".lg-ai{", ".xlink{display:block;margin-top:10px;font-weight:600}.xlink a{color:inherit;text-underline-offset:3px}\n.lg-ai{")
open(OUT, "w").write(s)
from collections import Counter
print(len(out), Counter(r[0] for r in out), Counter(r[9] for r in out))
print(start)
