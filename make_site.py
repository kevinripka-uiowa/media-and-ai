"""Build the GitHub Pages site in docs/ for the media-and-ai repo.

Two pages, both dressed as part of kevinripka.com (its header, with these two
pages last in the menu, and its Swiss style):

  docs/timeline.html  the AI timeline, from ai-timeline.html (built by ai-build/build.py)
  docs/guide.html     the guide to AI tools and models, from guide/*.json (see guide/render.py)
  docs/index.html     forwards to the timeline

The timeline file at the repo root is also published as a claude.ai artifact,
so this script gives it a full HTML document. The style and header live here,
so they survive every rebuild. media-timeline.html is only the design source
for ai-build/build.py; it is not published.

Run:  python3 make_site.py
"""
import os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(ROOT, "docs")

# (source, output, description)
PAGES = [
    ("ai-timeline.html", "timeline.html",
     "Inflection points for media creation as machines learned to make media, from Lovelace's 1843 notes to today's models."),
]

# The website the header points to. Change it here if the site moves.
SITE = "https://kevinripka.com"

# The "AI & Media Updates" dropdown closes the site's menu: these two pages and
# the media digest. The website's own nav (site/ in the parent folder) and the
# digest's pages (its build_index.py) use the same labels.
UPDATES_LABEL = "AI &amp; Media Updates"
OWN_PAGES = [("timeline.html", "AI timeline"), ("guide.html", "AI tools &amp; models"),
             ("https://kevinripka-uiowa.github.io/media-digest/", "Media digest")]


def site_header(current):
    own = "\n".join(
        f'        <a href="{href}"' + (' aria-current="page"' if href == current else "") + f">{label}</a>"
        for href, label in OWN_PAGES)
    here = ' aria-current="true"' if any(h == current for h, _ in OWN_PAGES) else ""
    return f"""<header class="site-top">
  <a class="name" href="{SITE}/">Kevin Ripka</a>
  <nav aria-label="Main">
    <div class="dd first">
      <button type="button" class="dd-btn" aria-expanded="false" aria-controls="nav-ai">AI in Media Education</button>
      <div class="dd-menu" id="nav-ai">
        <a href="{SITE}/ai/">The framework</a>
        <a href="{SITE}/ai/design/">Learning design with AI</a>
      </div>
    </div>
    <a href="{SITE}/teaching/">Teaching</a>
    <a href="{SITE}/work/">Work</a>
    <a href="{SITE}/about/">About</a>
    <div class="dd">
      <button type="button" class="dd-btn" aria-expanded="false" aria-controls="nav-current"{here}>{UPDATES_LABEL}</button>
      <div class="dd-menu" id="nav-current">
{own}
      </div>
    </div>
  </nav>
</header>"""

