"""Render docs/guide.html, the guide to AI tools and models for making media.

The content lives in guide/: guide.json (page text), tools.json, and
models.json. Edit those, then run python3 make_site.py from the repo root. make_site.py passes in the website's header and style so the
guide matches the timeline and kevinripka.com.

guide.json: updated (month the facts were last checked), intro, tools_intro,
            models_intro, notes (footer paragraphs, may hold links)
tools.json and models.json: lists of groups {id, title, short, intro, items}
Tool item:  name, maker, what, good_for, new, price, url, sources
Tool item may have tags: a list from TOOL_TAGS below.
Tool item and model item may also have experiment: true, for lab projects
            likely to be shut down or folded into something else.
Model item: name, maker, released, open (true = open weights), status
            ("flagship", "still used", or "lesser known"), good_for, new,
            where, url, sources
sources: list of {"title", "url"}. Any field may be left out.
"""
import html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))


def e(x):
    return html.escape(str(x or ""), quote=True)


# Links out to makers and sources open in a new tab; screen readers hear that.
NEW_TAB = '<span class="sr"> (opens in a new tab)</span>'


def ext(url, label):
    return f'<a href="{e(url)}" target="_blank" rel="noopener">{label}{NEW_TAB}</a>'


def srcs(item):
    s = item.get("sources") or []
    if not s:
        return ""
    links = ", ".join(ext(x["url"], e(x["title"])) for x in s)
    return f'<p class="src">Sources: {links}</p>'


# What each tag means, shown on hover, keyboard focus, or tap. Screen readers
# read it as part of the tag.
TIPS = {
    "flagship": "A company's newest, most capable model in this category.",
    "still used": "An older or second-tier model that people still rely on, often because it's cheaper, faster, or built into tools they use.",
    "lesser known": "A good model that doesn't get the headlines, often from a smaller company.",
    "open weights": "You can download the model and run it on your own computer, so your files never leave it. The license may still limit commercial use.",
    "experiment": "A lab project or research preview. It may be shut down or folded into another product.",
    "chat": "You work by typing requests in a conversation and refining from there.",
    "nodes": "You build a workflow by connecting boxes (nodes) on a canvas, each one a step like generate, upscale, or restyle. More setup than chat, but you can see, repeat, and share every step.",
    "agent": "It plans and carries out multistep work on its own. You set the goal and check the results, but it makes more of the decisions along the way.",
    "pick your model": "You choose which company's model does the work, so you can compare them on the same job.",
    "on your computer": "It runs on your own machine, so your files stay there. Needs a capable computer.",
    "free": "Has a free tier you can actually use, not just a trial. Limits apply.",
}

# Tool tags, in the order they show: how you work with it, then what you get.
TOOL_TAGS = ["chat", "nodes", "agent", "pick your model", "on your computer", "free"]


def tag(cls, label):
    tip = TIPS.get(label, "")
    if not tip:
        return f'<span class="tag {e(cls)}">{e(label)}</span>'
    return (f'<span class="tag {e(cls)}" tabindex="0">{e(label)}'
            f'<span class="tip"><span class="sr">: </span>{e(tip)}</span></span>')


def tool(it):
    parts = [f'<p class="what">{e(it.get("what"))}</p>']
    if it.get("good_for"):
        parts.append(f'<p><b>Good for</b> {e(it["good_for"])}</p>')
    if it.get("new"):
        parts.append(f'<p><b>New in 2026</b> {e(it["new"])}</p>')
    if it.get("price"):
        parts.append(f'<p class="price"><b>Cost</b> {e(it["price"])}</p>')
    parts.append(srcs(it))
    tags = [tag("t", t) for t in TOOL_TAGS if t in it.get("tags", [])]
    unknown = set(it.get("tags", [])) - set(TOOL_TAGS)
    assert not unknown, f'{it["name"]}: unknown tags {unknown}'
    if it.get("experiment"):
        tags.append(tag("exp", "experiment"))
    meta = f'<p class="tags">{"".join(tags)}</p>' if tags else ""
    return entry(it, meta, "".join(parts))


def model(it):
    tags = []
    if it.get("status"):
        tags.append(tag("s-" + it["status"].replace(" ", "-"), it["status"]))
    if it.get("open") is True:
        tags.append(tag("open", "open weights"))
    if it.get("experiment"):
        tags.append(tag("exp", "experiment"))
    meta = (f'<p class="rel">{e(it.get("released"))}</p>' if it.get("released") else "") + \
        (f'<p class="tags">{"".join(tags)}</p>' if tags else "")
    parts = []
    if it.get("good_for"):
        parts.append(f'<p><b>Good for</b> {e(it["good_for"])}</p>')
    if it.get("new"):
        parts.append(f'<p><b>What it solved</b> {e(it["new"])}</p>')
    if it.get("where"):
        parts.append(f'<p class="price"><b>Where to use it</b> {e(it["where"])}</p>')
    parts.append(srcs(it))
    return entry(it, meta, "".join(parts))


