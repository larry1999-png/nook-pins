"""theme.py - the look of The Reading Nook Edit (dark academia redesign, Dec 2026).

Everything visual lives here: the CSS, the logo, the page shell, the homepage, the
category hub pages and the guide template. build_site.py handles photos, pins and feeds
and calls these functions to write the HTML.

Design rules this file follows:
- The page a visitor lands on looks like the pin they clicked (same photo and title up top).
- Products sit in clear cards with a button, never only as text links.
- Every screen offers a next click: related nooks inside the guide, hub pages, a picker.
"""
import html
import json
import re
import urllib.parse
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases."

# Board -> hub page details (short nav label, URL slug, intro line)
HUBS = {
    "Reading Nooks by Aesthetic": ("Aesthetics", "aesthetic-reading-nooks",
                                   "Dark academia, cottagecore, Japandi, boho and more. Pick the mood first and the rest falls into place."),
    "Small Space Reading Nooks": ("Small spaces", "small-space-reading-nooks",
                                  "Closets, window seats, the space under the stairs. A proper reading nook needs less room than you think."),
    "Reading Nooks for Every Reader": ("For readers", "reading-nooks-for-every-reader",
                                       "Built around what you read: fantasy, romance, mystery, poetry and the classics."),
    "Seasonal & Outdoor Reading Nooks": ("Seasonal", "seasonal-outdoor-reading-nooks",
                                         "Rainy days, snow days, sunrooms and sheds. Nooks for every season and the bottom of the garden."),
    "Kids & Teen Reading Nooks": ("Kids & teens", "kids-teen-reading-nooks",
                                  "Reading corners children actually want to sit in, from toddlers to teens."),
}
HUB_ORDER = ["Reading Nooks by Aesthetic", "Small Space Reading Nooks", "Reading Nooks for Every Reader",
             "Seasonal & Outdoor Reading Nooks", "Kids & Teen Reading Nooks"]
DEFAULT_FEATURED = ["fantasy", "cottagecore", "rainy-day", "closet", "toddler"]


def esc(s):
    return html.escape(str(s), quote=True)


def hub_path(board):
    return f"/nooks/{HUBS[board][1]}/"


def page_path(g):
    return g.get("path") or f"/guides/{g['slug']}/"


def amazon(q, tag):
    return "https://www.amazon.com/s?" + urllib.parse.urlencode({"k": q, "tag": tag})


def product_url(p, tag):
    """A chosen product (asin) links straight to its page; otherwise fall back to a search."""
    if p.get("url"):
        return p["url"]
    if p.get("asin"):
        return f"https://www.amazon.com/dp/{p['asin']}?" + urllib.parse.urlencode({"tag": tag})
    return amazon(p["amazon_query"], tag)


def buy_attrs():
    return 'target="_blank" rel="sponsored nofollow noopener"'


# ---------------------------------------------------------------- logo

def emblem(size=44):
    return f"""<svg class="emblem" width="{size}" height="{size}" viewBox="0 0 100 100" aria-hidden="true">
<circle cx="50" cy="50" r="49" fill="#1d2b24"/><circle cx="50" cy="50" r="44" fill="none" stroke="#c4a46b" stroke-width="1.6"/>
<circle cx="50" cy="50" r="40.5" fill="none" stroke="#c4a46b" stroke-width=".7" opacity=".7"/>
<path d="M31 72V44a19 19 0 0 1 38 0v28" fill="none" stroke="#c4a46b" stroke-width="2.4"/>
<path d="M35.5 72V45.5a14.5 14.5 0 0 1 29 0V72z" fill="#f3ead8"/>
<text x="50" y="66" text-anchor="middle" font-family="Playfair Display,Georgia,serif" font-weight="700" font-size="25" fill="#6b2230">N</text>
<path d="M27 72.5h46" stroke="#c4a46b" stroke-width="2.4" stroke-linecap="round"/></svg>"""