# Keeps the timeline below the header, whatever height the header wraps to.
SITE_SCRIPT = """<script>
(function () {
  var h = document.querySelector('.site-top');
  function fit() { document.documentElement.style.setProperty('--sh', h.offsetHeight + 'px'); }
  fit(); addEventListener('resize', fit);
  if (document.fonts) document.fonts.ready.then(fit);
})();
// Phones: a button that opens the nav as a full-screen overlay (same as kevinripka.com).
(function () {
  var top = document.querySelector('.site-top'), nav = top.querySelector('nav');
  var root = document.documentElement;
  nav.id = 'site-nav';
  var btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'menu-btn';
  btn.setAttribute('aria-controls', 'site-nav');
  btn.setAttribute('aria-expanded', 'false');
  btn.setAttribute('aria-label', 'Menu');
  btn.innerHTML = '<span class="mb"></span><span class="mb"></span>';
  top.appendChild(btn);
  root.classList.add('has-menu');
  function isOpen() { return root.classList.contains('menu-open'); }
  function set(open) {
    root.classList.toggle('menu-open', open);
    btn.setAttribute('aria-expanded', String(open));
    btn.setAttribute('aria-label', open ? 'Close menu' : 'Menu');
    if (open) nav.querySelector('a').focus();
  }
  btn.addEventListener('click', function () { set(!isOpen()); });
  nav.addEventListener('click', function (e) { if (e.target.closest('a')) set(false); });
  // capture phase, so the timeline's own keys don't act while the menu is open
  document.addEventListener('keydown', function (e) {
    if (!isOpen()) return;
    if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); set(false); btn.focus(); return; }
    if (e.key === 'Tab') {
      var items = [].slice.call(nav.querySelectorAll('a, button')).filter(function (el) { return el.offsetParent; }).concat(btn);
      var i = items.indexOf(document.activeElement);
      if (e.shiftKey && i <= 0) { e.preventDefault(); items[items.length - 1].focus(); }
      else if (!e.shiftKey && i === items.length - 1) { e.preventDefault(); items[0].focus(); }
      return;
    }
    e.stopPropagation();
  }, true);
  matchMedia('(max-width: 760px)').addEventListener('change', function (m) { if (!m.matches) set(false); });
})();
// Dropdowns: open on click, close on Escape or a click elsewhere.
// In the phone menu they always stay open.
(function () {
  var phone = matchMedia('(max-width: 760px)');
  document.documentElement.classList.add('dd-js');
  document.querySelectorAll('.site-top .dd').forEach(function (dd) {
    var b = dd.querySelector('.dd-btn');
    function set(open) { dd.classList.toggle('open', open); b.setAttribute('aria-expanded', String(open || phone.matches)); }
    set(false);
    phone.addEventListener('change', function () { set(false); });
    b.addEventListener('click', function () { if (!phone.matches) set(!dd.classList.contains('open')); });
    dd.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && dd.classList.contains('open')) { e.stopPropagation(); set(false); b.focus(); }
    }, true);
    dd.addEventListener('focusout', function (e) { if (e.relatedTarget && !dd.contains(e.relatedTarget)) set(false); });
    document.addEventListener('click', function (e) { if (!dd.contains(e.target)) set(false); });
  });
})();
</script>"""