def entry(it, meta, body):
    name = e(it.get("name"))
    if it.get("url"):
        name = ext(it["url"], name)
    text = " ".join(str(v) for k, v in it.items() if isinstance(v, str)).lower()
    if it.get("open") is True:
        text += " open weights"
    text += "".join(" " + t for t in it.get("tags", []))
    if it.get("experiment"):
        text += " experiment"
    return (f'<article class="item" data-text="{e(text)}">'
            f'<div class="nm"><h4>{name}</h4><p class="mk">{e(it.get("maker"))}</p>{meta}</div>'
            f'<div class="bd">{body}</div></article>')


def group(g, fn, level):
    items = "".join(fn(it) for it in g["items"])
    intro = f'<p class="g-intro">{e(g["intro"])}</p>' if g.get("intro") else ""
    return (f'<section class="group" id="{e(g["id"])}" data-group="{e(g["id"])}">'
            f'<h3>{e(g["title"])}</h3>{intro}{items}</section>')


CSS = """<style>
/* guide page (guide/render.py) */
*{box-sizing:border-box}
html{scroll-padding-top:calc(var(--sh,60px) + 64px)}
body{margin:0;background:#fff;color:#111;font:16px/1.45 var(--body)}
a{color:inherit}
a:focus-visible,button:focus-visible,input:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
.grid{display:grid;grid-template-columns:repeat(12,1fr);column-gap:20px;padding:0 40px}
main{padding-top:var(--sh,60px)}
.hero{padding-top:56px;padding-bottom:40px;border-bottom:1px solid #111}
.eyebrow{grid-column:1 / 13;margin:0 0 14px;font-size:14px;font-weight:700;color:var(--red)}
.hero h1{grid-column:1 / 12;margin:0;font-size:clamp(44px,7.2vw,112px);line-height:.9;letter-spacing:-.05em;font-weight:700}
.hero .intro{grid-column:1 / 9;margin:28px 0 0;font-size:clamp(18px,1.6vw,22px);line-height:1.35}
.hero .upd{grid-column:1 / 13;margin:18px 0 0;font-size:14px;color:var(--muted)}
.how{padding-top:40px;padding-bottom:40px;border-bottom:1px solid #111}
.how h2{grid-column:1 / 5;margin:0;font-size:22px;letter-spacing:-.02em}
.how .cols{grid-column:5 / 13;display:grid;grid-template-columns:1fr 1fr;gap:20px}
.how p{margin:0}
.how b{color:var(--red)}
.bar{position:sticky;top:var(--sh,60px);z-index:5;background:#fff;border-bottom:1px solid #111;padding-top:12px;padding-bottom:12px;align-items:center}
.bar nav{grid-column:1 / 9;display:flex;flex-wrap:wrap;gap:6px 22px;font-size:14px;font-weight:700}
.bar nav a{text-decoration:none}
.bar nav a:hover{color:var(--red)}
.bar nav .sep{color:var(--muted);font-weight:400}
.bar label{grid-column:9 / 13;display:flex;align-items:center;gap:10px;font-size:14px}
.bar input{flex:1;min-width:0;font:inherit;padding:7px 10px;border:1px solid #111;border-radius:0;background:#fff}
.part{padding-top:56px}
.part > h2{grid-column:1 / 13;margin:0;font-size:clamp(38px,5.4vw,80px);line-height:.92;letter-spacing:-.045em;font-weight:700}
.part > .p-intro{grid-column:1 / 9;margin:18px 0 0;font-size:18px}
.group{grid-column:1 / 13;margin-top:44px}
.group h3{margin:0;padding-bottom:8px;border-bottom:2px solid var(--red);font-size:26px;letter-spacing:-.02em}
.g-intro{max-width:66ch;margin:12px 0 4px;color:#333}
.item{display:grid;grid-template-columns:repeat(12,1fr);column-gap:20px;padding:18px 0;border-bottom:1px solid var(--line)}
.item .nm{grid-column:1 / 4}
.item .bd{grid-column:4 / 13;max-width:78ch}
.item h4{margin:0;font-size:19px;letter-spacing:-.01em;line-height:1.2}
.item h4 a{text-decoration:none}
.item h4 a:hover{color:var(--red);text-decoration:underline;text-decoration-thickness:2px}
.item .mk,.item .rel{margin:3px 0 0;font-size:14px;color:var(--muted)}
.item .bd p{margin:0 0 6px}
.item .bd b{font-weight:700;margin-right:4px}
.item .what{font-weight:700}
.item .price{font-size:14px}
.tags{margin:8px 0 0;display:flex;flex-wrap:wrap;gap:4px}
.tag{font-size:12px;font-weight:700;padding:2px 6px;border:1px solid #111;line-height:1.3}
.tag.s-flagship{background:#111;color:#fff}
.tag.s-lesser-known{border-color:var(--red);color:var(--red)}
.tag.open{border-color:var(--blue);color:var(--blue)}
.tag.exp{border-style:dashed;border-color:var(--muted);color:var(--muted)}
.tag[tabindex]{position:relative;cursor:help}
.tag .tip{position:absolute;width:1px;height:1px;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.tag:hover .tip,.tag:focus .tip{clip:auto;overflow:visible;white-space:normal;width:240px;height:auto;margin:0;
  left:0;top:calc(100% + 6px);z-index:4;padding:8px 10px;background:#111;color:#fff;font-size:13px;font-weight:400;line-height:1.35}
.tag:focus{outline:3px solid var(--blue);outline-offset:2px}
.src{font-size:13px;color:var(--muted)}
.src a{color:var(--muted)}
.none{grid-column:1 / 13;margin:24px 0 0;color:var(--muted)}
.foot{margin-top:72px;padding-top:20px;padding-bottom:48px;border-top:1px solid #111;font-size:14px;color:var(--muted)}
.foot p{grid-column:1 / 9;margin:0 0 8px}
[hidden]{display:none !important}
.sr{position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
@media (max-width:760px){
  .grid{padding:0 20px}
  .hero h1,.hero .intro,.part > .p-intro,.how h2,.how .cols,.foot p{grid-column:1 / 13}
  .how .cols{grid-template-columns:1fr;margin-top:14px}
  html{scroll-padding-top:calc(var(--sh,60px) + 12px)}
  .bar{position:static}
  .bar nav,.bar label{grid-column:1 / 13}
  .bar nav{margin-bottom:8px}
  .item .nm,.item .bd{grid-column:1 / 13}
  .item .bd{margin-top:8px}
}
</style>"""