LOGO_SVG_FILE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
<circle cx="50" cy="50" r="49" fill="#1d2b24"/><circle cx="50" cy="50" r="44" fill="none" stroke="#c4a46b" stroke-width="1.6"/>
<circle cx="50" cy="50" r="40.5" fill="none" stroke="#c4a46b" stroke-width=".7" opacity=".7"/>
<path d="M31 72V44a19 19 0 0 1 38 0v28" fill="none" stroke="#c4a46b" stroke-width="2.4"/>
<path d="M35.5 72V45.5a14.5 14.5 0 0 1 29 0V72z" fill="#f3ead8"/>
<text x="50" y="66" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="25" fill="#6b2230">N</text>
<path d="M27 72.5h46" stroke="#c4a46b" stroke-width="2.4" stroke-linecap="round"/></svg>
"""

# ---------------------------------------------------------------- CSS

CSS = r"""
@font-face{font-family:'Playfair Display';font-style:normal;font-weight:600;font-display:swap;src:url(/fonts/playfair-display-latin-600-normal.woff2) format('woff2')}
@font-face{font-family:'Playfair Display';font-style:normal;font-weight:700;font-display:swap;src:url(/fonts/playfair-display-latin-700-normal.woff2) format('woff2')}
@font-face{font-family:'Playfair Display';font-style:italic;font-weight:500;font-display:swap;src:url(/fonts/playfair-display-latin-500-italic.woff2) format('woff2')}
@font-face{font-family:'Source Serif 4';font-style:normal;font-weight:200 900;font-display:swap;src:url(/fonts/source-serif-4-latin-wght-normal.woff2) format('woff2')}
@font-face{font-family:'Source Serif 4';font-style:italic;font-weight:200 900;font-display:swap;src:url(/fonts/source-serif-4-latin-wght-italic.woff2) format('woff2')}
:root{
 --forest:#1d2b24;--forest-2:#26382f;--forest-3:#31473b;--oxblood:#6b2230;--oxblood-2:#82303f;
 --brass:#b8955a;--brass-2:#d6bd8c;--parchment:#f5efe2;--paper:#fbf8f1;--ink:#241e19;--muted:#6c6258;--line:#e2d6bf;
 --serif:'Playfair Display',Georgia,serif;--text:'Source Serif 4',Georgia,serif;
 --shadow:0 1px 2px rgba(36,30,25,.06),0 8px 24px rgba(36,30,25,.08);
}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:84px;overflow-x:clip}body{overflow-x:clip}
body{margin:0;background:var(--parchment);color:var(--ink);font:18.5px/1.7 var(--text);-webkit-font-smoothing:antialiased}
img{max-width:100%;display:block}a{color:var(--oxblood)}a:hover{color:var(--oxblood-2)}
.wrap{max-width:1360px;margin:0 auto;padding:0 32px}.wrap.wide{max-width:1880px}.narrow{max-width:760px;margin:0 auto}
.eyebrow{font:600 12.5px/1 var(--text);letter-spacing:.2em;text-transform:uppercase;color:var(--brass)}
h1,h2,h3,h4{font-family:var(--serif);color:var(--ink);line-height:1.15;margin:0}
h1{font-size:clamp(34px,5vw,56px);font-weight:700}h2{font-size:clamp(27px,3.2vw,36px);font-weight:700}h3{font-size:22px;font-weight:600}
.rule{display:flex;align-items:center;gap:14px;color:var(--brass);margin:0 0 10px}.rule:before,.rule:after{content:"";height:1px;background:var(--brass);opacity:.5;flex:1}
.rule.left:before{display:none}.rule.left:after{max-width:60px}
/* header */
.top{background:var(--forest);color:var(--parchment);position:sticky;top:0;z-index:50;border-bottom:1px solid #0e1612}
.top .wrap{display:flex;align-items:center;justify-content:space-between;height:70px}
.brand{display:flex;align-items:center;gap:12px;text-decoration:none;color:var(--parchment)}
.brand b{font:700 21px/1 var(--serif);letter-spacing:.01em;display:block}.brand small{font:500 10.5px/1 var(--text);letter-spacing:.28em;text-transform:uppercase;color:var(--brass-2);display:block;margin-top:5px}
.menu{display:flex;gap:26px}.menu a{color:#e9dfca;text-decoration:none;font-size:15.5px;letter-spacing:.02em;padding:6px 0;border-bottom:1px solid transparent}
.menu a:hover{color:#fff;border-color:var(--brass)}
.burger{display:none}
.progress{position:fixed;top:0;left:0;height:3px;background:linear-gradient(90deg,var(--brass),var(--brass-2));width:0;z-index:60}
/* buttons */
.btn{display:inline-flex;align-items:center;gap:8px;font:600 15px/1 var(--text);letter-spacing:.03em;text-decoration:none;padding:15px 24px;border-radius:3px;transition:.15s;cursor:pointer;border:1px solid transparent}
.btn-brass{background:var(--brass);color:#1b140c}.btn-brass:hover{background:var(--brass-2);color:#1b140c}
.btn-ghost{border-color:rgba(245,239,226,.55);color:var(--parchment)}.btn-ghost:hover{background:rgba(245,239,226,.1);color:#fff}
.btn-ox{background:var(--oxblood);color:#fff}.btn-ox:hover{background:var(--oxblood-2);color:#fff}
.arrow:after{content:"\2192";transition:transform .15s}.btn:hover .arrow:after,.arrow:hover:after{transform:translateX(3px)}
/* home hero */
.hero{position:relative;min-height:min(86vh,720px);display:flex;align-items:flex-end;color:var(--parchment);overflow:hidden;background:var(--forest)}
.hero:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(18,27,22,.35) 0%,rgba(18,27,22,.15) 40%,rgba(18,27,22,.92) 100%)}
.hero .wrap{position:relative;z-index:2;padding-bottom:72px;width:100%}
.hero h1{color:#fff;max-width:900px;margin:16px 0 18px;font-size:clamp(36px,4.4vw,80px)}.hero p{max-width:680px;font-size:clamp(18px,1.2vw,22px);color:#eadfc8;margin:0 0 30px}
.hero .ctas{display:flex;gap:14px;flex-wrap:wrap}
.stats{background:var(--forest-2);color:#e9dfca;border-top:1px solid rgba(184,149,90,.35)}
.stats .wrap{display:flex;justify-content:center;align-items:center;gap:40px;padding:30px 24px;flex-wrap:wrap}
.stat{display:flex;align-items:center;gap:16px;border:1px solid rgba(184,149,90,.6);border-radius:8px;padding:14px 24px 14px 16px;background:rgba(10,16,13,.25);box-shadow:inset 0 0 0 4px rgba(29,43,36,.9),inset 0 0 0 5px rgba(184,149,90,.18)}
.stat .lbl{font-size:18px;color:#e9dfca;letter-spacing:.02em}
.flap{display:inline-flex;gap:5px}
.ft{position:relative;display:inline-flex;align-items:center;justify-content:center;width:40px;height:56px;border-radius:5px;background:linear-gradient(180deg,#1d2a23 0%,#1d2a23 50%,#141e19 50%,#141e19 100%);color:var(--brass-2);font:700 34px/1 var(--serif);font-variant-numeric:lining-nums tabular-nums;font-feature-settings:"lnum" 1,"tnum" 1;box-shadow:0 3px 6px rgba(0,0,0,.35),inset 0 1px 0 rgba(255,255,255,.05);perspective:240px;overflow:hidden}
.ft:after{content:"";position:absolute;left:0;right:0;top:50%;height:2px;margin-top:-1px;background:rgba(0,0,0,.55);box-shadow:0 1px 0 rgba(255,255,255,.04)}
.ft:before,.ft i:before{content:"";position:absolute;top:50%;width:4px;height:8px;margin-top:-4px;background:#0d1410;border-radius:2px;left:-2px}
.ft i{position:absolute;inset:0;pointer-events:none}.ft i:before{left:auto;right:-2px}
.fc{display:block;transform-origin:50% 50%}.fc.flip{animation:flip .11s ease-out}
@keyframes flip{0%{transform:rotateX(88deg);filter:brightness(.6)}100%{transform:none;filter:none}}
/* sections */
.sec{padding:84px 0}.sec.alt{background:var(--paper);border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.sec-head{text-align:center;max-width:680px;margin:0 auto 40px}.sec-head p{color:var(--muted);margin:12px 0 0}
.sec-head.left{text-align:left;margin:0 0 30px;max-width:none;display:flex;justify-content:space-between;align-items:flex-end;gap:20px}
.see{font-size:15.5px;font-weight:600;text-decoration:none;white-space:nowrap}
/* picker */
.tabs{display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin:0 0 34px}
.tab{font:600 15px/1 var(--text);background:transparent;border:1px solid var(--line);color:var(--ink);padding:12px 20px;border-radius:40px;cursor:pointer;transition:.15s}
.tab:hover{border-color:var(--brass)}.tab[aria-selected=true]{background:var(--forest);border-color:var(--forest);color:var(--parchment)}
.panel{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:28px}.js .panel[hidden]{display:none!important}
.tile{position:relative;aspect-ratio:3/4;border-radius:8px;overflow:hidden;text-decoration:none;color:#fff;background:var(--forest);outline:1px solid rgba(184,149,90,.55);outline-offset:5px}
.tile img{width:100%;height:100%;object-fit:cover;transition:transform .5s}.tile:hover img{transform:scale(1.05)}
.tile:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 45%,rgba(18,27,22,.88))}
.tile span{position:absolute;left:18px;right:18px;bottom:18px;z-index:2;font:600 clamp(19px,1.5vw,24px)/1.2 var(--serif)}.tile em{display:block;font:400 13.5px/1.4 var(--text);font-style:normal;color:var(--brass-2);margin-top:6px;letter-spacing:.04em}
/* cards */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:26px}
.card{display:flex;flex-direction:column;text-decoration:none;color:var(--ink);background:var(--paper);border-radius:6px;overflow:hidden;box-shadow:var(--shadow);transition:transform .2s,box-shadow .2s}
.card:hover{transform:translateY(-3px);box-shadow:0 2px 4px rgba(36,30,25,.08),0 16px 34px rgba(36,30,25,.13);color:var(--ink)}
.card .ph{aspect-ratio:4/5;overflow:hidden;background:var(--forest)}.card .ph img{width:100%;height:100%;object-fit:cover;transition:transform .5s}.card:hover .ph img{transform:scale(1.04)}
.card .tx{padding:16px 18px 20px}.card small{font:600 11.5px/1 var(--text);letter-spacing:.18em;text-transform:uppercase;color:var(--brass)}
.card strong{display:block;font:600 20px/1.25 var(--serif);margin:8px 0 8px}.card em{font-style:normal;color:var(--muted);font-size:15px}
.feature{display:grid;grid-template-columns:1.3fr 1fr 1fr;gap:24px}.feature .card .ph{aspect-ratio:4/3}
.feature .card:first-child{grid-row:span 2}.feature .card:first-child .ph{aspect-ratio:auto;flex:1;min-height:420px}
.feature .card:first-child strong{font-size:28px}
/* quote band */
.band{background:var(--oxblood);color:#f4e8dc;text-align:center;padding:76px 24px}
.band q{display:block;font:italic 500 clamp(24px,3vw,34px)/1.35 var(--serif);max-width:820px;margin:14px auto 18px;quotes:none}
.band p{margin:0;color:#e6cbbf;font-size:16px}
/* hub hero */
.hubhero{background:var(--forest);color:var(--parchment);padding:64px 0 56px;border-bottom:1px solid rgba(184,149,90,.35)}
.hubhero h1{color:#fff;margin:14px 0 12px}.hubhero p{color:#dcd0b8;max-width:640px;margin:0;font-size:19.5px}
.crumbs{font-size:14.5px;color:var(--muted);margin:0 0 18px}.crumbs a{color:inherit;text-decoration:none}.crumbs a:hover{color:var(--oxblood)}
.hubhero .crumbs{color:#b9ad95}
/* guide hero */
.ghero{background:var(--forest);color:var(--parchment)}
.ghero .wrap{display:grid;grid-template-columns:1.05fr .95fr;gap:56px;align-items:center;padding-top:48px;padding-bottom:56px}
.ghero h1{color:#fff;font-size:clamp(32px,4.2vw,50px);margin:14px 0 20px}.ghero .lead{font-size:20px;color:#e3d7bf;margin:0 0 24px;font-style:italic}
.chips{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 28px}.chip{font-size:14px;border:1px solid rgba(214,189,140,.45);color:var(--brass-2);padding:7px 13px;border-radius:40px}
.ghero figure{margin:0}.frame{position:relative}.frame img{position:relative;z-index:1;width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:4px;box-shadow:0 20px 50px rgba(0,0,0,.35)}
.frame:before{content:"";position:absolute;inset:14px -14px -14px 14px;border:1px solid var(--brass);border-radius:4px;opacity:.6}
.ghero figcaption,.credit{font-size:12.5px;color:#a99c84;margin-top:10px}.credit{color:var(--muted)}
.ghero .crumbs{color:#b9ad95}
.disc{font-size:14px;color:var(--muted);border-bottom:1px solid var(--line);padding:14px 0;margin:0}
/* guide body */
.gbody{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:60px;padding-top:46px}
.gmain{min-width:0}.gmain>p{margin:0 0 20px}.gmain h2{margin:58px 0 18px}
.side{position:sticky;top:96px;align-self:start}
.side .box{background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:20px 22px}
.side h4{font-size:18px;margin:0 0 10px}.side ol{margin:0;padding-left:20px;font-size:15px;line-height:1.55}.side li{margin:6px 0}
.side li a{color:var(--ink);text-decoration:none}.side li a:hover{color:var(--oxblood)}
.side .btn{width:100%;justify-content:center;margin-top:16px}
/* product cards */
.picks{background:var(--paper);border:1px solid var(--line);border-top:3px solid var(--brass);border-radius:6px;padding:26px 26px 28px;margin:34px 0}
.picks h2{margin:0 0 4px!important;font-size:27px}.picks>p{color:var(--muted);margin:0 0 20px;font-size:16px}
.prods{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px}
.prod{display:flex;flex-direction:column;background:#fff;border:1px solid var(--line);border-radius:6px;padding:18px}
.prod h4{font-size:18.5px;margin:10px 0 6px;font-weight:600}.prod p{font-size:15.5px;color:var(--muted);margin:0 0 16px;line-height:1.5;flex:1}
.tier{align-self:flex-start;font:600 11px/1 var(--text);letter-spacing:.15em;text-transform:uppercase;padding:6px 9px;border-radius:3px;background:#efe6d3;color:#7a5b2c}
.tier.mid{background:#e3ebe5;color:var(--forest-3)}.tier.splurge{background:#f1e1e2;color:var(--oxblood)}
.buy{display:flex;justify-content:center;align-items:center;gap:8px;background:var(--forest);color:var(--parchment);text-decoration:none;font:600 14.5px/1 var(--text);padding:13px 14px;border-radius:3px;transition:.15s}
.buy:hover{background:var(--oxblood);color:#fff}
.checklist{display:grid;grid-template-columns:1fr 1fr;gap:10px 26px;list-style:none;padding:24px 26px;margin:28px 0;background:var(--forest);color:#e9dfca;border-radius:6px}
.checklist li{position:relative;padding-left:28px;font-size:16.5px;line-height:1.5}.checklist li:before{content:"\2713";position:absolute;left:0;color:var(--brass-2);font-weight:700}
.checklist-wrap h3{font-size:15px;font-family:var(--text);letter-spacing:.18em;text-transform:uppercase;color:var(--brass);margin:36px 0 -14px}
/* ideas */
.idea{margin:64px 0 0}.idea-h{display:flex;gap:18px;align-items:baseline;margin:0 0 18px}
.idea-n{font:700 52px/1 var(--serif);color:var(--brass);min-width:56px}.idea-h h2{margin:0!important;font-size:30px}
.idea figure{margin:0 0 18px}.idea figure img{width:100%;aspect-ratio:3/2;object-fit:cover;border-radius:5px}
.idea p{margin:0 0 18px}
.getlook{display:flex;flex-wrap:wrap;align-items:center;gap:10px;background:#fff;border:1px solid var(--line);border-left:3px solid var(--brass);border-radius:5px;padding:14px 16px}
.getlook span{font:600 12.5px/1 var(--text);letter-spacing:.16em;text-transform:uppercase;color:var(--muted);margin-right:4px}
.getlook a{display:inline-flex;align-items:center;gap:7px;text-decoration:none;color:var(--forest);font-weight:600;font-size:16px;border:1px solid var(--line);border-radius:40px;padding:8px 14px;background:var(--paper)}
.getlook a:hover{border-color:var(--oxblood);color:var(--oxblood)}
.also{display:flex;gap:18px;align-items:center;margin:54px 0 0;text-decoration:none;color:var(--ink);background:var(--paper);border:1px solid var(--line);border-radius:6px;overflow:hidden;transition:.2s}
.also:hover{box-shadow:var(--shadow);color:var(--ink)}.also img{width:140px;height:140px;object-fit:cover;flex:none}
.also div{padding:12px 18px 12px 0}.also small{font:600 11.5px/1 var(--text);letter-spacing:.18em;text-transform:uppercase;color:var(--brass)}
.suits{background:var(--paper);border-left:3px solid var(--brass);padding:10px 14px;border-radius:4px}.suits b{color:var(--oxblood)}
.also strong{display:block;font:600 21px/1.25 var(--serif);margin:7px 0 4px}.also em{font-style:normal;color:var(--oxblood);font-weight:600;font-size:15px}
.note{background:var(--paper);border:1px solid var(--line);border-radius:6px;padding:22px 24px;margin:0 0 18px}
.note b{display:block;font:600 13px/1 var(--text);letter-spacing:.16em;text-transform:uppercase;color:var(--brass);margin:0 0 10px}.note p{margin:0}
.costs{list-style:none;margin:0;padding:0}.costs li{padding:9px 0;border-top:1px solid var(--line)}.costs li:first-child{border-top:0;padding-top:0}
.costs li{display:flex;gap:16px}.costs span{flex:none;width:120px;font-weight:600;color:var(--forest)}
.faq details{border-bottom:1px solid var(--line);padding:18px 0}.faq summary{font:600 19px/1.35 var(--serif);cursor:pointer;list-style:none;display:flex;justify-content:space-between;gap:20px}
.faq summary::-webkit-details-marker{display:none}.faq summary:after{content:"+";color:var(--brass);font-size:26px;line-height:1}.faq details[open] summary:after{content:"\2212"}
.faq p{margin:12px 0 0;color:var(--muted)}
.tierhead{font:600 13px/1 var(--text);letter-spacing:.18em;text-transform:uppercase;color:var(--muted);margin:34px 0 12px!important}.getlook.extras{border-left-width:1px}
.next{background:var(--forest);color:var(--parchment);padding:70px 0;margin-top:80px}
.next h2{color:#fff}.next .sec-head p{color:#cfc3aa}.next .card{background:var(--forest-2);color:var(--parchment)}.next .card strong{color:#fff}.next .card em{color:#cfc3aa}
/* sticky shop bar (mobile) */
.shopbar{position:fixed;left:0;right:0;bottom:0;z-index:40;background:rgba(29,43,36,.96);backdrop-filter:blur(8px);padding:12px 16px;display:none;transform:translateY(110%);transition:transform .25s}
.shopbar.on{transform:none}.shopbar a{display:flex;justify-content:center;width:100%}
/* footer */
footer{background:#141e19;color:#bdb19a;padding:64px 0 34px;font-size:15.5px}
footer .cols{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:40px}footer h4{color:var(--brass-2);font:600 13px/1 var(--text);letter-spacing:.2em;text-transform:uppercase;margin:6px 0 16px}
footer a{color:#e2d7c0;text-decoration:none}footer a:hover{color:#fff}footer ul{list-style:none;padding:0;margin:0}footer li{margin:0 0 9px}
footer .fine{border-top:1px solid #26352d;margin-top:44px;padding-top:22px;font-size:13.5px;color:#8f846f}
footer .brand{margin-bottom:16px}
/* simple pages */
.prose{padding:56px 0 20px}.prose h1{font-size:44px;margin:0 0 24px}.prose h2{margin:36px 0 12px}
/* motion */
.js .reveal{opacity:0;transform:translateY(26px);transition:opacity .8s cubic-bezier(.2,.7,.2,1),transform .8s cubic-bezier(.2,.7,.2,1);transition-delay:var(--d,0s)}
.js .reveal.in{opacity:1;transform:none}
.hero .media{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.62;animation:drift 26s ease-in-out infinite alternate;transform-origin:55% 45%}
@keyframes drift{from{transform:scale(1)}to{transform:scale(1.08)}}
.hero .wrap>*{animation:rise 1s cubic-bezier(.2,.7,.2,1) both}.hero .wrap>*:nth-child(2){animation-delay:.12s}.hero .wrap>*:nth-child(3){animation-delay:.24s}.hero .wrap>*:nth-child(4){animation-delay:.36s}
@keyframes rise{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:none}}
.card,.tile,.prod,.also{transition:transform .45s cubic-bezier(.2,.7,.2,1),box-shadow .45s cubic-bezier(.2,.7,.2,1)}
.card:hover{transform:translateY(-6px)}.tile:hover{transform:translateY(-5px);box-shadow:0 14px 30px rgba(18,27,22,.28)}
.prod:hover{transform:translateY(-3px);box-shadow:var(--shadow)}.also:hover{transform:translateY(-3px)}
.card .ph img,.tile img{transition:transform .9s cubic-bezier(.2,.7,.2,1)}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important}.js .reveal{opacity:1;transform:none}}
.js .tile.in,.js .feature .card.in{animation:float 7s ease-in-out infinite;animation-delay:var(--loop,0s)}
@keyframes float{0%,100%{transform:translateY(0);outline-color:rgba(184,149,90,.45);box-shadow:0 0 0 rgba(214,189,140,0)}
 50%{transform:translateY(-7px);outline-color:rgba(214,189,140,1);box-shadow:0 18px 34px rgba(18,27,22,.22),0 0 22px rgba(214,189,140,.35)}}
.tile:hover,.feature .card:hover{animation-play-state:paused}
.feature .card{outline:1px solid rgba(184,149,90,.4);outline-offset:6px}
/* nav v2 */
.top .wrap{gap:18px}.menu{flex:1;justify-content:flex-end}.mi{position:static}.ml{display:block;padding:24px 0 22px}
.mega{position:absolute;left:0;right:0;top:70px;background:var(--forest);border-top:1px solid rgba(184,149,90,.35);box-shadow:0 30px 60px rgba(0,0,0,.35);opacity:0;visibility:hidden;transform:translateY(-6px);transition:.2s}
.mi:hover .mega,.mi:focus-within .mega{opacity:1;visibility:visible;transform:none}
.mega-in{max-width:1360px;margin:0 auto;padding:32px;display:grid;grid-template-columns:300px 1fr;gap:40px}
.mega-txt h3{color:#fff;font-size:28px;margin:10px 0 10px}.mega-txt p{color:#cfc3aa;font-size:15.5px;line-height:1.55;margin:0 0 20px}
.mega-grid{display:grid;grid-template-columns:repeat(6,1fr);gap:14px}
.mt{position:relative;aspect-ratio:3/4;border-radius:6px;overflow:hidden;color:#fff;text-decoration:none;outline:1px solid rgba(184,149,90,.45);outline-offset:3px}
.mt img{width:100%;height:100%;object-fit:cover;transition:transform .6s}.mt:hover img{transform:scale(1.06)}
.mt:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 45%,rgba(18,27,22,.9))}
.mt span{position:absolute;left:10px;right:10px;bottom:10px;z-index:2;font:600 15px/1.2 var(--serif)}
.hbtns{display:flex;gap:10px;align-items:center}.sbtn{background:none;border:1px solid var(--forest-3);color:var(--parchment);width:42px;height:42px;border-radius:50%;display:flex;align-items:center;justify-content:center;cursor:pointer}
.sbtn:hover{border-color:var(--brass);color:var(--brass-2)}
.ov{position:fixed;inset:0;z-index:100;background:rgba(18,27,22,.97);backdrop-filter:blur(6px);overflow-y:auto}
.ov[hidden]{display:none}.ov-in{max-width:960px;margin:0 auto;padding:22px 24px 60px}
.ov-top{display:flex;justify-content:space-between;align-items:center;margin-bottom:18px}.ov-x{background:none;border:1px solid var(--forest-3);color:#fff;font-size:30px;width:48px;height:48px;border-radius:50%;cursor:pointer;line-height:1}
.ov-s{display:flex;align-items:center;gap:12px;background:var(--parchment);color:var(--forest);border-radius:40px;padding:0 20px;border:2px solid var(--brass)}
.ov-s input{flex:1;border:0;background:none;font:500 18px var(--text);padding:16px 0;outline:none;color:var(--ink)}
.ov-res{display:grid;gap:10px;margin:16px 0 0}.ov-r{display:flex;gap:14px;align-items:center;text-decoration:none;color:#fff;background:var(--forest-2);border-radius:8px;padding:8px;border:1px solid rgba(184,149,90,.25)}
.ov-r img{width:56px;height:70px;object-fit:cover;border-radius:5px}.ov-r small{display:block;color:var(--brass-2);font-size:12px;letter-spacing:.15em;text-transform:uppercase}.ov-r b{font:600 17px/1.25 var(--serif)}
.ov-h{margin:30px 0 14px;color:var(--brass)}.ov-cats{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}
.oc{position:relative;aspect-ratio:4/5;border-radius:8px;overflow:hidden;color:#fff;text-decoration:none;outline:1px solid rgba(184,149,90,.5);outline-offset:4px}
.oc img{width:100%;height:100%;object-fit:cover}.oc:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 40%,rgba(18,27,22,.9))}
.oc span{position:absolute;left:14px;bottom:12px;right:14px;z-index:2;font:600 20px/1.2 var(--serif)}.oc em{display:block;font:400 13px var(--text);font-style:normal;color:var(--brass-2);margin-top:4px}
.ov-links{margin-top:30px;color:#a99c84;text-align:center}.ov-links a{color:#e2d7c0}
.ov-empty{color:#cfc3aa;padding:8px 4px}
/* hero search + category strip */
.hsearch{text-decoration:none;display:flex;align-items:center;gap:10px;max-width:520px;background:rgba(245,239,226,.95);border-radius:40px;padding:6px 6px 6px 20px;margin:0 0 22px;color:var(--forest);cursor:text;border:1px solid var(--brass)}
.hsearch span{flex:1;color:var(--muted);font-size:16.5px}.hsearch b{background:var(--forest);color:var(--parchment);font:600 14px var(--text);padding:11px 18px;border-radius:30px}
.catstrip{background:var(--parchment);padding:46px 0 0}.cats{display:grid;grid-template-columns:repeat(5,1fr);gap:20px}
.cats .oc span{font-size:21px}
/* guide extras */
.ts{display:none}.jump{display:none}
.frame,.idea figure{position:relative}
.pinsave{position:absolute;top:12px;right:12px;z-index:3;display:inline-flex;align-items:center;gap:6px;background:#e60023;color:#fff;font:700 14px/1 var(--text);padding:10px 14px;border-radius:30px;text-decoration:none;box-shadow:0 4px 12px rgba(0,0,0,.25);opacity:.95}
.pinsave:hover{color:#fff;opacity:1;transform:scale(1.04)}
.totop{position:fixed;right:18px;bottom:22px;z-index:45;width:48px;height:48px;border-radius:50%;background:var(--forest);color:var(--brass-2);display:flex;align-items:center;justify-content:center;text-decoration:none;font-size:22px;border:1px solid var(--brass);box-shadow:0 6px 16px rgba(0,0,0,.25);opacity:0;pointer-events:none;transition:.25s}
.totop.on{opacity:1;pointer-events:auto}
.endcard{display:flex;align-items:center;justify-content:center;text-align:center;background:var(--forest);color:var(--parchment);border-radius:6px;text-decoration:none;font:600 20px/1.3 var(--serif);padding:20px;outline:1px solid rgba(184,149,90,.5);outline-offset:5px}
.endcard:hover{color:#fff}.grid .endcard,.feature .endcard{display:none}
@media(max-width:1100px){.mega-grid{grid-template-columns:repeat(3,1fr)}.mega-in{grid-template-columns:240px 1fr}}
@media(max-width:860px){.menu,.menu.open{display:none!important}.mega{display:none}.ov-cats{grid-template-columns:repeat(2,1fr)}.ov-cats .oc:first-child{grid-column:span 2;aspect-ratio:16/9}}
@media(max-width:700px){
 .hero{min-height:74vh}.hsearch{max-width:none}
 .rail{display:grid!important;grid-auto-flow:column;grid-auto-columns:74%;grid-template-columns:none!important;grid-template-rows:none!important;overflow-x:auto;scroll-snap-type:x mandatory;gap:16px!important;margin-right:-18px;padding:6px 18px 12px 2px;scrollbar-width:none}
 .rail::-webkit-scrollbar{display:none}.rail>*{scroll-snap-align:start}
 .rail.tiles{grid-auto-columns:46%}.feature.rail .card:first-child{grid-row:auto;grid-column:auto}.feature.rail .card:first-child .ph{min-height:0;aspect-ratio:4/3}
 .rail .endcard{display:flex}.cats{grid-auto-columns:40%}.catstrip{padding-top:34px}
 .prods.rail{grid-auto-columns:84%}.rail{padding-top:16px!important}
 .tl{display:none}.ts{display:inline}
 .jump{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;margin:0 -18px;padding:14px 18px;border-bottom:1px solid var(--line);position:sticky;top:70px;z-index:30;background:var(--parchment)}
 .jump::-webkit-scrollbar{display:none}.jump a{flex:none;font:600 14px var(--text);color:var(--forest);text-decoration:none;border:1px solid var(--line);background:var(--paper);border-radius:30px;padding:8px 14px}
 .totop{bottom:84px}
}
@media(max-width:480px){
 .top .wrap{gap:8px;padding:0 14px}.brand{gap:9px;min-width:0}.brand .emblem{width:36px;height:36px;flex:none}.brand b{font-size:15.5px}
 .hbtns{gap:6px;flex:none}.sbtn{width:38px;height:38px}.burger{padding:0!important;width:38px;height:38px;font-size:0!important;color:transparent!important;border-radius:50%!important;position:relative}
 .burger:before{content:"";position:absolute;left:11px;right:11px;top:13px;height:2px;background:var(--parchment);box-shadow:0 5px 0 var(--parchment),0 10px 0 var(--parchment)}
 .hero .wrap{padding-top:34px}.hero h1{font-size:38px}.hero p{font-size:17px;line-height:1.6}
}
.mistakes{list-style:none;padding:0;margin:0 0 10px}.mistakes li{position:relative;padding:12px 0 12px 34px;border-bottom:1px solid var(--line)}
.mistakes li:before{content:"\2715";position:absolute;left:4px;top:12px;color:var(--oxblood);font-weight:700}
@media(max-width:700px){
 .tier{font-size:12px}.card small,.also small{font-size:12.5px}.credit,.ghero figcaption{font-size:13px}
 .jump a,.tab,.getlook a,.chip{min-height:42px;display:inline-flex;align-items:center}
 .see{padding:12px 0;display:inline-block}.pinsave{padding:13px 16px}
 .crumbs{font-size:15px}.crumbs a{padding:8px 0;display:inline-block}
}
.cats-h{display:none}
@media(max-width:700px){
 .stats .wrap{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;padding:18px 12px}
 .stat{flex-direction:column;justify-content:center;padding:12px 6px!important;gap:8px!important;text-align:center}
 .stat .lbl{font-size:12.5px!important;line-height:1.3}.flap{gap:3px}.ft{width:21px!important;height:30px!important;font-size:18px!important}
 #find{display:none}.cats-h{display:flex;margin-bottom:14px}
 .ctas{gap:10px}.ctas .btn{padding:13px 16px;font-size:14px}
 .rail .card .ph,.feature.rail .card:first-child .ph{aspect-ratio:4/3!important}.rail .card strong{font-size:18px}.rail .card .tx{padding:12px 14px 14px}
 .sec{padding:44px 0}.sec-head{margin-bottom:22px}.band{padding:52px 20px}.feature .card:first-child strong{font-size:18px!important}
}
/* buy buttons v2 */
.prod{position:relative;padding:22px 18px 16px;transition:transform .35s,box-shadow .35s,border-color .35s}
.prod:hover{border-color:var(--brass);box-shadow:0 12px 30px rgba(36,30,25,.12)}
.prod.feat{border:1.5px solid var(--brass);box-shadow:0 0 0 4px rgba(184,149,90,.12)}
.ribbon{position:absolute;top:-11px;right:14px;background:var(--oxblood);color:#fff;font:600 11.5px/1 var(--text);letter-spacing:.12em;text-transform:uppercase;padding:7px 10px;border-radius:3px;box-shadow:0 3px 8px rgba(107,34,48,.3)}
.buy{position:relative;overflow:hidden;display:flex;align-items:center;justify-content:center;gap:7px;background:linear-gradient(180deg,#d6b77c 0%,#b8955a 55%,#a5824a 100%);color:#1b140c;
 font:700 14.5px/1 var(--text);letter-spacing:0;white-space:nowrap;padding:15px 12px;border-radius:6px;border:1px solid #8f6f3c;box-shadow:0 2px 0 #7d5f30,0 6px 14px rgba(140,105,50,.28);transition:transform .15s,box-shadow .15s,filter .15s}
.buy:hover{color:#1b140c;transform:translateY(-2px);filter:brightness(1.05);box-shadow:0 4px 0 #7d5f30,0 12px 22px rgba(140,105,50,.32)}
.buy:active{transform:translateY(1px);box-shadow:0 1px 0 #7d5f30,0 3px 8px rgba(140,105,50,.25)}
.buy:after{content:"";position:absolute;top:0;left:-60%;width:40%;height:100%;background:linear-gradient(100deg,transparent,rgba(255,255,255,.55),transparent);transform:skewX(-20deg);animation:shine 5s ease-in-out infinite}
.prod:nth-child(2) .buy:after{animation-delay:1.6s}.prod:nth-child(3) .buy:after{animation-delay:3.2s}
@keyframes shine{0%,70%{left:-60%}100%{left:130%}}
.buy .bag{flex:none}.buy .arrow:after{font-weight:700}
.buynote{display:block;text-align:center;color:var(--muted);font-size:12.5px;margin-top:9px}
.tier{background:#f1e7d2;color:#7a5b2c;border:1px solid #e3d3ad}.tier.mid{background:#e2ece5;color:var(--forest-3);border-color:#c9dccf}.tier.splurge{background:#f4e2e4;color:var(--oxblood);border-color:#e8c9cd}
.getlook a .bag{width:16px;height:16px;color:var(--brass)}.getlook a{gap:8px;box-shadow:0 1px 0 rgba(0,0,0,.04)}
.getlook a:hover{background:var(--forest);color:var(--parchment);border-color:var(--forest)}.getlook a:hover .bag{color:var(--brass-2)}
/* share bar: follows the reader down a guide */
.share{position:fixed;z-index:35;opacity:0;visibility:hidden;transition:opacity .25s,visibility .25s}.share.on{opacity:1;visibility:visible}
.share-l{display:flex;flex-direction:column;gap:10px;align-items:center}
.share-t{font:600 11px/1 var(--text);letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin-bottom:2px}
.share button,.share a{width:46px;height:46px;border-radius:50%;display:flex;align-items:center;justify-content:center;padding:0;background:var(--forest);color:var(--brass-2);border:1px solid var(--brass);cursor:pointer;box-shadow:0 4px 12px rgba(36,30,25,.18);transition:transform .15s,background .15s}
.share svg{width:20px;height:20px}.share a:hover,.share button:hover{background:var(--forest-3);color:#fff;transform:scale(1.08)}
.share a.sh-pin{background:#e60023;border-color:#e60023;color:#fff}.share a.sh-pin:hover{background:#c4001e}.share .sh-pin svg{width:26px;height:26px}
.share a:focus-visible,.share button:focus-visible{outline:3px solid var(--brass);outline-offset:3px}
.share .sh-more[hidden]{display:none}
.share-ok{position:absolute;left:56px;bottom:0;white-space:nowrap;background:var(--forest);color:var(--parchment);font:600 14px/1 var(--text);padding:12px 14px;border-radius:4px;opacity:0;pointer-events:none;transition:opacity .2s}.share-ok.on{opacity:1}
@media(min-width:1001px){.share{top:50%;transform:translateY(-50%);left:max(16px,calc((100vw - 1360px)/2 - 46px))}.share .sh-open,.share .sh-more{display:none}}
@media(min-width:1001px) and (max-width:1480px){.gbody{padding-left:64px}}
@media(max-width:1000px){.share{right:19px;bottom:142px}.share-ok{left:auto;right:56px}.share-l{position:absolute;left:0;bottom:56px;opacity:0;visibility:hidden;transform:translateY(10px);transition:.2s}.share.open .share-l{opacity:1;visibility:visible;transform:none}.share-t{display:none}}
@media(max-width:1000px) and (max-height:700px){.share-l{flex-direction:row-reverse;left:auto;right:0;gap:8px}}
@media(max-width:860px){.totop{bottom:84px}}
@media print{.share{display:none}}
/* responsive */
@media(max-width:1000px){.gbody{grid-template-columns:minmax(0,1fr)}.side{display:none}.feature{grid-template-columns:1fr 1fr}.feature .card:first-child{grid-column:span 2;grid-row:auto}.feature .card:first-child .ph{min-height:0;aspect-ratio:16/10}}
@media(max-width:860px){
 .menu{display:none;position:absolute;top:70px;left:0;right:0;background:var(--forest);flex-direction:column;gap:0;padding:6px 24px 18px;border-bottom:1px solid #0e1612}
 .menu.open{display:flex}.menu a{padding:13px 0;border-bottom:1px solid var(--forest-3)}
 .burger{display:block;background:none;border:1px solid var(--forest-3);color:var(--parchment);font:600 14px/1 var(--text);padding:10px 14px;border-radius:3px;cursor:pointer}
 .ghero .wrap{grid-template-columns:1fr;gap:30px;padding-top:28px}.ghero figure{order:-1;max-width:460px}.frame:before{display:none}.frame img{aspect-ratio:4/3;max-height:46vh}
 .shopbar{display:block}footer .cols{grid-template-columns:1fr}.stats .wrap{gap:22px}
}
@media(max-width:600px){
 .stats .wrap{gap:14px;padding:22px 14px}.stat{padding:10px 14px 10px 10px;gap:10px}.stat .lbl{font-size:15px}.ft{width:30px;height:42px;font-size:25px}
 body{font-size:18px}.wrap{padding:0 18px}.sec{padding:58px 0}.hero .wrap{padding-bottom:48px}.hero p{font-size:18px}
 .feature{grid-template-columns:1fr}.feature .card:first-child{grid-column:auto}.checklist{grid-template-columns:1fr}
 .panel{grid-template-columns:repeat(2,1fr);gap:12px}.idea-n{font-size:40px;min-width:42px}.idea-h h2{font-size:25px}
 .also img{width:104px;height:120px}.also strong{font-size:18px}.brand b{font-size:16.5px;white-space:nowrap}.brand small{display:none}
 .picks{padding:20px 18px}.tabs{justify-content:flex-start;flex-wrap:nowrap;overflow-x:auto;padding-bottom:6px;margin-left:-18px;margin-right:-18px;padding-left:18px}
 .tab{white-space:nowrap}
}
"""

CSS_VERSION = hashlib.md5(CSS.encode()).hexdigest()[:8]

JS = """<script>
document.documentElement.classList.add('js');
(function(){
document.querySelectorAll('[data-tabs]').forEach(function(w){var t=w.querySelectorAll('.tab'),p=w.querySelectorAll('.panel');t.forEach(function(x,i){x.onclick=function(){t.forEach(function(y,j){y.setAttribute('aria-selected',i==j);p[j].hidden=i!=j})}})});
var pr=document.querySelector('.progress');if(pr)addEventListener('scroll',function(){var h=document.documentElement;pr.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight)*100)+'%'},{passive:true});
var bar=document.querySelector('.shopbar'),hero=document.querySelector('.ghero'),shop=document.getElementById('shop');
if(bar&&hero&&'IntersectionObserver'in window){var past=false,atShop=false,up=false,ly=scrollY,u=function(){bar.classList.toggle('on',past&&!atShop&&up)};addEventListener('scroll',function(){var y=scrollY;if(Math.abs(y-ly)>8){up=y<ly;ly=y;u()}},{passive:true});
new IntersectionObserver(function(e){past=!e[0].isIntersecting;u()}).observe(hero);if(shop)new IntersectionObserver(function(e){atShop=e[0].isIntersecting;u()}).observe(shop)}
var rm=matchMedia('(prefers-reduced-motion: reduce)').matches,small=matchMedia('(max-width:700px)').matches;
var ov=document.querySelector('.ov'),oi=ov&&ov.querySelector('input'),res=ov&&ov.querySelector('.ov-res'),idx=null;
function openOv(q){ov.hidden=false;document.body.style.overflow='hidden';if(q!=null){oi.value=q;srch()}setTimeout(function(){oi.focus()},50)}
function closeOv(){ov.hidden=true;document.body.style.overflow=''}
function srch(){var q=oi.value.trim().toLowerCase();if(!q){res.innerHTML='';return}
 (idx?Promise.resolve(idx):fetch('/search.json').then(function(r){return r.json()}).then(function(j){idx=j;return j})).then(function(d){
 var ws=q.split(/\s+/),hits=d.filter(function(g){var h=(g.t+' '+g.s+' '+g.k+' '+g.w).toLowerCase();return ws.every(function(w){return h.indexOf(w)>-1})}).slice(0,8);
 res.innerHTML=hits.length?hits.map(function(g){return '<a class="ov-r" href="'+g.u+'"><img src="'+g.i+'" alt=""><span><small>'+g.k+'</small><b>'+g.t+'</b></span></a>'}).join(''):'<p class="ov-empty">No guides match that yet. Try a room, style or reader type.</p>'})}
if(ov){document.querySelectorAll('.sbtn,.burger,.hsearch').forEach(function(b){b.addEventListener('click',function(e){e.preventDefault();openOv()})});
 ov.querySelector('.ov-x').onclick=closeOv;oi.addEventListener('input',srch);document.addEventListener('keydown',function(e){if(e.key==='Escape')closeOv()})}
var tt=document.querySelector('.totop');if(tt)addEventListener('scroll',function(){tt.classList.toggle('on',scrollY>900)},{passive:true});
document.querySelectorAll('.sec-head,.grid,.feature,.panel:not([hidden]),.picks,.checklist,.idea,.also,.note,.faq,.band q,.prods').forEach(function(el){
 if(small&&el.classList.contains('rail'))return;if(el.classList.contains('grid')||el.classList.contains('feature')||el.classList.contains('prods')||el.classList.contains('panel')){[].forEach.call(el.children,function(c,i){c.classList.add('reveal');c.style.setProperty('--d',(Math.min(i,6)*0.08)+'s');c.style.setProperty('--loop',(1+i*0.9)+'s')})}else el.classList.add('reveal')});
var io='IntersectionObserver'in window?new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px'}):null;
document.querySelectorAll('.reveal').forEach(function(el){io?io.observe(el):el.classList.add('in')});
document.querySelectorAll('[data-tabs] .tab').forEach(function(t){t.addEventListener('click',function(){document.querySelectorAll('.panel:not([hidden]) .reveal').forEach(function(x){x.classList.add('in')})})});
var CH='0123456789';
document.querySelectorAll('[data-flap]').forEach(function(el){var fin=el.dataset.flap.split('');el.textContent='';
 var tiles=fin.map(function(c){var t=document.createElement('span');t.className='ft';var f=document.createElement('span');f.className='fc';f.textContent=rm?c:(c.match(/[0-9]/)?'0':' ');t.appendChild(f);t.appendChild(document.createElement('i'));el.appendChild(t);return f});
 if(rm||!io)return;
 function run(){tiles.forEach(function(f,i){var c=fin[i],n=10+i*6+Math.floor(Math.random()*4),k=0;
  var pool=c.match(/[0-9]/)?CH:CH+'+';
  (function step(){f.classList.remove('flip');void f.offsetWidth;f.classList.add('flip');
   if(k++<n){f.textContent=pool[Math.floor(Math.random()*pool.length)];setTimeout(step,55+k*2)}else f.textContent=c})()})}
 new IntersectionObserver(function(es,o){if(!es[0].isIntersecting)return;o.disconnect();setTimeout(run,300);setInterval(run,12000+Math.random()*3000)}).observe(el)});
var sh=document.querySelector('.share');if(sh){
 var end=document.querySelector('.next'),so=sh.querySelector('.sh-open'),ok=sh.querySelector('.share-ok'),mo=sh.querySelector('.sh-more'),url=sh.dataset.url,ttl=sh.dataset.title;
 var shut=function(){sh.classList.remove('open');so.setAttribute('aria-expanded',false)};
 var upd=function(){var on=hero.getBoundingClientRect().bottom<80&&end.getBoundingClientRect().top>innerHeight*.6;sh.classList.toggle('on',on);if(!on)shut()};
 addEventListener('scroll',upd,{passive:true});addEventListener('resize',upd);upd();
 so.onclick=function(){so.setAttribute('aria-expanded',sh.classList.toggle('open'))};
 document.addEventListener('click',function(e){if(!sh.contains(e.target))shut()});document.addEventListener('keydown',function(e){if(e.key==='Escape')shut()});
 var pin=sh.querySelector('.sh-pin'),near=function(){var b=null,d=1e9;document.querySelectorAll('.idea .pinsave').forEach(function(a){var r=a.parentNode.getBoundingClientRect(),x=Math.abs(r.top+r.height/2-innerHeight/2);if(x<d){d=x;b=a}});if(b)pin.href=b.href};
 pin.addEventListener('pointerdown',near);pin.addEventListener('click',near);
 sh.querySelector('.sh-copy').onclick=function(){var say=function(t){ok.textContent=t;ok.classList.add('on');setTimeout(function(){ok.classList.remove('on')},1800)};
  if(navigator.clipboard)navigator.clipboard.writeText(url).then(function(){say('Link copied')},function(){prompt('Copy this link:',url)});else prompt('Copy this link:',url)};
 if(navigator.share){mo.hidden=false;mo.onclick=function(){navigator.share({title:ttl,url:url}).catch(function(){})}}
}
var v=document.querySelector('.hero video');if(v&&rm){v.removeAttribute('autoplay');v.pause()}
})();
</script>"""

FONTS = ('<link rel="preload" href="/fonts/playfair-display-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>'
         '<link rel="preload" href="/fonts/source-serif-4-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>')


# ---------------------------------------------------------------- shell

def nav_links():
    return "".join(f'<a href="{hub_path(b)}">{esc(HUBS[b][0])}</a>' for b in HUB_ORDER)


def hub_img(data, board):
    g = next(x for x in data["guides"] if x["board"] == board)
    return f"/img/{g['slug']}.jpg"


def mega_menu(data):
    out = ""
    for b in HUB_ORDER:
        items = [g for g in data["guides"] if g["board"] == b]
        tiles = "".join(f'<a class="mt" href="{page_path(g)}"><img src="/img/{g["slug"]}.jpg" alt="" loading="lazy"><span>{esc(g["short"])}</span></a>' for g in items[:6])
        out += (f'<div class="mi"><a class="ml" href="{hub_path(b)}">{esc(HUBS[b][0])}</a>'
                f'<div class="mega"><div class="mega-in"><div class="mega-txt"><p class="eyebrow">{esc(HUBS[b][0])}</p><h3>{esc(b)}</h3><p>{esc(HUBS[b][2])}</p>'
                f'<a class="btn btn-brass" href="{hub_path(b)}">See all {len(items)} <span class="arrow"></span></a></div><div class="mega-grid">{tiles}</div></div></div></div>')
    return out


def overlay(data):
    cats = "".join(f'<a class="oc" href="{hub_path(b)}"><img src="{hub_img(data, b)}" alt="" loading="lazy"><span>{esc(HUBS[b][0])}<em>{sum(1 for g in data["guides"] if g["board"] == b)} guides</em></span></a>' for b in HUB_ORDER)
    return f"""<div class="ov" hidden><div class="ov-in"><div class="ov-top"><span class="eyebrow">Find your nook</span><button class="ov-x" aria-label="Close">&times;</button></div>
<label class="ov-s"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg><input type="search" placeholder="Search {len(data['guides'])} guides: closet, cozy, kids..." autocomplete="off" aria-label="Search guides"></label>
<div class="ov-res"></div><p class="ov-h eyebrow">Browse by category</p><div class="ov-cats">{cats}</div>
<p class="ov-links"><a href="/about/">About</a> &middot; <a href="https://www.pinterest.com/thereadingnookedit/">Pinterest</a></p></div></div>"""


def search_index(data):
    return json.dumps([{"t": g["title"], "s": g["short"], "k": g["kicker"], "u": page_path(g), "i": f"/img/{g['slug']}.jpg",
                        "w": " ".join([g.get("keywords", ""), g["board"], " ".join(x["title"] for x in g.get("ideas") or [])]).lower()}
                       for g in data["guides"]], ensure_ascii=False)


def page(title, desc, body, data, path, image=None, ld=None, og_type="website", progress=False):
    domain = data["domain"]
    url = f"https://{domain}{path}"
    verify = data.get("pinterest_verify", "")
    meta_verify = f'<meta name="p:domain_verify" content="{esc(verify)}">' if verify else ""
    og_img = f'<meta property="og:image" content="https://{domain}{image}">' if image else ""
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    hubs_col = "".join(f'<li><a href="{hub_path(b)}">{esc(b)}</a></li>' for b in HUB_ORDER)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">{meta_verify}<meta name="theme-color" content="#1d2b24">
<meta property="og:type" content="{og_type}"><meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}">{og_img}
<meta property="og:site_name" content="{esc(data['brand'])}"><meta name="twitter:card" content="summary_large_image">
{FONTS}
<link rel="icon" type="image/png" sizes="48x48" href="/favicon.png"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/style.css?v={CSS_VERSION}">{lds}</head><body>
{'<div class="progress"></div>' if progress else ''}
<header class="top"><div class="wrap"><a class="brand" href="/">{emblem()}<span><b>{esc(data['brand'])}</b><small>Cozy reading nook ideas</small></span></a>
<nav class="menu">{mega_menu(data)}</nav><div class="hbtns"><button class="sbtn" aria-label="Search"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg></button><button class="burger" aria-expanded="false" aria-label="Menu">Menu</button></div></div></header>
{overlay(data)}
<main id="top">{body}</main><a class="totop" href="#top" aria-label="Back to top">&uarr;</a>
<footer><div class="wrap"><div class="cols">
<div><a class="brand" href="/">{emblem(40)}<span><b>{esc(data['brand'])}</b></span></a>
<p>Reading nook ideas for every reader and every space, from closet hideaways to dark academia libraries. New ideas every day on <a href="https://www.pinterest.com/thereadingnookedit/">Pinterest</a>.</p></div>
<div><h4>Explore</h4><ul>{hubs_col}</ul></div>
<div><h4>The Edit</h4><ul><li><a href="/about/">About</a></li><li><a href="/disclosure/">Affiliate disclosure</a></li><li><a href="/privacy/">Privacy</a></li><li><a href="https://www.pinterest.com/thereadingnookedit/">Pinterest</a></li></ul></div>
</div><p class="fine">{esc(DISCLOSURE)} Photos from photographers on <a href="https://www.pexels.com">Pexels</a>, credited on each page. &copy; {esc(data['brand'])}.</p></div></footer>
{JS}
<script async defer src="https://assets.pinterest.com/js/pinit.js" data-pin-hover="true" data-pin-tall="true"></script>
</body></html>
"""


# ---------------------------------------------------------------- shared pieces

def img_exists(rel):
    return (DOCS / rel.lstrip("/")).exists()


def card(g, blurb=True):
    n = len(g.get("ideas") or [])
    meta = f"<em>{n} {unit(g)}</em>" if blurb and n else ""
    return (f'<a class="card" href="{page_path(g)}"><div class="ph"><img src="/img/{g["slug"]}.jpg" alt="{esc(g["short"])}" loading="lazy"></div>'
            f'<div class="tx"><small>{esc(g["kicker"])}</small><strong>{esc(g["title"])}</strong>{meta}</div></a>')


def is_best(g):
    """Buying-guide pages ("kind": "best") reuse the guide template with product types in place of ideas."""
    return g.get("kind") == "best"


def unit(g):
    return "types compared" if is_best(g) else "ideas to copy"


def best_for(g, guides):
    """Buying guides that list this guide in "link_from"."""
    return [x for x in guides if is_best(x) and g["slug"] in (x.get("link_from") or [])]


def tile(g):
    return (f'<a class="tile" href="{page_path(g)}"><img src="/img/{g["slug"]}.jpg" alt="" loading="lazy">'
            f'<span>{esc(g["short"])}<em>{len(g.get("ideas") or [])} {"types" if is_best(g) else "ideas"} &rarr;</em></span></a>')


def tier_class(t):
    t = (t or "").lower()
    return "splurge" if "splurge" in t else "mid" if "mid" in t else ""


BAG = '<svg class="bag" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 7h12l-1 13H7L6 7z"/><path d="M9 7a3 3 0 0 1 6 0"/></svg>'
TIER_BADGE = {"": "Budget favorite", "mid": "Best value", "splurge": "Worth the splurge"}


def prod_card(p, tag, featured=False):
    tier = p.get("tier") or ""
    tc = tier_class(tier)
    badge = f'<span class="tier {tc}">{TIER_BADGE[tc] if tier else "Our pick"}</span>'
    why = f'<p>{esc(p["why"])}</p>' if p.get("why") else "<p></p>"
    ribbon = '<span class="ribbon">&#9733; Top pick</span>' if featured else ""
    return (f'<div class="prod{" feat" if featured else ""}">{ribbon}{badge}<h4>{esc(p["name"])}</h4>{why}'
            f'<a class="buy" href="{esc(product_url(p, tag))}" {buy_attrs()}>{BAG}<span>Check price on Amazon</span><span class="arrow"></span></a>'
            f'<small class="buynote">Opens on Amazon &middot; prices change daily</small></div>')


def top_picks(g):
    """Up to three picks for the box near the top: one per tier where tiers exist."""
    picks = g.get("picks") or []
    if any(p.get("tier") for p in picks):
        out, seen = [], set()
        for p in picks:
            if p.get("tier") not in seen:
                out.append(p)
                seen.add(p.get("tier"))
        return out[:3]
    return picks[:3]


PROPER = {"christmas", "valentine's", "victorian", "parisian", "japandi", "sci-fi", "mid-century"}


def low(s):
    """Lower-case a guide name for use mid-sentence, keeping names like Victorian capitalised."""
    return " ".join(w if w.lower() in PROPER else w.lower() for w in s.split())


def same_board(g, guides):
    """Other guides on the same board, starting with the one after this guide, so every guide gets linked to."""
    same = [x for x in guides if x["board"] == g["board"]]
    i = next(k for k, x in enumerate(same) if x["slug"] == g["slug"])
    return same[i + 1:] + same[:i]


def related(g, guides, n=3):
    same = same_board(g, guides)[2:] + same_board(g, guides)[:2]  # the first two are linked inside the guide
    other = [x for x in guides if x["board"] != g["board"]]
    i = guides.index(g)
    pool = same[:n - 1] + [other[i % len(other)]] if other else same[:n]
    return pool[:n]


# ---------------------------------------------------------------- homepage

def home(data):
    guides = data["guides"]
    by = {g["slug"]: g for g in guides}
    featured = [by[s] for s in data.get("featured", DEFAULT_FEATURED) if s in by][:5]
    hero_g = by.get(data.get("hero", "dark-academia"), guides[0])
    n_ideas = sum(len(g.get("ideas") or []) for g in guides)
    poster = f"/img/{hero_g['slug']}.jpg"
    if data.get("hero_video") and (DOCS / data["hero_video"].lstrip("/")).exists():
        hero_media = (f'<video class="media" autoplay muted loop playsinline preload="auto" poster="{data.get("hero_poster", poster)}" aria-hidden="true">'
                      f'<source src="{data["hero_video"]}" type="video/mp4"></video>')
    else:
        hero_media = f'<img class="media" src="{poster}" alt="A cozy reading nook" fetchpriority="high">'

    best_pages = [g for g in guides if is_best(g)]
    buying = (f'''<section class="sec"><div class="wrap wide"><div class="sec-head"><p class="rule eyebrow">Buying guides</p><h2>Not sure what to buy? Start here</h2>
<p>What to look for, the types worth comparing and who each one suits.</p></div>
<div class="grid rail">{''.join(card(g) for g in best_pages)}</div></div></section>''') if best_pages else ""
    tabs = "".join(f'<button class="tab" role="tab" aria-selected="{"true" if i == 0 else "false"}">{esc(HUBS[b][0])}</button>'
                   for i, b in enumerate(HUB_ORDER))
    panels = "".join(f'<div class="panel rail tiles" role="tabpanel"{"" if i == 0 else " hidden"}>{"".join(tile(g) for g in guides if g["board"] == b)}</div>'
                     for i, b in enumerate(HUB_ORDER))
    sections = ""
    for i, b in enumerate(HUB_ORDER):
        items = [g for g in guides if g["board"] == b]
        sections += f"""<section class="sec{' alt' if i % 2 == 0 else ''}"><div class="wrap">
<div class="sec-head left"><div><p class="rule left eyebrow">{esc(HUBS[b][0])}</p><h2>{esc(b)}</h2></div>
<a class="see arrow" href="{hub_path(b)}">See all {len(items)} </a></div>
<div class="grid rail">{''.join(card(g) for g in items[:6])}<a class="endcard" href="{hub_path(b)}">See all {len(items)} {esc(HUBS[b][0].lower())} guides &rarr;</a></div></div></section>"""

    body = f"""
<section class="hero">{hero_media}<div class="wrap">
<p class="eyebrow">The Reading Nook Edit</p>
<h1>Find the reading nook you'll never want to leave</h1>
<p>Dark academia corners, closet hideaways, window seats and reading tents. Every guide gives you the ideas to copy and the pieces that make them work.</p>
<a class="hsearch" href="#" role="button"><span>Search {len(guides)} nook guides...</span><b>Search</b></a>
<div class="ctas"><a class="btn btn-brass" href="#cats">Find your nook <span class="arrow"></span></a><a class="btn btn-ghost" href="#loved">Most-loved ideas</a></div>
</div></section>
<div class="stats"><div class="wrap"><div class="stat"><span class="flap" data-flap="{len(guides)}">{len(guides)}</span><span class="lbl">nook guides</span></div><div class="stat"><span class="flap" data-flap="{n_ideas}+">{n_ideas}+</span><span class="lbl">ideas to copy</span></div><div class="stat"><span class="flap" data-flap="&#10003;">&#10003;</span><span class="lbl">renter-friendly picks</span></div></div></div>
<section class="catstrip" id="cats"><div class="wrap wide"><p class="rule eyebrow cats-h">Browse by category</p><div class="cats rail">{''.join(f'<a class="oc" href="{hub_path(b)}"><img src="{hub_img(data, b)}" alt="" loading="lazy"><span>{esc(HUBS[b][0])}<em>{sum(1 for g in guides if g["board"] == b)} guides</em></span></a>' for b in HUB_ORDER)}</div></div></section>

<section class="sec" id="find"><div class="wrap wide" data-tabs>
<div class="sec-head"><p class="rule eyebrow">Start here</p><h2>What kind of nook are you dreaming of?</h2><p>Pick a starting point. Every tile opens a full guide.</p></div>
<div class="tabs" role="tablist">{tabs}</div>{panels}
</div></section>

<section class="sec alt" id="loved"><div class="wrap wide">
<div class="sec-head"><p class="rule eyebrow">Most loved</p><h2>The nooks readers are saving right now</h2></div>
<div class="feature rail">{''.join(card(g) for g in featured)}</div></div></section>

{buying}<section class="band"><p class="eyebrow" style="color:#e6c7a0">Why we do this</p>
<q>Every reader deserves one corner of the house that's just for them: a good light, a soft seat and nowhere else to be.</q>
<p>Ideas that work in real homes, rented flats and small budgets included.</p></section>
{sections}"""
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": data["brand"], "url": f"https://{data['domain']}/"}]
    return page(f"{data['brand']} | Cozy Reading Nook Ideas for Every Space",
                "Cozy reading nook ideas for every reader and every space: dark academia, closet nooks, window seats, kids' reading corners and more, with the pieces to get each look.",
                body, data, "/", f"/img/{hero_g['slug']}.jpg", ld)


# ---------------------------------------------------------------- hub pages

def hub(data, board):
    label, slug, intro = HUBS[board]
    items = [g for g in data["guides"] if g["board"] == board]
    others = "".join(f'<a class="tab" href="{hub_path(b)}">{esc(HUBS[b][0])}</a>' for b in HUB_ORDER if b != board)
    body = f"""<section class="hubhero"><div class="wrap"><p class="crumbs"><a href="/">Home</a> &rsaquo; {esc(label)}</p>
<p class="eyebrow">{len(items)} guides</p><h1>{esc(board)}</h1><p>{esc(intro)}</p></div></section>
<section class="sec"><div class="wrap"><div class="grid">{''.join(card(g) for g in items)}</div></div></section>
<section class="sec alt"><div class="wrap"><div class="sec-head"><p class="rule eyebrow">Keep exploring</p><h2>More ways to find your nook</h2></div>
<div class="tabs">{others}</div></div></section>"""
    path = hub_path(board)
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"https://{data['domain']}/"},
        {"@type": "ListItem", "position": 2, "name": board, "item": f"https://{data['domain']}{path}"}]}]
    return page(f"{board} | {data['brand']}", f"{board}: {intro}", body, data, path, f"/img/{items[0]['slug']}.jpg", ld)


# ---------------------------------------------------------------- guide page

def guide(g, data, photos, tag):
    guides = data["guides"]
    slug = g["slug"]
    path = page_path(g)
    board = g["board"]
    meta = photos.get(f"{slug}:ideas", [])
    hero_credit = (photos.get(slug) or [{}])[0].get("credit", "")
    ideas = g.get("ideas") or []
    rel = related(g, guides, 4)
    inline_rel = same_board(g, guides) or rel

    best = is_best(g)
    picks_top = top_picks(g)
    plan_html = (f'<h2>{esc(g.get("plan_heading") or "How to plan your " + low(g["short"]))}</h2>' + "".join(f"<p>{esc(t)}</p>" for t in g["plan"])) if g.get("plan") else ""
    mistakes_html = (f'<h2>Mistakes to avoid</h2><ul class="mistakes">' + "".join(f"<li>{esc(m)}</li>" for m in g["mistakes"]) + "</ul>") if g.get("mistakes") else ""
    extra_html = "".join(f'<h2>{esc(x["title"])}</h2>' + "".join(f"<p>{esc(t)}</p>" for t in re.split(r"\n\s*\n", x["text"]) if t.strip()) for x in g.get("sections") or [])
    hero_pin = f"/pins/{slug}-1.jpg" if img_exists(f"/pins/{slug}-1.jpg") else f"/img/{slug}.jpg"
    jump = "".join(f'<a href="#idea-{i + 1}">{i + 1}. {esc(x["title"])}</a>' for i, x in enumerate(ideas))
    picks_html = "".join(prod_card(p, tag, i == 0) for i, p in enumerate(picks_top))
    checklist = "".join(f"<li>{esc(c)}</li>" for c in g.get("checklist", []))
    toc = "".join(f'<li><a href="#idea-{i + 1}">{esc(x["title"])}</a></li>' for i, x in enumerate(ideas))

    idea_html = ""
    for i, x in enumerate(ideas):
        rel_img = f"/img/{slug}/idea-{i + 1}.jpg"
        credit = meta[i]["credit"] if i < len(meta) and meta[i] else ""
        fig = (f'<figure><img src="{rel_img}" alt="{esc(x["title"])} - {esc(low(g["short"]))} idea" loading="lazy">{pin_btn(data, path, rel_img, x["title"] + " | " + g["short"])}'
               f'<figcaption class="credit">{esc(credit)}</figcaption></figure>') if img_exists(rel_img) else ""
        paras = "".join(f"<p>{esc(t)}</p>" for t in re.split(r"\n\s*\n", x["text"]) if t.strip())
        if x.get("suits"):
            paras += f'<p class="suits"><b>Best for:</b> {esc(x["suits"])}</p>'
        looks = "".join(f'<a href="{esc(product_url(p, tag))}" {buy_attrs()}>{BAG}{esc(p["name"])} <span class="arrow"></span></a>' for p in x.get("picks", []))
        look = f'<div class="getlook"><span>{"Compare options" if best else "Shop this idea"}</span>{looks}</div>' if looks else ""
        idea_html += (f'<section class="idea" id="idea-{i + 1}"><div class="idea-h"><span class="idea-n">{i + 1:02d}</span><h2>{esc(x["title"])}</h2></div>'
                      f'{fig}{paras}{look}</section>')
        if i in (2, 6) and inline_rel:
            r = inline_rel[(0 if i == 2 else 1) % len(inline_rel)]
            idea_html += (f'<a class="also" href="{page_path(r)}"><img src="/img/{r["slug"]}.jpg" alt="" loading="lazy">'
                          f'<div><small>You might also love</small><strong>{esc(r["title"])}</strong><em class="arrow">See the ideas </em></div></a>')

    # shop the look
    all_picks = list(g.get("picks") or [])
    names = {p["name"].lower() for p in all_picks}
    for x in ideas:
        for p in x.get("picks", []):
            if p["name"].lower() not in names:
                all_picks.append(p)
                names.add(p["name"].lower())
    tiered = [p for p in all_picks if p.get("tier")]
    extras = [p for p in all_picks if not p.get("tier")]
    groups = {}
    for p in tiered:
        groups.setdefault(p["tier"], []).append(p)
    shop = "".join(f'<p class="tierhead">{esc(t)}</p><div class="prods rail">{"".join(prod_card(p, tag) for p in ps)}</div>' for t, ps in groups.items())
    if extras:
        links = "".join(f'<a href="{esc(product_url(p, tag))}" {buy_attrs()}>{esc(p["name"])} <span class="arrow"></span></a>' for p in extras)
        shop += f'<p class="tierhead">Everything else from the ideas</p><div class="getlook extras">{links}</div>'

    notes = ""
    if g.get("sizing"):
        notes += f'<div class="note"><b>How much space you need</b><p>{esc(g["sizing"])}</p></div>'
    if g.get("costs"):
        rows = "".join(f"<li><span>{esc(k)}</span>{esc(v)}</li>" for k, v in g["costs"].items())
        notes += f'<div class="note"><b>What it costs</b><ul class="costs">{rows}</ul></div>'
    if g.get("tip"):
        notes += f'<div class="note"><b>Styling tip</b><p>{esc(g["tip"])}</p></div>'
    faq = "".join(f'<details><summary>{esc(f["q"])}</summary><p>{esc(f["a"])}</p></details>' for f in g.get("faq", []))
    intro_paras = "".join(f"<p>{esc(t)}</p>" for t in re.split(r"\n\s*\n", g.get("intro", "")) if t.strip())
    n = len(ideas)
    title = g.get("seo_title") or g["title"]
    buying = "".join(f'<a class="also" href="{page_path(b)}"><img src="/img/{b["slug"]}.jpg" alt="" loading="lazy">'
                     f'<div><small>Buying guide</small><strong>{esc(b["seo_title"])}</strong><em class="arrow">Compare the options </em></div></a>'
                     for b in best_for(g, guides))
    if best and g.get("link_from"):
        by = {x["slug"]: x for x in guides}
        buying += ('<p class="suits"><b>Related nook guides:</b> ' + ", ".join(
            f'<a href="{page_path(by[s_])}">{esc(by[s_]["title"])}</a>' for s_ in g["link_from"] if s_ in by) + "</p>")

    body = f"""
<section class="ghero"><div class="wrap"><div>
<p class="crumbs"><a href="/">Home</a> &rsaquo; <a href="{hub_path(board)}">{esc(HUBS[board][0])}</a> &rsaquo; {esc(g['short'])}</p>
<p class="eyebrow">{esc(g['kicker'])}</p><h1><span class="tl">{esc(title)}</span><span class="ts">{esc(g['title'])}</span></h1>
<p class="lead">{esc(g['story'])}</p>
<div class="chips"><span class="chip">{n} {unit(g)}</span><span class="chip">{"Who each one suits" if best else "Budget to splurge picks"}</span><span class="chip">{"How to choose" if best else "Renter-friendly options"}</span></div>
<a class="btn btn-brass" href="#idea-1">{"See the options" if best else "See the ideas"} <span class="arrow"></span></a>
</div><figure><div class="frame"><img src="/img/{slug}.jpg" alt="{esc(g['short'])} inspiration" fetchpriority="high">{pin_btn(data, path, hero_pin, g['title'])}</div><figcaption>{esc(hero_credit)}</figcaption></figure></div></section>
<div class="wrap"><nav class="jump" aria-label="Jump to idea">{jump}</nav><p class="disc">This guide contains affiliate links. If you buy through them we may earn a small commission at no extra cost to you.{" For some products here, the brand also pays us a bonus if you buy." if g.get("brand_bonus") else ""}</p>
<div class="gbody"><article class="gmain">
{intro_paras}
{buying}
<div class="picks"><h2>Our top picks for this look</h2><p>Short on time? These are the pieces that do the most work.</p><div class="prods rail">{picks_html}</div></div>
<div class="checklist-wrap"><h3>{esc(g['short'])} essentials</h3><ul class="checklist">{checklist}</ul></div>
{plan_html}
{idea_html}
{extra_html}
<h2 id="shop">Shop the whole look</h2><p>Everything from this guide in one place, from the small finishing touches to the statement pieces.</p>{shop}
{f'<h2>Before you start</h2>{notes}' if notes else ''}
{mistakes_html}
{f'<h2>Your questions, answered</h2><div class="faq">{faq}</div>' if faq else ''}
</article>
<aside class="side"><div class="box"><h4>The {n} {"options" if best else "ideas"}</h4><ol>{toc}</ol>
<a class="btn btn-ox" href="#shop">{"Compare all options" if best else "Shop this look"}</a></div></aside></div></div>
<section class="next"><div class="wrap"><div class="sec-head"><p class="rule eyebrow">Your next nook</p><h2>Keep exploring</h2><p>More ideas readers loved after this one.</p></div>
<div class="grid rail">{''.join(card(x) for x in rel)}</div></div></section>
{share_bar(data, path, hero_pin, g["title"])}
<div class="shopbar"><a class="btn btn-brass" href="#shop">Shop this look &middot; {len(all_picks)} picks <span class="arrow"></span></a></div>"""

    url = f"https://{data['domain']}{path}"
    ld = [
        {"@context": "https://schema.org", "@type": "Article", "headline": title, "image": f"https://{data['domain']}/img/{slug}.jpg",
         "author": {"@type": "Organization", "name": data["brand"]}, "publisher": {"@type": "Organization", "name": data["brand"]},
         "mainEntityOfPage": url, **({"dateModified": data["lastmod"][slug]} if data.get("lastmod", {}).get(slug) else {})},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"https://{data['domain']}/"},
            {"@type": "ListItem", "position": 2, "name": board, "item": f"https://{data['domain']}{hub_path(board)}"},
            {"@type": "ListItem", "position": 3, "name": g["short"], "item": url}]},
    ]
    if g.get("faq"):
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in g["faq"]]})
    desc = g.get("meta_desc") or f"{n} {g['short'].lower()} {'types' if best else 'ideas'} with photos, an essentials checklist and the picks to get the look, from budget to splurge."
    return page(f"{title} | {data['brand']}", desc, body, data, path, f"/img/{slug}.jpg", ld, "article", progress=True)


def pin_btn(data, path, media, desc):
    q = urllib.parse.urlencode({"url": f"https://{data['domain']}{path}", "media": f"https://{data['domain']}{media}", "description": desc})
    return f'<a class="pinsave" href="https://www.pinterest.com/pin/create/button/?{q}" target="_blank" rel="noopener" data-pin-do="none">&#9733; Save</a>'


def share_bar(data, path, media, title):
    """Buttons that stay beside the guide on a computer, and tuck behind one Share button on phones and tablets.
    Plain links only, so nothing is loaded from the social sites."""
    url = f"https://{data['domain']}{path}"
    enc = lambda **k: esc(urllib.parse.urlencode(k, quote_via=urllib.parse.quote))
    icon = lambda d: f'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="{d}"/></svg>'
    line = lambda d: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
    pin = icon("M12.017 0C5.396 0 .029 5.367.029 11.987c0 5.079 3.158 9.417 7.618 11.162-.105-.949-.199-2.403.041-3.439.219-.937 1.406-5.957 1.406-5.957s-.359-.72-.359-1.781c0-1.663.967-2.911 2.168-2.911 1.024 0 1.518.769 1.518 1.688 0 1.029-.653 2.567-.992 3.992-.285 1.193.6 2.165 1.775 2.165 2.128 0 3.768-2.245 3.768-5.487 0-2.861-2.063-4.869-5.008-4.869-3.41 0-5.409 2.562-5.409 5.199 0 1.033.394 2.143.889 2.741.099.12.112.225.085.345-.09.375-.293 1.199-.334 1.363-.053.225-.172.271-.401.165-1.495-.69-2.433-2.878-2.433-4.646 0-3.776 2.748-7.252 7.92-7.252 4.158 0 7.392 2.967 7.392 6.923 0 4.135-2.607 7.462-6.233 7.462-1.214 0-2.354-.629-2.758-1.379l-.749 2.848c-.269 1.045-1.004 2.352-1.498 3.146 1.123.345 2.306.535 3.55.535 6.607 0 11.985-5.365 11.985-11.987C23.97 5.39 18.592.026 11.985.026z")
    fb = icon("M14 13.5h2.5l1-4H14v-2c0-1.03 0-2 2-2h1.5V2.14c-.326-.043-1.557-.14-2.857-.14C11.928 2 10 3.657 10 6.7v2.8H7v4h3V22h4z")
    x = icon("M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z")
    mail = line('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>')
    link = line('<path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/>')
    share = line('<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.6 13.5 6.8 4M15.4 6.5l-6.8 4"/>')
    more = icon("M5 10a2 2 0 1 0 0 4 2 2 0 0 0 0-4zm7 0a2 2 0 1 0 0 4 2 2 0 0 0 0-4zm7 0a2 2 0 1 0 0 4 2 2 0 0 0 0-4z")
    out = 'target="_blank" rel="noopener"'
    return f'''<div class="share" data-url="{url}" data-title="{esc(title)}"><div class="share-l" id="share-list" role="group" aria-label="Share this guide"><span class="share-t">Share</span>
<a class="sh-pin" href="https://www.pinterest.com/pin/create/button/?{enc(url=url, media=f"https://{data['domain']}{media}", description=title)}" {out} data-pin-do="none" aria-label="Save to Pinterest" title="Save to Pinterest">{pin}</a>
<a href="https://www.facebook.com/sharer/sharer.php?{enc(u=url)}" {out} aria-label="Share on Facebook" title="Share on Facebook">{fb}</a>
<a href="https://twitter.com/intent/tweet?{enc(url=url, text=title)}" {out} aria-label="Share on X" title="Share on X">{x}</a>
<a href="mailto:?{enc(subject=title, body=f"I thought you might like this: {url}")}" aria-label="Share by email" title="Share by email">{mail}</a>
<button type="button" class="sh-copy" aria-label="Copy link" title="Copy link">{link}</button>
<button type="button" class="sh-more" hidden aria-label="More ways to share" title="More ways to share">{more}</button></div>
<button type="button" class="sh-open" aria-expanded="false" aria-controls="share-list" aria-label="Share this guide">{share}</button><span class="share-ok" role="status"></span></div>'''


def simple(title, text, data, path):
    body = f'<div class="wrap narrow prose"><p class="crumbs"><a href="/">Home</a> &rsaquo; {esc(title)}</p><h1>{esc(title)}</h1>{text}</div>'
    return page(f"{title} | {data['brand']}", title, body, data, path)