# The kevinripka.com style, laid over the timeline's design. Lane colors stay:
# they are the data. Everything else moves to the site's tokens.
SITE_CSS = """<style>
/* kevinripka.com style (added by make_site.py) */
:root[data-theme="light"]{
  --bg:#FFFFFF; --surface:#FFFFFF; --fg:#111111; --muted:#6B6B6B; --line:#D9D9DC; --band:#F7F7F8; --scrim:rgba(17,17,17,.38);
  --ai:#111111; --red:#E4002B; --blue:#002FA7;
  --display:"Helvetica Neue",Helvetica,Arial,sans-serif;
  --body:"Helvetica Neue",Helvetica,Arial,sans-serif;
  --mono:"Helvetica Neue",Helvetica,Arial,sans-serif;
  color-scheme:light;
}
body{-webkit-font-smoothing:antialiased}

/* website header */
.site-top{position:fixed;top:0;left:0;right:0;z-index:35;display:grid;grid-template-columns:repeat(12,1fr);column-gap:20px;align-items:baseline;
  padding:18px 40px 14px;background:#fff;border-bottom:1px solid #111;font-family:var(--body);font-size:16px;line-height:1.45;color:#111}
.site-top a{color:inherit;text-decoration:none}
.site-top .name{grid-column:1 / 5;font-weight:700}
.site-top nav{grid-column:5 / 13;display:flex;flex-wrap:wrap;gap:4px 28px;font-size:14px}
.site-top nav a:hover{color:var(--red)}
.site-top nav a[aria-current="page"]{color:var(--red);font-weight:700}
@media (max-width:760px){
  .site-top{padding:18px 20px 14px}
  .site-top nav{grid-column:1 / 13;margin-top:6px;gap:4px 18px}
}
/* phones: a menu button opens the nav as a full-screen overlay, as on kevinripka.com
   (the script adds .has-menu and the button; without it the nav wraps as above) */
.menu-btn{display:none}
@media (max-width:760px){
  .has-menu .site-top{align-items:center;padding-top:14px;padding-bottom:12px}
  .has-menu .site-top .name{grid-column:1 / 11;grid-row:1;position:relative;z-index:31}
  .has-menu .menu-btn{display:block;grid-column:11 / 13;grid-row:1;justify-self:end;position:relative;z-index:31;
    width:44px;height:36px;margin-right:-8px;padding:0;border:0;background:none;color:#111;cursor:pointer}
  .menu-btn .mb{position:absolute;left:8px;right:8px;height:3px;background:currentColor;transition:transform .2s,top .2s}
  .menu-btn .mb:nth-child(1){top:11px}
  .menu-btn .mb:nth-child(2){top:22px}
  .menu-btn:focus-visible,.site-top a:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
  .menu-open .menu-btn .mb:nth-child(1){top:16px;transform:rotate(45deg)}
  .menu-open .menu-btn .mb:nth-child(2){top:16px;transform:rotate(-45deg)}
  .has-menu .site-top nav{position:fixed;inset:0;z-index:30;margin:0;background:#fff;
    display:flex;flex-direction:column;flex-wrap:nowrap;gap:0;padding:88px 20px 40px;overflow-y:auto;
    font-size:clamp(34px,10vw,56px);font-weight:700;letter-spacing:-.035em;line-height:1;
    visibility:hidden;opacity:0}
  .has-menu .site-top nav a{border-top:1px solid #111;padding:14px 0 18px}
  .has-menu .site-top nav a:last-child{border-bottom:1px solid #111}
  .menu-open .site-top nav{visibility:visible;opacity:1;transition:opacity .15s}
  .menu-open .site-top nav a{animation:menuRiso .4s steps(4) both}
  .menu-open .site-top nav a:nth-child(2){animation-delay:.04s}
  .menu-open .site-top nav a:nth-child(3){animation-delay:.08s}
  .menu-open .site-top nav a:nth-child(4){animation-delay:.12s}
  .menu-open .site-top nav a:nth-child(5){animation-delay:.16s}
  .menu-open .site-top nav a:nth-child(6){animation-delay:.2s}
}
/* "AI & Media Updates" dropdown (the script adds .dd-js; without it, hover or focus opens it) */
.site-top .dd{position:relative}
.dd-btn{font:inherit;color:inherit;background:none;border:0;padding:0;margin:0;cursor:pointer;line-height:inherit}
.dd-btn::after{content:"";display:inline-block;width:.42em;height:.42em;margin-left:.45em;border-right:1.5px solid currentColor;border-bottom:1.5px solid currentColor;transform:translateY(-.25em) rotate(45deg);transition:transform .15s}
.dd.open .dd-btn::after{transform:translateY(-.02em) rotate(-135deg)}
.dd-btn:hover,.dd.open .dd-btn,.dd-btn[aria-current]{color:var(--red)}
.dd-btn[aria-current]{font-weight:700}
.dd-btn:focus-visible{outline:3px solid var(--blue);outline-offset:2px}
.dd-menu{display:none;position:absolute;z-index:40;top:100%;right:-16px;margin-top:10px;min-width:max-content;flex-direction:column;background:#fff;border:1px solid #111;padding:6px 0}
.dd-menu a{padding:7px 16px}
.dd.first .dd-menu{right:auto;left:-16px}
.dd.open .dd-menu,html:not(.dd-js) .dd:hover .dd-menu,html:not(.dd-js) .dd:focus-within .dd-menu{display:flex}
@media (max-width:760px){
  .has-menu .site-top nav .dd{border-top:1px solid #111;border-bottom:1px solid #111}
  .has-menu .site-top nav .dd.first{border-bottom:0}
  .has-menu .site-top nav .dd-btn{display:block;width:100%;text-align:left;padding:14px 0 18px;font-weight:700;letter-spacing:-.035em;cursor:default;color:inherit}
  .has-menu .site-top nav .dd-btn::after{display:none}
  .has-menu .site-top nav .dd-menu{display:flex;position:static;margin:0 0 14px;border:0;padding:0 0 0 .6em;font-size:.6em;background:none}
  .has-menu .site-top nav .dd-menu a{border-top:0;padding:8px 0}
  .has-menu .site-top nav .dd-menu a:last-child{border-bottom:0}
  .menu-open .site-top nav .dd{animation:menuRiso .4s steps(4) both;animation-delay:.16s}
  .menu-open .site-top nav .dd.first{animation-delay:0s}
}
@keyframes menuRiso{
  0%{text-shadow:.06em 0 var(--red),-.06em 0 var(--blue);transform:translateX(-.04em)}
  50%{text-shadow:-.04em 0 var(--red),.03em 0 var(--blue);transform:translateX(.02em)}
  100%{text-shadow:none;transform:none}
}
@media (prefers-reduced-motion:reduce){
  .menu-open .site-top nav a{animation:none}
  .has-menu .site-top nav,.menu-btn .mb{transition:none}
}
</style>"""