JS = """<script>
// Tag explanations: a tap focuses the tag (so phones show it), Escape hides it.
document.querySelectorAll('.tag[tabindex]').forEach(function (t) {
  t.addEventListener('click', function () { t.focus(); });
  t.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') t.blur(); });
});
// Filter entries by text; hide groups that end up empty.
(function () {
  var q = document.getElementById('q'), none = document.getElementById('none');
  q.addEventListener('input', function () {
    var t = q.value.trim().toLowerCase(), shown = 0;
    document.querySelectorAll('.group').forEach(function (g) {
      var n = 0;
      g.querySelectorAll('.item').forEach(function (it) {
        var hit = !t || it.dataset.text.indexOf(t) > -1;
        it.hidden = !hit; if (hit) n++;
      });
      g.hidden = n === 0; shown += n;
    });
    none.hidden = shown > 0;
  });
})();
</script>"""


def page(site_css, header, site_script):
    load = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
    d = load("guide.json")
    d["tools"], d["models"] = load("tools.json"), load("models.json")
    tools = "".join(group(g, tool, 3) for g in d["tools"])
    models = "".join(group(g, model, 3) for g in d["models"])
    jump = ('<a href="#tools">Tools</a>' + "".join(f'<a href="#{e(g["id"])}">{e(g["short"] if "short" in g else g["title"])}</a>' for g in d["tools"])
            + '<span class="sep">/</span><a href="#models">Models</a>'
            + "".join(f'<a href="#{e(g["id"])}">{e(g.get("short", g["title"]))}</a>' for g in d["models"]))
    return f"""<!doctype html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI tools and models for making media · Kevin Ripka</title>
<meta name="description" content="A guide to the AI tools and models people use to make media: where you work with them, what each model is good for, and what each new release solved.">
{site_css}
{CSS}
</head>
<body>
{header}
<main>
  <section class="grid hero">
    <p class="eyebrow">Guide</p>
    <h1>AI tools and models for making media</h1>
    <p class="intro">{e(d["intro"])}</p>
    <p class="upd">Checked {e(d["updated"])}. This changes every month, so check the maker's page before you rely on a detail.</p>
  </section>

  <section class="grid how">
    <h2>Tools and models</h2>
    <div class="cols">
      <p><b>A tool</b> is where you work: an app, a notebook, a feature inside Photoshop or Canva, or a site that gathers many models in one place. You pick a tool for how it fits your workflow.</p>
      <p><b>A model</b> is the engine underneath that writes, draws, animates, or speaks. Many tools let you switch models, and the same model can show up in several tools. You pick a model for what it does well.</p>
    </div>
  </section>

  <div class="grid bar">
    <nav aria-label="On this page">{jump}</nav>
    <label>Filter <input id="q" type="search" placeholder="e.g. typography, lip sync, open" autocomplete="off"></label>
  </div>

  <section class="grid part" id="tools">
    <h2>Tools</h2>
    <p class="p-intro">{e(d["tools_intro"])}</p>
    {tools}
  </section>

  <section class="grid part" id="models">
    <h2>Models</h2>
    <p class="p-intro">{e(d["models_intro"])}</p>
    {models}
  </section>
  <div class="grid"><p class="none" id="none" hidden>Nothing matches that filter.</p></div>

  <footer class="grid foot">
    {"".join(f"<p>{x}</p>" for x in d.get("notes", []))}
  </footer>
</main>
{site_script}
{JS}
</body>
</html>
"""