# Timeline-only overrides, laid over its own design.
TIMELINE_CSS = """<style>
.app{top:var(--sh,53px)}
/* line the timeline's edges up with the site's 40px margin (20px on phones) */
.bar,.overview,.horizon{padding-left:max(40px,env(safe-area-inset-left,0px));padding-right:max(40px,env(safe-area-inset-right,0px))}
@media (max-width:760px){.bar,.overview,.horizon{padding-left:max(20px,env(safe-area-inset-left,0px));padding-right:max(20px,env(safe-area-inset-right,0px))}}

/* square, flat, hairline */
.btn,.kinds,.kinds button,.card,.hz-card,.hz-from button,.eras button,.d-ov,.d-tools input,.c-flag,.x,.hint,.lane-go,.progress i{border-radius:0}
.btn{border-color:#111;font-weight:700}
.btn:hover{border-color:var(--red);color:var(--red)}
.kinds{border-color:#111}
.kinds button[aria-pressed="true"]{background:#111;color:#fff}
.card{border:1px solid #111;border-top:4px solid var(--c);box-shadow:none}
.hz-card{border-color:var(--line)}
.progress i{background:var(--red)}
.now{border-left-color:var(--red);opacity:1}
.now span{color:var(--red);font-weight:700}

/* type */
.brand{font-weight:700;letter-spacing:-.01em}
.axis .era{font-weight:700;letter-spacing:.04em;border-left-color:#111}
.axis .tick,.c-date,.d-list li .yr,.d-list summary span{font-variant-numeric:tabular-nums}
.ov-head h1{font-weight:700;font-size:clamp(38px,5.8vw,88px);line-height:.92;letter-spacing:-.045em}
.hz-head h2,.card h2,.hz-card h3,.d-head h2{font-weight:700;letter-spacing:-.02em}
.xlink a{color:var(--red);text-decoration:none}
.xlink a:hover{text-decoration:underline;text-decoration-thickness:2px}
.hint{background:var(--red);color:#fff}
.hint:hover{background:#111}

/* glitch on the move: riso misregistration while the overview zooms away */
.overview.leaving h1,.horizon.leaving h2{text-shadow:4px 0 var(--red),-4px 0 var(--blue)}
@media (prefers-reduced-motion:reduce){.overview.leaving h1,.horizon.leaving h2{text-shadow:none}}
</style>"""

FONT_LINKS = re.compile(r'<link rel="(?:preconnect|stylesheet)" href="https://fonts\.(?:googleapis|gstatic)\.com[^>]*>\n?')


def wrap(src, desc, out):
    s = open(os.path.join(ROOT, src), encoding="utf-8").read()
    assert "claude.ai/artifact" not in s, f"{src}: unreplaced artifact link"
    head_end = s.index("</style>") + len("</style>")
    head, body = s[:head_end], s[head_end:]
    head = FONT_LINKS.sub("", head) + "\n" + SITE_CSS + "\n" + TIMELINE_CSS
    return ("<!doctype html>\n<html lang=\"en\" data-theme=\"light\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
            f"<meta name=\"description\" content=\"{desc}\">\n"
            f"{head}\n</head>\n<body>\n{site_header(out)}\n{body}\n{SITE_SCRIPT}\n</body>\n</html>\n")


INDEX = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>AI Inflection Points in Media Creation</title>
<meta http-equiv="refresh" content="0; url=timeline.html">
<link rel="canonical" href="timeline.html">
</head>
<body><p><a href="timeline.html">AI timeline</a> · <a href="guide.html">AI tools and models</a></p></body>
</html>
"""

if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.join(ROOT, "guide"))
    import render
    os.makedirs(DOCS, exist_ok=True)
    for src, out, desc in PAGES:
        open(os.path.join(DOCS, out), "w", encoding="utf-8").write(wrap(src, desc, out))
        print("wrote docs/" + out)
    open(os.path.join(DOCS, "guide.html"), "w", encoding="utf-8").write(
        render.page(SITE_CSS, site_header("guide.html"), SITE_SCRIPT))
    print("wrote docs/guide.html")
    open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(INDEX)
    open(os.path.join(DOCS, ".nojekyll"), "w").close()
