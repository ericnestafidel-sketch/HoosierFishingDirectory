#!/usr/bin/env python3
"""Build the Hoosier Fishing Directory static site.

Copies the proven Hoosier Diamond / Softball Directory template (inline CSS,
sticky navy header, light theme) and assembles fishing pages. Run: python3 build.py
"""
import os

HDD = "/home/hatch/workspace/hoosier-diamond-directory"
OUT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://hoosier-fishing-directory.vercel.app"
SITE = "Hoosier Fishing Directory"
EMAIL = "hoosierdiamonddirectory@gmail.com"
TODAY = "2026-12-01"
TAG = "hoosierdiamon-20"

def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()

# --- template parts extracted from the baseball directory -------------------
_hdd_index = read(os.path.join(HDD, "index.html"))
_si = _hdd_index.find("<style>")
_sj = _hdd_index.find("</style>") + len("</style>")
STYLE = _hdd_index[_si:_sj]
# fishing mark: teal water instead of a ball
STYLE = STYLE.replace("background: #f7f3e8; position: relative;",
                      "background: #2e8b8b; position: relative;")
# purchase-link pattern CSS (Dec 1, 2026 pattern doc)
STYLE = STYLE.replace("</style>", """
      .buybtn { display:block; background:var(--navy); color:#f3efe3; text-align:center; font-weight:800; font-size:1rem; padding:12px 16px; border-radius:8px; text-decoration:none; margin-top:10px; }
      .buybtn:hover { background:var(--navy2); color:#fff; }
      .buybtn .pr { color:#e8b23a; }
      .why { margin:0 0 10px; padding-left:20px; font-size:.92rem; }
      .why li { margin-bottom:4px; }
      .keep { font-size:.88rem; color:var(--muted); margin-bottom:8px; }
      .keep strong { color:var(--ink); }
      .bottomline { font-size:.95rem; margin-bottom:4px; }
      .pricenote { font-size:.72rem; color:var(--muted); margin-top:6px; text-align:center; }
      .photocredit { font-size:.72rem; color:var(--muted); margin-top:4px; }
      .spotimg { width:100%; border-radius:10px; display:block; margin:10px 0 4px; }
      .staycard { border:1px solid var(--line); border-radius:10px; padding:12px 14px; margin-bottom:10px; background:var(--surface); }
      .staycard h4 { margin:0 0 4px; font-size:1rem; }
      .staycard p { font-size:.92rem; margin:0 0 6px; }
</style>""")

_ni = _hdd_index.find("/* mobile nav toggle")
_nj = _hdd_index.find("</script>", _ni)
NAVJS = _hdd_index[_ni:_nj]

NAV = [
    ("index.html", "Home"),
    ("lakes.html", "Lakes"),
    ("rivers.html", "Rivers & Creeks"),
    ("species.html", "Fish Species"),
    ("gear.html", "Gear"),
    ("first-trip.html", "First Trip"),
    ("articles.html", "Articles"),
    ("how.html", "How It Works"),
]

BUILT = {"index.html", "lakes.html", "rivers.html", "species.html", "gear.html",
         "best-rod.html", "best-reel.html", "tackle.html", "fish-finders.html",
         "waders.html", "first-trip.html", "how.html", "privacy.html",
         "disclosure.html", "articles.html", "article-winter-fishing-indiana.html",
         "contact.html", "about.html"}

def header(current):
    links = "".join(
        '<a href="%s"%s>%s</a>' % (u, ' aria-current="page"' if u == current else "", label)
        for u, label in NAV if u in BUILT
    )
    return f"""<header class="site">
      <div class="wrap">
        <div class="brandrow">
          <div class="ball" aria-hidden="true"></div>
          <div class="brandname">Hoosier Fishing <span>Directory</span></div>
          <div class="brandsub">Indiana fishing &mdash; lakes, rivers,<br />species, gear &amp; straight answers</div>
        </div>
        <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="topnav">&#9776; Menu</button>
        <nav class="pages" id="topnav" aria-label="Directory pages">{links}</nav>
      </div>
    </header>"""

FOOTER = f"""<footer class="site">
      <div class="wrap">
        <span>Hoosier Fishing Directory &mdash; Indiana fishing lakes, rivers, fish species, and gear guides for anglers of every level.</span>
        <span>Contact: <a href="contact.html">Contact</a> &middot; <a href="mailto:{EMAIL}">{EMAIL}</a> &middot; <a href="https://hoosier-diamond-directory.vercel.app/" target="_blank" rel="noopener">Hoosier Diamond Directory (baseball)</a> &middot; <a href="https://hoosier-softball-diamond-directory.vercel.app/" target="_blank" rel="noopener">Hoosier Softball Diamond Directory</a> &middot; <a href="privacy.html">Privacy Policy</a> &middot; <a href="disclosure.html">Affiliate Disclosure</a></span>
        <span>Listings &amp; prices are typical ranges unless a price is shown, verified before anything goes public. Fishing rules change &mdash; always confirm size and bag limits in the current Indiana DNR Fishing Regulation Guide before you fish.</span>
      </div>
    </footer>"""

def page(filename, title, description, body, extra_head=""):
    html = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
    <meta name="color-scheme" content="light" />
    <link rel="icon" href="monroe-lake-hero.jpg" />
    <title>{title}</title>
    <meta name="description" content="{description}" />
    <link rel="canonical" href="{DOMAIN}/{filename}" />
    <meta property="og:title" content="{title}" />
    <meta property="og:description" content="{description}" />
    <meta property="og:type" content="website" />
    <meta property="og:url" content="{DOMAIN}/{filename}" />
    <meta property="og:image" content="{DOMAIN}/monroe-lake-hero.jpg" />
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,900&family=Public+Sans:wght@400;600;700;800&display=swap" rel="stylesheet" />
    <script defer src="/_vercel/insights/script.js"></script>
{extra_head}{STYLE}
  </head>
  <body>
{header(filename)}
    <main class="wrap">
{body}
    </main>
{FOOTER}
    <script>
{NAVJS}
    </script>
</body>
</html>
"""
    with open(os.path.join(OUT, filename), "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", filename, len(html), "bytes")

def write_raw(filename, content):
    with open(os.path.join(OUT, filename), "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", filename, len(content), "bytes")

def amz(asin):
    return f"https://www.amazon.com/dp/{asin}?tag={TAG}"

def gear_card(tag, name, bestfor, reasons, keep, bottom, asin, price=None, price_note=None):
    """Dec 1 link pattern: award tag, Best for, 2-3 reasons, Keep in mind,
    Bottom line, full-width navy button with price in it (only when verified)."""
    why = "".join(f"<li>{r}</li>" for r in reasons)
    if price:
        btn = f'Check Price on Amazon &mdash; <span class="pr">{price}</span>'
    else:
        btn = "Check Price on Amazon"
    note = price_note or "Check Amazon for the current price."
    return f"""<article class="card pick">
  <div><span class="tag red">{tag}</span></div>
  <h3>{name}</h3>
  <p class="meta">Best for: {bestfor}</p>
  <ul class="why">{why}</ul>
  <p class="keep"><strong>Keep in mind:</strong> {keep}</p>
  <p class="bottomline"><strong>Bottom line:</strong> {bottom}</p>
  <a class="buybtn" href="{amz(asin)}" target="_blank" rel="noopener sponsored">{btn}</a>
  <p class="pricenote">{note}</p>
</article>"""

def quick_picks(rows):
    trs = "".join(
        f'<tr><td>{best}</td><td>{name}</td><td><a href="{amz(asin)}" target="_blank" rel="noopener sponsored">{price}</a></td></tr>'
        for best, name, asin, price in rows)
    return f"""<h2>Quick picks</h2>
<table class="costs">
<thead><tr><th>Best for</th><th>Product</th><th>Price</th></tr></thead>
<tbody>{trs}</tbody>
</table>"""

def prose_page(crumb, title, lede, prose_html):
    return f"""<section class="page active">
        <div class="crumb">{crumb}</div>
        <h1 class="pagetitle">{title}</h1>
        <p class="lede">{lede}</p>
        <div style="height:16px"></div>
        <div class="prose">
{prose_html}
        </div>
      </section>"""

def stay_block(lake, town, stays):
    """stays: list of (name, kind, booking_ss, vrbo_url_or_None, note)."""
    cards = ""
    for name, kind, ss, vrbo, note in stays:
        bk = f"https://www.booking.com/searchresults.html?ss={ss.replace(' ', '+')}%2C+Indiana"
        vrbo_line = f' &middot; <a href="{vrbo}" target="_blank" rel="noopener">Vrbo property &rarr;</a>' if vrbo else ""
        cards += f"""<div class="staycard"><h4>{name}</h4><p>{kind} &mdash; {note}</p><p><a href="{bk}" target="_blank" rel="noopener">Check rates on Booking.com &rarr;</a>{vrbo_line}</p></div>"""
    return f"""<h3>Where to stay near {lake}</h3>
<p>Stay close to the water and fish the first light. Booking.com links below are plain search links for now &mdash; the Booking.com affiliate application is still pending, so they earn the site nothing yet. Vrbo links, where shown, are plain property links until they are converted to tracked Expedia Creator Hub links.</p>
{cards}
<p class="meta">Staying in {town}? <a href="https://www.booking.com/searchresults.html?ss={town.replace(' ', '+')}%2C+Indiana" target="_blank" rel="noopener">Search all stays in {town} on Booking.com &rarr;</a></p>"""

# --- stays: filled from verified research (Booking.com search links; Vrbo
# plain property links until converted to tracked Creator Hub links) --------
# Vrbo prices are Vrbo's own "from $X" quotes as shown Dec 1, 2026 — date
# dependent, not fixed rates. No Vrbo found for Salamonie or Hardy Lake.
# Morse Reservoir stays were not covered in this research pass (follow-up).
STAYS = {
    "Monroe Lake": [
        ("Fourwinds Lakeside Inn & Marina", "Lakeside inn & resort on the lake",
         "Fourwinds Lakeside Inn, Bloomington", "https://www.vrbo.com/9069414ha",
         "Lakeside inn and marina right on Monroe Lake. Also on Vrbo: a Bloomington cabin ~6 mi from the boat launch, from $198/night (as shown Dec 1, 2026)."),
        ("Acorn Resort", "Resort & cabins",
         "Acorn Resort, Bloomington", None,
         "Resort and cabins on the lake's south shore."),
        ("Graduate by Hilton Bloomington", "Hotel in Bloomington",
         "Graduate Bloomington, Bloomington", None,
         "Hotel in downtown Bloomington, ~15 minutes from the Paynetown ramp."),
    ],
    "Patoka Lake": [
        ("French Lick Springs Hotel", "Resort hotel (French Lick Resort)",
         "French Lick Springs Hotel, French Lick", "https://www.vrbo.com/1226758",
         "One of three French Lick Resort hotels. Also on Vrbo: Southern Grace Cabin, ~1 mi from Patoka Lake, from $325/night (as shown Dec 1, 2026)."),
        ("Best Western Plus French Lick", "Hotel in French Lick",
         "Best Western Plus French Lick, French Lick", None,
         "Hotel minutes from the lake's south shore."),
        ("Comfort Suites French Lick", "Hotel in French Lick",
         "Comfort Suites French Lick, French Lick", None,
         "Suites hotel in French Lick, close to the Newton-Stewart ramp."),
    ],
    "Brookville Lake": [
        ("Cobblestone Inn & Suites \u2013 Brookville", "Hotel in Brookville",
         "Cobblestone Inn Brookville, Brookville", "https://www.vrbo.com/3292372",
         "Hotel in Brookville, minutes from the Mounds ramps. Also on Vrbo: Stone Gate Lodge, a 3-bed cabin 4 minutes from the lake, from $305/night (as shown Dec 1, 2026)."),
        ("Stone Gate Vacation Cabins", "Cabin resort",
         "Stone Gate Cabins, Brookville", None,
         "Cabin resort near the lake; Stone Gate Lodge sleeps 12."),
        ("The Hermitage Bed and Breakfast", "B&B in Brookville",
         "Hermitage Bed and Breakfast, Brookville", None,
         "Bed and breakfast in Brookville."),
    ],
    "Lake Wawasee": [
        ("Oakwood Resort", "Lakeside resort",
         "Oakwood Resort, Syracuse", "https://www.vrbo.com/4957032",
         "Lakeside resort on Wawasee's south shore. Also on Vrbo: a 5-bedroom lake house on the Wawasee channel with a private beach, from $393/night (as shown Dec 1, 2026)."),
        ("Brook Pointe Resort", "Resort (rooms + cabin)",
         "Brook Pointe Resort, Syracuse", None,
         "Resort with rooms and a cabin on the lake."),
    ],
    "Lake Maxinkuckee": [
        ("Inn By the Lake", "Boutique inn / B&B in Culver",
         "Inn By the Lake, Culver", "https://www.vrbo.com/2783546",
         "Boutique inn in Culver, a short walk from the lake. Also on Vrbo: a 4-bed Culver house, an 8-minute walk to Lake Maxinkuckee, from $669/night (as shown Dec 1, 2026)."),
        ("The Clemens Vonnegut Jr. House", "Historic vacation home (sleeps 24)",
         "Vonnegut House, Culver", None,
         "Historic vacation home in Culver for big groups."),
    ],
    "Eagle Creek Reservoir": [
        ("Clarion Inn & Suites Northwest", "Hotel in Indianapolis",
         "Clarion Inn Northwest, Indianapolis", "https://www.vrbo.com/4479081",
         "Hotel on the northwest side, near Eagle Creek Park. Also on Vrbo: a 4-bed home near Eagle Creek Park (price not stated on the listing)."),
    ],
    "Geist Reservoir": [
        ("Fairfield by Marriott Inn & Suites Indianapolis Fishers", "Hotel in Fishers",
         "Fairfield Inn Fishers, Fishers", "https://www.vrbo.com/5439183",
         "Hotel on the Fishers side of Geist. Also on Vrbo: a 4-bed McCordsville home within 6 mi of the reservoir, from $257/night (as shown Dec 1, 2026) &mdash; extended-stay oriented."),
        ("Hampton Inn & Suites Indianapolis-Fishers", "Hotel in Fishers",
         "Hampton Inn Fishers, Fishers", None,
         "Hotel in Fishers, minutes from Geist Marina."),
    ],
    "Salamonie Lake": [
        ("Charley Creek Inn", "Historic inn in Wabash",
         "Charley Creek Inn, Wabash", None,
         "Historic inn in downtown Wabash, ~20 minutes from the Dora ramp."),
        ("Hampton Inn Wabash", "Hotel in Wabash",
         "Hampton Inn Wabash, Wabash", None,
         "Hotel in Wabash, close to Salamonie and Mississinewa."),
        ("Holiday Inn Express Wabash", "Hotel in Wabash",
         "Holiday Inn Express Wabash, Wabash", None,
         "Hotel in Wabash."),
    ],
    "Mississinewa Lake": [
        ("Best Western Circus City Inn", "Hotel in Peru",
         "Best Western Circus City Inn, Peru", "https://www.vrbo.com/4087806",
         "Hotel in Peru, near the Miami ramp. Also on Vrbo: Country Quaint near Mississinewa Lake, 10 minutes from the reservoir with room for a boat and trailer, from $164/night (as shown Dec 1, 2026)."),
        ("Knights Inn Peru", "Motel in Peru",
         "Knights Inn Peru, Peru", None,
         "Motel in Peru, budget option near the lake."),
    ],
    "Hardy Lake": [
        ("Holiday Inn Express & Suites Scottsburg", "Hotel in Scottsburg",
         "Holiday Inn Express Scottsburg, Scottsburg", None,
         "Hotel in Scottsburg, ~15 minutes from Hardy Lake."),
        ("Hampton Inn & Suites Scottsburg", "Hotel in Scottsburg",
         "Hampton Inn Scottsburg, Scottsburg", None,
         "Hotel in Scottsburg."),
    ],
    "Lake Lemon": [
        ("Scenic View Lodge", "Lodge / vacation rental on Hwy 446",
         "Scenic View Lodge, Bloomington", "https://www.vrbo.com/en-ca/cottage-rental/p4232745",
         "Lodge on Hwy 446 near the lake. Also on Vrbo: a lake-front home in Unionville, a 1-minute walk to Lake Lemon (price not stated on the listing)."),
        ("Holiday Inn Bloomington", "Hotel in Bloomington",
         "Holiday Inn Bloomington, Bloomington", None,
         "Hotel in Bloomington, ~20 minutes from Riddle Point Park."),
        ("Hampton Inn Bloomington", "Hotel in Bloomington",
         "Hampton Inn Bloomington, Bloomington", None,
         "Hotel in Bloomington."),
    ],
}

STAY_TOWNS = {"Monroe Lake": "Bloomington", "Patoka Lake": "French Lick",
              "Brookville Lake": "Brookville", "Lake Wawasee": "Syracuse",
              "Lake Maxinkuckee": "Culver", "Eagle Creek Reservoir": "Indianapolis",
              "Geist Reservoir": "Fishers", "Salamonie Lake": "Wabash",
              "Mississinewa Lake": "Peru", "Hardy Lake": "Scottsburg",
              "Lake Lemon": "Bloomington"}
def home_body():
    return """<section class="page active" data-page="home">
        <div class="hero">
          <img src="monroe-lake-hero.jpg" alt="Aerial view of Monroe Lake, Indiana's largest inland lake, in fall" />
          <div class="overlay">
            <h1>Every Indiana fishing answer, in one place.</h1>
            <p>Lakes worth the drive, rivers worth wading, species worth chasing, and gear that fits a beginner's budget &mdash; written for anglers, not marketers.</p>
        <div class="searchbar" role="search">
          <input type="search" id="homesearch" placeholder="Search the directory &mdash; try &ldquo;Monroe&rdquo;, &ldquo;walleye&rdquo;, &ldquo;first trip&rdquo;&hellip;" aria-label="Search the directory" />
          <button class="btn" id="homesearchbtn" type="button">Search</button>
        </div>
          </div>
        </div>
        <p class="photocredit">Photo: Monroe Lake aerial, Oct 2019 &mdash; Doc Searls, CC BY 2.0, via Wikimedia Commons.</p>

        <div class="quicklinks" aria-label="Popular searches">
          <span>Popular:</span>
          <a href="lakes.html">Lakes</a>
          <a href="rivers.html">Rivers</a>
          <a href="species.html">Walleye</a>
          <a href="best-rod.html">Best rod</a>
          <a href="first-trip.html">First trip</a>
          <a href="fish-finders.html">Fish finders</a>
        </div>
        <div id="searchresults"></div>

        <div class="feature" aria-label="Featured: Monroe Lake">
          <div>
            <h2>Featured spot: Monroe Lake</h2>
            <p><strong>Indiana's largest inland lake</strong> &mdash; 10,750 acres southeast of Bloomington, with crappie, largemouth bass, bluegill, catfish, walleye and hybrid striped bass. Nine or more boat ramps, shore fishing at the Paynetown causeway in spring, and catfish below the dam. If you fish one Indiana lake this year, start here.</p>
          </div>
          <div class="cta">
            <a class="btn light" href="lakes.html" style="text-decoration:none; display:inline-flex; align-items:center;">See all 12 lakes</a>
          </div>
        </div>

        <section class="block">
          <h2>Start here</h2>
          <p class="sub">The first pages of the fishing directory &mdash; lakes, rivers, species and gear guides, added one verified page at a time.</p>
          <div class="tiles" id="hometiles"></div>
          <p class="golinks">More: <a href="lakes.html">Lakes</a> &middot; <a href="rivers.html">Rivers &amp; Creeks</a> &middot; <a href="species.html">Fish Species</a> &middot; <a href="gear.html">Gear</a> &middot; <a href="first-trip.html">First Trip</a> &middot; <a href="articles.html">Articles</a> &middot; <a href="how.html">How It Works</a></p>
        </section>

        <div class="stats" aria-label="Directory at a glance">
          <div><strong>12</strong><span>fishing lakes</span></div>
          <div><strong>9</strong><span>rivers &amp; creeks</span></div>
          <div><strong>10</strong><span>fish species covered</span></div>
          <div><strong>5</strong><span>gear guides</span></div>
        </div>

      </section>"""

def home_script(pages):
    entries = ",\n        ".join(
        '{ id: "%s", url: "%s", label: "%s", title: "%s", blurb: "%s", keys: "%s" }'
        % (p["id"], p["url"], p["label"], p["title"], p["blurb"], p["keys"])
        for p in pages)
    featured = ["lakes", "rivers", "species", "best-rod", "first-trip", "how"]
    featured = [f for f in featured if any(p["id"] == f for p in pages)]
    fmeta = {
        "lakes": ("Lakes", "12 lakes \u00b7 Updated Dec 2026"),
        "rivers": ("Rivers", "9 rivers & creeks \u00b7 Updated Dec 2026"),
        "species": ("Species", "10 species \u00b7 Updated Dec 2026"),
        "best-rod": ("Gear", "Beginner rods \u00b7 Updated Dec 2026"),
        "first-trip": ("First Trip", "License & kit \u00b7 Updated Dec 2026"),
        "how": ("About", "How this site runs \u00b7 Updated Dec 2026"),
    }
    fmeta_js = ",\n        ".join(
        '"%s": { eyebrow: "%s", meta: "%s" }' % (fid, fmeta[fid][0], fmeta[fid][1])
        for fid in featured)
    return f"""
    <script>
      var PAGES = [
        {entries}
      ];
      var tiles = document.getElementById("hometiles");
      var FEATURED = {featured!r}.map(function (x) {{ return x; }});
      var FMETA = {{
        {fmeta_js}
      }};
      FEATURED.forEach(function (id) {{
        var p = PAGES.filter(function (x) {{ return x.id === id; }})[0];
        if (!p) return;
        var a = document.createElement("a");
        a.className = "tile"; a.href = p.url;
        a.innerHTML = '<span class="eyebrow"></span><span class="t"></span><span class="d"></span><span class="meta"></span>';
        a.querySelector(".eyebrow").textContent = FMETA[id].eyebrow;
        a.querySelector(".t").textContent = p.title.replace(" | Hoosier Fishing Directory", "");
        a.querySelector(".d").textContent = p.blurb;
        a.querySelector(".meta").textContent = FMETA[id].meta;
        tiles.appendChild(a);
      }});
      function runSearch() {{
        var q = document.getElementById("homesearch").value.trim().toLowerCase();
        var box = document.getElementById("searchresults");
        box.innerHTML = "";
        if (!q) return;
        var hits = PAGES.filter(function (p) {{
          return p.id !== "home" && (p.title + " " + p.blurb + " " + p.keys).toLowerCase().indexOf(q) !== -1;
        }});
        if (!hits.length) {{
          box.innerHTML = '<div class="empty">No page matches &ldquo;' + q.replace(/</g, "&lt;") + '&rdquo; yet &mdash; that search is exactly the kind of page this site adds next.</div>';
          return;
        }}
        var wrap = document.createElement("div");
        wrap.className = "tiles";
        hits.forEach(function (p) {{
          var a = document.createElement("a");
          a.className = "tile"; a.href = p.url;
          a.innerHTML = '<span class="t"></span><span class="d"></span>';
          a.querySelector(".t").textContent = p.title.replace(" | Hoosier Fishing Directory", "");
          a.querySelector(".d").textContent = p.blurb;
          wrap.appendChild(a);
        }});
        box.appendChild(wrap);
      }}
      document.getElementById("homesearchbtn").addEventListener("click", runSearch);
      document.getElementById("homesearch").addEventListener("keydown", function (e) {{ if (e.key === "Enter") runSearch(); }});
    </script>"""

# --- lakes ------------------------------------------------------------------
# Sources: Indiana DNR fish surveys and property pages (in.gov), US Army Corps,
# Visit Indiana. Full source list in README.md. Figures are the most recent
# DNR survey figures; where sources conflicted, the conflicting claim was left out.
LAKES = [
    dict(name="Monroe Lake", area="Monroe & Brown counties, ~10 mi SE of Bloomington",
         acres="10,750 acres &mdash; Indiana's largest inland lake",
         species="Crappie, largemouth / spotted / smallmouth bass, bluegill, channel & flathead catfish, walleye & hybrid striped bass (stocked annually)",
         access="9&ndash;11 boat ramps &mdash; Paynetown, Fairfax, Cutright and Allens Creek state recreation areas, Hardin Ridge, Pine Grove, Moore's Creek. $7/vehicle at Paynetown & Fairfax; $5 at Hardin Ridge; others free.",
         shore="Paynetown causeway is a spring crappie hotspot; the dam area is good for catfish.",
         note="No outboard restriction. The upper basin above the Salt Creek Causeway is idle-speed only.",
         img="monroe-lake-hero.jpg", credit="Aerial of Monroe Lake, Oct 2019 &mdash; Doc Searls, CC BY 2.0, via Wikimedia Commons.",
         src="https://www.in.gov/dnr/fish-and-wildlife/files/fmp/fw-MonroeLake_Monroe_ST_2022.pdf"),
    dict(name="Patoka Lake", area="Crawford, Dubois & Orange counties, near French Lick and Jasper",
         acres="8,800 acres &mdash; Indiana's second-largest reservoir",
         species="Largemouth & spotted bass, crappie, bluegill, channel & flathead catfish; walleye, hybrid & striped bass stocked annually; occasional muskie",
         access="10 concrete ramps plus 1 unimproved &mdash; Newton-Stewart (main, marina), Walls, Lick Fork, South Lick Fork, Jackson Creek, Fisherman Camp.",
         shore="Shore access at the state recreation areas; the marina area fishes well for crappie in spring.",
         note="Lake-specific rule: 15-inch minimum on largemouth bass.",
         img="patoka-lake.jpg", credit="Patoka Lake &mdash; Sarah Ewart, CC BY-SA 3.0, via Wikimedia Commons.",
         src="https://www.in.gov/dnr/fish-and-wildlife/files/fmp/fw-Patoka_Lake_2019-Dubois-2024-ST-OSR-Angler-1.pdf"),
    dict(name="Brookville Lake", area="Franklin & Union counties, near Brookville",
         acres="5,260 acres, up to 82 ft deep",
         species="Walleye (the premier fishery here), white bass, largemouth & smallmouth bass, channel catfish, white crappie; muskie & striped bass stocked",
         access="Around 10 boat ramps, including Mounds and Quakertown state recreation areas and Garr Hill.",
         shore="Shore fishing at the state recreation areas; the tailwater below the dam is a trout fishery.",
         note="Muskie have been stocked since 1974, and past state records over 30 lb came from this lake.",
         img="brookville-lake-dam.jpg", credit="Brookville Lake Dam from the east overlook &mdash; Wilson44691, public domain, via Wikimedia Commons.",
         src="https://www.in.gov/dnr/fish-and-wildlife/files/fmp/fw-Brookville_Lake_2022-Franklin-ST-2024-OSR-Angler-25.pdf"),
    dict(name="Geist Reservoir", area="Hamilton, Marion & Hancock counties, Fishers / NE Indianapolis",
         acres="1,890 acres",
         species="Largemouth bass, crappie, bluegill, channel catfish, white bass",
         access="Geist Marina (Olio Rd), Geist Waterfront Park, and the Fall Creek Rd ramp.",
         shore="The 96th St causeway riprap and the dam area are the best bank spots.",
         note="Owned by Citizens Energy Group. Open horsepower, with idle zones at the Olio Rd causeway, Fall Creek Rd bridge, Devil's Elbow, the Sailing Club harbor, Cocktail Cove, and within 300 ft of the spillway.",
         img=None, credit=None,
         src="https://www.in.gov/nrc/files/Item_8_NRC_July_2024.pdf"),
    dict(name="Eagle Creek Reservoir", area="Marion County, Indianapolis (Eagle Creek Park)",
         acres="1,350 acres, up to 45 ft deep",
         species="White crappie (one of the state's best), channel catfish, largemouth bass, bluegill; walleye only when surplus are available",
         access="42nd St ramp on Dandy Trail for trailered boats ($5/day or $20 annual); car-top launch at the Earth Discovery Center.",
         shore="A fishing pier plus extensive bank access inside Eagle Creek Park.",
         note="10 hp limit; boats 8&ndash;26 ft. Muskie stocking was suspended in 2019.",
         img="eagle-creek-reservoir.jpg", credit="Aerial of Eagle Creek Reservoir &mdash; ComplexRational, CC BY-SA 4.0, via Wikimedia Commons.",
         src="https://www.in.gov/dnr/fish-and-wildlife/files/fmp/fw-Eagle_Creek_Reservoir_2019-Marion-2025-OSR-Angler-3.pdf"),
    dict(name="Lake Wawasee", area="Kosciusko County, near Syracuse and North Webster",
         acres="3,410 acres &mdash; Indiana's largest natural lake",
         species="Largemouth bass, northern pike, bluegill, redear, yellow perch; also walleye, crappie and smallmouth bass",
         access="Wawasee state recreation area (north shore) and the Syracuse public launch (south); no launch fee.",
         shore="Limited &mdash; most shoreline is private. Fish the state recreation area, the Syracuse launch, and Crow Creek.",
         note="No outboard restriction and no state lake permit required.",
         img="lake-wawasee.jpg", credit="Lake Wawasee public access area, southern tip &mdash; Chris Light, CC BY-SA 4.0, via Wikimedia Commons.",
         src="https://www.indianafishing.guide/guides/lake-wawasee-fishing-guide/"),
    dict(name="Lake Maxinkuckee", area="Marshall County, near Culver",
         acres="1,910 acres, up to 86 ft deep",
         species="Walleye, largemouth & smallmouth bass, bluegill, crappie, yellow perch",
         access="One DNR-mapped ramp &mdash; the Tri-County Fish & Wildlife Area ramp, concrete with a fishing pier, courtesy dock and restrooms; no fee.",
         shore="The fishing pier at the ramp; most of the rest of the shoreline is private.",
         note="Walleye were stocked in October 2026 (18,540 fingerlings). Natural lake, no permit required.",
         img=None, credit=None,
         src="https://statefishingspots.com/indiana/lakes/lake-maxinkuckee/"),
    dict(name="Morse Reservoir", area="Hamilton County, near Cicero and Noblesville, ~20 mi N of Indianapolis",
         acres="1,500 acres, ~35 mi of shoreline",
         species="Largemouth & smallmouth bass, crappie, bluegill, channel & flathead catfish, hybrid stripers, walleye, white bass",
         access="Morse Lake Marina (3-lane concrete, fee), Morse Park & Beach (carry-in, free), Red Bridge Park, Carrigan Rd.",
         shore="Morse Park & Beach near the dam is the main bank spot.",
         note="Owned by Citizens Energy. Open horsepower, with idle zones north of 236th St, at Carrigan Rd and Little Chicago Rd, in the upper arms, and within 300 ft of the spillway.",
         img=None, credit=None,
         src="https://www.indianafishing.guide/lakes/morse-reservoir/"),
    dict(name="Salamonie Lake", area="Huntington, Wabash & Grant counties, near Andrews and Wabash",
         acres="2,855 acres (2,665 at summer pool)",
         species="White crappie (excellent year-round, including ice fishing), channel catfish, walleye (fingerlings stocked annually), white bass, largemouth bass, bluegill, redear",
         access="5 concrete ramps &mdash; Dora, Lost Bridge East/West, Mt. Etna, Mt. Hope &mdash; plus the Pirates Cove marina. Dora is the deepest and the only ramp usable through December at winter pool.",
         shore="SR 105 causeway, the marina cove, Majenica Creek bridge, CR 750 E, the Dora cul-de-sac and CR 680 E. Ice fishing late December to late February at the causeway, Dora&ndash;New Holland and the beach.",
         note="An Army Corps lake &mdash; levels fluctuate widely February to April, and driftwood can be heavy late April to early June. Ten property ponds are electric-motors only.",
         img=None, credit=None,
         src="https://www.in.gov/dnr/state-parks/parks-lakes/salamonie-lake/salamonie-lake-fishing"),
    dict(name="Mississinewa Lake", area="Miami, Wabash & Grant counties, near Peru",
         acres="3,180 acres",
         species="White crappie (the most abundant fish here, to 13.4 in), bluegill, largemouth bass, channel catfish; walleye & saugeye stocked",
         access="4 state recreation areas &mdash; Miami, Red Bridge, Frances Slocum and Pearson Mill &mdash; with a marina at Miami and a fishing pier.",
         shore="Shore fishing at the state recreation areas; the tailwater below the dam is strong for spring walleye and saugeye.",
         note="An Army Corps lake with no outboard restrictions. A DNR lake permit is required.",
         img=None, credit=None,
         src="https://www.in.gov/dnr/fish-and-wildlife/files/fmp/fw-Mississinewa_Lake_2024_Miami_2024-OSR-Angler-65.pdf"),
    dict(name="Hardy Lake", area="Scott & Jefferson counties, ~6 mi E of Austin, near Scottsburg",
         acres="741 acres, up to 38 ft deep &mdash; the smallest state-managed reservoir",
         species="Largemouth bass, black crappie, bluegill, redear (which grow best here); hybrid & striped bass stocked annually; tiger muskie present",
         access="4 ramps, including the Wooster kayak/canoe ramp.",
         shore="2 fishing piers plus the dam.",
         note="Lake-specific rule: 9-inch minimum on crappie (Hardy and Dogwood only). Check the current motor rules at the property before you go &mdash; DNR sources differ on them.",
         img=None, credit=None,
         src="https://www.in.gov/dnr/fish-and-wildlife/files/fmp/fw-HardyLake_Scott_ST_2022.pdf"),
    dict(name="Lake Lemon", area="Monroe & Brown counties, ~10 mi NE of Bloomington (Unionville)",
         acres="1,650 acres, ~25 mi of shoreline, average depth 10 ft",
         species="Largemouth & yellow bass, bluegill, crappie, channel & flathead catfish",
         access="Riddle Point Park (southwest shore, 1-lane concrete ramp) and Lake Lemon Marina (north shore, rentals). A launch permit is required at each.",
         shore="25 miles of shoreline, with the best bank access at Riddle Point Park.",
         note="Boat size limit: 30 ft.",
         img=None, credit=None,
         src="https://visitindiana.in.gov/listing/lake-lemon/1679/"),
]

def lakes_body():
    cards = ""
    for L in LAKES:
        img = f'<img class="spotimg" src="{L["img"]}" alt="{L["name"]}" /><p class="photocredit">Photo: {L["credit"]}</p>' if L["img"] else ""
        stays = stay_block(L["name"], STAY_TOWNS.get(L["name"], ""), STAYS[L["name"]]) if L["name"] in STAYS else ""
        eats = eat_block(L["name"], EATS[L["name"]]) if L["name"] in EATS else ""
        cards += f"""<article class="card">
          <h3>{L["name"]}</h3>
          <p class="meta">{L["area"]} &middot; {L["acres"]}</p>
          {img}
          <p><strong>Species:</strong> {L["species"]}.</p>
          <p><strong>Boat ramps:</strong> {L["access"]}</p>
          <p><strong>Shore fishing:</strong> {L["shore"]}</p>
          <p><strong>Good to know:</strong> {L["note"]}</p>
          <p class="meta">Source: <a href="{L["src"]}" target="_blank" rel="noopener">Indiana DNR / property source</a></p>
          {stays}
          {eats}
        </article>
"""
    gear = gear_block_lakes()
    return f"""<section class="page active">
        <div class="crumb">Where to fish</div>
        <h1 class="pagetitle">Indiana fishing lakes</h1>
        <p class="lede">Twelve verified Indiana lakes &mdash; reservoirs and natural lakes, north to south &mdash; with the species, ramps, shore access and rules that actually matter. Every lake below was checked against an Indiana DNR survey, a DNR property page, or a park source. Fishing rules change; confirm size and bag limits in the current DNR Fishing Regulation Guide before you fish.</p>
        <div style="height:16px"></div>
        <div class="grid">
{cards}
        </div>
        <div style="height:24px"></div>
        {gear}
        <p class="affnote">Prices as seen on the dates noted on each card. Links earn us a small commission at no extra cost to you &mdash; see our <a href="disclosure.html">Affiliate Disclosure</a>.</p>
      </section>"""

def gear_block_lakes():
    """The ported play: the likely top-traffic hub page carries a full gear block."""
    items = [
        ("Ugly Stik GX2 Spinning Combo, 6'6\"", "Best overall starter combo", "B0D155SHMK", None,
         "One-box rod + reel, famously tough Clear Tip, 6'6\" Medium handles panfish to bass from the bank.",
         "Price varies by variant &mdash; check Amazon for the current price."),
        ("Daiwa Crossfire LT Spinning Reel, 2000", "Best value reel", "B07VDN7X7F", "$29.20",
         "Lightweight LT design, smooth Digigear, under $30.",
         "Price seen Nov 30, 2026."),
        ("PLUSINNO Fishing Lures, 137-Piece Tackle Box", "Best starter kit", "B0CT25MCP5", "About $17",
         "One $17 box covers crankbaits, spoons, hooks and weights &mdash; an instant starter kit.",
         "Price seen at ~$17; check Amazon for the current price."),
        ("Garmin Striker 4 Fish Finder with Transducer", "Best starter fish finder", "B017NI17HQ", "$119.99",
         "Cheapest real GPS + CHIRP finder; small and simple, perfect for a kayak or jon boat.",
         "Price seen Nov 19, 2026 (was $159.99)."),
        ("TIDEWE Bootfoot Chest Waders", "Best budget waders", "B0779Q787S", "$59.99",
         "Cheapest full bootfoot wader &mdash; no separate boots to buy, light, and the best-selling budget wader on Amazon.",
         "Price seen Nov 24, 2026."),
    ]
    cards = ""
    for name, bestfor, asin, price, why, note in items:
        btn = f'Check Price on Amazon &mdash; <span class="pr">{price}</span>' if price else "Check Price on Amazon"
        cards += f"""<article class="card pick">
  <div><span class="tag red">{bestfor}</span></div>
  <h3>{name}</h3>
  <p>{why}</p>
  <a class="buybtn" href="{amz(asin)}" target="_blank" rel="noopener sponsored">{btn}</a>
  <p class="pricenote">{note}</p>
</article>"""
    return f"""<h2>Gear for a day on the lake</h2>
<p>The five things lake anglers actually buy first &mdash; the same picks from the site's gear guides. A rod and reel, a reel that won't fight you, a tackle box, a finder for the boat, and waders for the bank.</p>
<div class="grid">
{cards}
</div>
<p class="golinks">Full guides: <a href="best-rod.html">Best Rod</a> &middot; <a href="best-reel.html">Best Reel</a> &middot; <a href="tackle.html">Tackle Kit</a> &middot; <a href="fish-finders.html">Fish Finders</a> &middot; <a href="waders.html">Waders</a></p>"""

# --- eats: verified mom-and-pop restaurants only; plain links, no affiliate --
# Only restaurants whose own website/Facebook page was OPENED and confirmed
# operating on Dec 1, 2026 are listed. Search-only candidates (Pizza Pete,
# Cafe Max, Root Beer Stand, Nick's Kitchen, Dutch Cafe, 752 Cafe, Santa Fe,
# Porthole Inn, Yellow Cat, Alice's, Mr. Dave's, Taqueria El Puesto, Triple XXX)
# are left OUT until their own page is opened in a daily-growth run.
# Excluded as closed/dead: Blue River Cafe Milltown (permanently closed),
# Squealers Indianapolis 86th St (conflicting closed/open), Channel Marker
# Wawasee (domain now serves an unrelated blog).
EATS = {
    "Monroe Lake": [
        ("Scenic View Restaurant", "Bloomington", "4600 S State Rd 446, Bloomington, IN",
         "Family-owned brunch restaurant overlooking Lake Monroe, signature Bloody Marys",
         "https://scenicviewbloomington.com/", None),
        ("Cabin Restaurant & Lounge", "Bloomington", "4015 S State Hwy 446, Bloomington, IN",
         "Hearty comfort-food bar & grill with live music, ~1.7 mi from the lake",
         "http://cabinrestaurant446.com/", None),
    ],
    "Patoka Lake": [
        ("33 Brick Street", "French Lick", "480 S Maple St, French Lick, IN 47432",
         "Locally/family-owned sports bar & grill, Larry Bird memorabilia, steaks, burgers, hand-breaded fish",
         "https://www.facebook.com/33BrickStreet/", "french-lick"),
        ("Chilitos Mexican Grill", "Birdseye", "16 S State Road 145, Birdseye, IN 47513",
         "Authentic Mexican, closest non-resort option to Patoka's south shore",
         "https://chilitosmexgrill.com/", None),
    ],
    "Brookville Lake": [
        ("Nixie's Burgers", "Brookville", "563 Main St, Brookville, IN",
         "Retro burger joint in town since 1939, ribeye sandwich, hand-cut fries",
         "http://nixiesburgers.com/", None),
    ],
    "Geist Reservoir": [
        ("Wolfies Grill \u2014 Geist", "Indianapolis", "11699 Fall Creek Rd, Indianapolis, IN 46256",
         "Lakeside American grill/sports bar right on Geist, live music, raw bar, pork tenderloin",
         "https://www.wolfiesgrill.com/geist", None),
        ("The HC Tavern + Kitchen", "Fishers", "9709 E 116th St, Fishers, IN",
         "Classic American grill, St. Elmo shrimp cocktail",
         "https://www.atthehc.com/", None),
    ],
    "Eagle Creek Reservoir": [
        ("Rick's Cafe Boatyard", "Indianapolis", "4050 Dandy Trail, Indianapolis, IN 46254",
         "The only waterfront restaurant in Indianapolis, on Eagle Creek Reservoir; seafood, steaks, patio/marina",
         "http://www.ricksboatyard.com/", None),
    ],
    "Lake Wawasee": [
        ("The Frog Tavern", "Syracuse", "1116 S Harkless Dr, Syracuse, IN",
         "Lakeside institution since 1932, boat-in dining, tenderloin, live bands",
         "http://www.thefrogtavern.com/", None),
        ("Sleepy Owl Supper Club", "Syracuse", "11374 IN-13, Syracuse, IN 46567",
         "Lake-front supper club, prime rib, broasted chicken, tenderloin",
         "http://www.sleepyowlrestaurant.com/", None),
    ],
    "Morse Reservoir": [
        ("Bronko's Pizza", "Cicero", "90 W Jackson St, Cicero, IN 46034",
         "Small Chicago-style pizza & sandwich shop since 1964",
         "http://www.bronkosofcicero.com/", None),
        ("Pizza Harbour", "Noblesville", "20813 Hague Rd, Noblesville, IN 46062",
         "Locally owned since 2002, near Morse Reservoir; dill pickle pizza",
         "https://pizzaharbour.com/", None),
    ],
    "Salamonie Lake": [
        ("The Fried Egg", "Wabash", "1319 N Cass St, Wabash, IN 46992",
         "Family-owned breakfast/brunch diner, cinnamon roll pancakes",
         "https://thefriedeggrestaurant.com/", "wabash"),
    ],
    "Mississinewa Lake": [
        ("Gabriel's Pancake House", "Peru", "101 N Broadway St, Peru, IN 46970",
         "Downtown breakfast diner, cinnamon roll pancakes, skillets, open daily",
         "https://gabrielspancakehouse.com/", None),
    ],
    "White River, West Fork": [
        ("Shapiro's Delicatessen", "Indianapolis", "808 S Meridian St, Indianapolis, IN 46225",
         "Century-old kosher-style deli downtown, near White River State Park",
         "https://shapiros.com/", None),
    ],
    "Tippecanoe River": [
        ("One Eyed Jack's", "Winamac", "124 N Market St, Winamac, IN",
         "Downtown bar & grill famous for its giant hand-breaded pork tenderloin",
         "http://oneeyedjackswinamac.com/", None),
    ],
    "St. Joseph River": [
        ("Nick's Patio", "South Bend", "1710 N Ironwood Dr, South Bend, IN",
         "Michiana landmark 35+ years, 24-hour diner, breakfast all day",
         "http://www.nickspatio.com/", None),
    ],
    "Maumee River": [
        ("Lunch Box Cafe", "Fort Wayne", "8814 Coldwater Rd, Fort Wayne, IN",
         "Family-run diner, breaded pork tenderloin, 25+ flavours of homemade pie",
         "http://www.lunchboxcafefw.com/", None),
    ],
    "Sugar Creek": [
        ("The Neighborhood Cafe", "Crawfordsville", "205 Waynetown Rd, Crawfordsville, IN",
         "Casual breakfast/lunch cafe, full-stack pancakes, jalape\u00f1o burger",
         "https://neighborhoodcafe205.wixsite.com/my-site", None),
    ],
    "Blue River": [
        ("Frederick's Cafe & Grill", "Corydon", "400 N Capitol Ave, Corydon, IN 47112",
         "Historic downtown diner (est. 1946), biscuits & gravy, pork tenderloin",
         "http://frederickscafe.com/", "corydon"),
    ],
}
WEEKENDS = "https://hoosier-small-town-weekends.vercel.app"

def eat_block(lake, eats):
    """eats: list of (name, town, address, what, link, weekends_town_or_None)."""
    items = ""
    for name, town, addr, what, link, wk in eats:
        wk_line = f' &middot; <a href="{WEEKENDS}/{wk}.html">Weekend guide to {town}</a>' if wk else ""
        items += f"""<div class="staycard"><h4>{name}</h4><p>{what} &mdash; {addr}, {town}.</p><p><a href="{link}" target="_blank" rel="noopener">{name} &rarr;</a>{wk_line}</p></div>"""
    return f"""<h3>Where to eat nearby</h3>
<p>Small-town spots within a short drive of the water &mdash; no chains, no affiliate, just good places to eat after a morning on the lake.</p>
{items}"""

def eat_line(eats):
    """One nearby spot on a river card."""
    if not eats:
        return ""
    name, town, addr, what, link, wk = eats[0]
    wk_line = f' &middot; <a href="{WEEKENDS}/{wk}.html">Weekend guide to {town}</a>' if wk else ""
    return f"""<p><strong>Where to eat nearby:</strong> <a href="{link}" target="_blank" rel="noopener">{name}</a> &mdash; {what}, {addr}, {town}.{wk_line}</p>"""

# --- rivers -----------------------------------------------------------------
RIVERS = [
    dict(name="Wabash River", area="Lafayette to Terre Haute and beyond",
         species="Channel & flathead catfish, smallmouth bass, white bass, walleye, sauger, drum",
         access="Davis Ferry Park, Lafayette (top bank spot &mdash; a deep hole below the I-65 bridge holds trophy flatheads); Granville Bridge ramp, West Lafayette; Fairbanks Park, Terre Haute; Prophetstown State Park at the Tippecanoe confluence; Wabash River Conservation Area in Parke, Vermillion and Vigo counties (electric motors only on that property).",
         seasonal="Summer nights for flatheads; spring for walleye and sauger.",
         img="wabash-river.jpg", credit="Wabash River, Indiana &mdash; Ken Lund, CC BY-SA 2.0, via Wikimedia Commons.",
         src="https://secure.in.gov/dnr/fish-and-wildlife/properties/wabash-river-conservation-area"),
    dict(name="White River, East Fork", area="Columbus to Shoals, southern Indiana",
         species="Smallmouth & spotted bass (upper river); flathead catfish lower down (routinely 20+ lb, with 40+ lb fish every season), channel catfish, gar, sauger",
         access="Columbus (Driftwood/Flatrock confluence), Brownstown, Medora, Bedford, Williams Dam in Lawrence County (one of the best stretches in the system), Shoals.",
         seasonal="Spring for smallmouth; summer nights for catfish.",
         img=None, credit=None,
         src="https://www.indianafishing.guide/guides/white-river-fishing-indiana/"),
    dict(name="White River, West Fork", area="Muncie through Indianapolis to Spencer",
         species="Smallmouth bass (12&ndash;16 in average, to 4 lb), channel & flathead catfish",
         access="Broad Ripple and downtown Indianapolis (White River Greenway, Riverside Park, White River State Park); Martinsville to Spencer (prime smallmouth; Gosport); Spencer Public Fishing Site (SR 43/46); ramps at Burnett Landing, Elnora, Gosport, Henderson Bridge, Spencer and Worthington; Southwestway Park; Potter's Bridge Park at Noblesville.",
         seasonal="Typically wadeable June to October; smallmouth peak in spring and fall. Fish consumption advisories are in effect for parts of the Marion County stretch &mdash; check the DNR advisory before keeping fish there.",
         img=None, credit=None,
         src="https://www.indianafishing.guide/guides/white-river-fishing-indiana/"),
    dict(name="Tippecanoe River", area="Winamac to Lafayette, ~182 mi",
         species="Smallmouth bass (Indiana's premier smallmouth river), walleye, white bass, channel catfish, rock bass",
         access="Tippecanoe River State Park (Winamac); the Oakdale Dam tailwater below Monticello (best smallmouth and walleye); the Norway Dam tailrace (walleye); Battle Ground; Prophetstown State Park; Heron Bay.",
         seasonal="September and October are peak smallmouth; spring walleye at the dams. Flows below the dams change rapidly with releases. The dams create Lakes Freeman and Shafer.",
         img="tippecanoe-river.jpg", credit="Tippecanoe River through Norway, Indiana &mdash; Chris Light, CC BY-SA 4.0, via Wikimedia Commons.",
         src="https://www.indianafishing.guide/guides/best-fishing-spots-near-lafayette/"),
    dict(name="St. Joseph River", area="South Bend and Mishawaka (Lake Michigan tributary)",
         species="Steelhead, Chinook & coho salmon, smallmouth bass (May&ndash;October), walleye, pike, muskie",
         access="East Race Waterway, downtown South Bend; Twin Branch Dam, Mishawaka (upstream barrier; Riverwalk, Central Park Boat Launch); Riverside Trail (Mishawaka/Granger); Riverside Park; St. Patrick's County Park.",
         seasonal="Salmon in fall; steelhead late fall through spring; fish ladders open the lower 63 miles.",
         img=None, credit=None,
         src="https://www.indianafishing.guide/guides/best-fishing-spots-near-south-bend/"),
    dict(name="Maumee River", area="Fort Wayne to the Ohio line, ~24 mi in Indiana",
         species="Walleye, sauger, smallmouth bass, channel catfish, white bass",
         access="North River Road parks and the Maumee Pathway in east Fort Wayne; Hosey Dam below Anthony Blvd (the hottest walleye spot &mdash; DNR electrofishing found almost one walleye per minute); steep banks near the bridge, or by boat from a ramp about 5 miles down River Rd; New Haven.",
         seasonal="The spring walleye run from Ohio peaks March to April; the fall feed is a second, less-crowded season.",
         img=None, credit=None,
         src="https://www.indianafishing.guide/guides/best-fishing-spots-near-fort-wayne/"),
    dict(name="Sugar Creek", area="Crawfordsville through Shades and Turkey Run state parks",
         species="Smallmouth bass (Indiana's premier smallmouth stream; 3&ndash;4 lb realistic, occasional 5 lb), rock bass, channel catfish, suckers",
         access="Shades State Park to Turkey Run State Park (the classic 5&ndash;8 mi float); Crawfordsville to Shades (wade-friendly); Deer's Mill Covered Bridge; Sugar Creek Conservation Area, Parke County (electric motors only).",
         seasonal="Best late spring to early fall, with a fall feed-up. Low, clear late-summer water makes fish wary. Class I water.",
         img="sugar-creek-turkey-run.jpg", credit="Sugar Creek in Turkey Run State Park &mdash; Daniel Schwen, CC BY-SA 4.0, via Wikimedia Commons.",
         src="https://www.in.gov/dnr/fish-and-wildlife/properties/sugar-creek-conservation-area"),
    dict(name="Blue River", area="Fredericksburg to Milltown, Harrison and Crawford counties",
         species="Smallmouth bass (the main draw; slightly smaller than Sugar Creek and Tippecanoe fish), rock bass, longear, channel catfish, sauger (Milltown)",
         access="Fredericksburg to Milltown (the most popular float); Milltown Dam (public, portage); Rothrock Mill (portage); Old Iron Bridge and Blue River Chapel (Harrison-Crawford State Forest); White Cloud; Lock & Dam #44; O'Bannon Woods State Park.",
         seasonal="A 57-mile spring-fed karst river with exceptional clarity &mdash; sight-fishing is possible. Shallow in late summer and may require dragging.",
         img=None, credit=None,
         src="https://www.indianafishing.guide/guides/kayak-fishing-indiana/"),
    dict(name="Eel River (northern)", area="North Manchester to Logansport, ~110 mi",
         species="Smallmouth bass (12&ndash;16 in common) & rock bass (upper river), channel catfish & bluegill (lower river), northern pike",
         access="South Whitley City Park, Laketon, Stockdale, Denver, Liberty Mills public fishing site, North Manchester, Adamsboro and Logansport launches, France Park (Cass County). DNR lists 4 canoe routes.",
         seasonal="DNR rates the fishing very good. The Denver-to-Logansport stretch is among the best stream fishing in the state; spring is prime at the Logansport/Wabash confluence. Low-head dams at Collamer, Liberty Mills and North Manchester require portage.",
         img=None, credit=None,
         src="https://casscountyonline.com/2016/04/scenic-river-designation-sought-eel/"),
]

def rivers_body():
    cards = ""
    for R in RIVERS:
        img = f'<img class="spotimg" src="{R["img"]}" alt="{R["name"]}" /><p class="photocredit">Photo: {R["credit"]}</p>' if R["img"] else ""
        eats = eat_line(EATS[R["name"]]) if R["name"] in EATS else ""
        cards += f"""<article class="card">
          <h3>{R["name"]}</h3>
          <p class="meta">{R["area"]}</p>
          {img}
          <p><strong>Species:</strong> {R["species"]}.</p>
          <p><strong>Access:</strong> {R["access"]}</p>
          <p><strong>When to go:</strong> {R["seasonal"]}</p>
          {eats}
          <p class="meta">Source: <a href="{R["src"]}" target="_blank" rel="noopener">Indiana DNR / river guide source</a></p>
        </article>
"""
    return f"""<section class="page active">
        <div class="crumb">Where to fish</div>
        <h1 class="pagetitle">Indiana rivers &amp; creeks</h1>
        <p class="lede">Nine verified Indiana rivers and creeks &mdash; smallmouth streams, catfish rivers, and the Lake Michigan steelhead runs &mdash; with the access points, species and seasons that matter. Wade carefully, watch dam releases, and confirm size and bag limits in the current DNR Fishing Regulation Guide before you fish.</p>
        <div style="height:16px"></div>
        <div class="grid">
{cards}
        </div>
      </section>"""

# --- species ----------------------------------------------------------------
# Limits are from the 2026-27 Indiana Fishing Regulation Guide as reported by
# multiple independent sources citing DNR/eRegulations. Always confirm in the
# current official guide before you fish; possession limit statewide is 2x the
# daily bag.
SPECIES = [
    dict(name="Largemouth bass", where="Monroe, Patoka, Geist, Morse, Wawasee, Maxinkuckee, Hardy, Lake Lemon",
         when="Best in spring and fall, around weed edges, laydowns and docks.",
         how="Texas-rigged soft plastics, jigs, topwater at dawn, crankbaits along riprap.",
         limit="5/day combined black bass, 14-inch minimum on lakes. Rivers: slot &mdash; no 12&ndash;15 in fish kept, max 2 over 15 in. Patoka Lake: 15-inch minimum."),
    dict(name="Smallmouth bass", where="Sugar Creek, Tippecanoe River, White River (both forks), Blue River, Eel River, St. Joseph River, Maumee River; lakes Monroe, Brookville, Wawasee, Maxinkuckee",
         when="Best in spring and fall; September&ndash;October is peak on the Tippecanoe.",
         how="Small jigs, tube baits, crankbaits and topwater in current; wade the riffles and fish the seams.",
         limit="Same combined black-bass limit as largemouth: 5/day, 14-inch minimum on lakes."),
    dict(name="Crappie", where="Salamonie (the best in the state), Mississinewa, Monroe, Eagle Creek, Patoka, Hardy",
         when="Best during the spring spawn in shallow brush; winter ice fishing at Salamonie from late December to late February.",
         how="Small jigs under a bobber, minnows, spider-rigging from a boat over brush piles.",
         limit="25/day, no size limit statewide; 9-inch minimum at Dogwood and Hardy lakes only."),
    dict(name="Bluegill", where="Statewide &mdash; Monroe, Patoka, Wawasee, Hardy (redear grow best there)",
         when="Best from the late-spring spawn through summer.",
         how="Worms and crickets under a bobber; tiny jigs and flies. The perfect first fish for kids.",
         limit="No statewide bag limit; no size limit (some lakes excepted)."),
    dict(name="Channel catfish", where="Wabash River, White River, Monroe, Patoka, Mississinewa, Salamonie, Eagle Creek, Lake Lemon",
         when="Best on summer nights.",
         how="Cut bait, chicken liver and stinkbaits on the bottom near deep holes and dam tailwaters.",
         limit="Lakes: 10/day combined channel/blue/flathead, no minimum. Rivers: no limit, 13-inch minimum. Trophy rule both: max 1 blue 35 in+, 1 flathead 35 in+, 1 channel 28 in+."),
    dict(name="Flathead catfish", where="Wabash River (Davis Ferry), East Fork White River from Brownstown to Shoals (20&ndash;40+ lb fish), West Fork White River (Williams Dam), Monroe, Patoka",
         when="Best on summer nights.",
         how="Live bait &mdash; bluegill or shad &mdash; fished tight to logjams and deep holes.",
         limit="Same as channel catfish: lakes 10/day combined, rivers no limit with a 13-inch minimum, trophy rule applies."),
    dict(name="Walleye", where="Brookville (the premier fishery), Mississinewa, Maumee River (Hosey Dam), Tippecanoe tailwaters, Salamonie tailwater, Wawasee, Maxinkuckee, Monroe & Patoka (stocked)",
         when="Best in spring (April&ndash;May) and fall (September&ndash;October); the Maumee run peaks March&ndash;April.",
         how="Jigs tipped with minnows, blade baits, and trolling crankbaits along drop-offs and dam tailwaters.",
         limit="6/day combined walleye/sauger/saugeye; 14-inch minimum south of SR 26, 16-inch minimum north. Sauger/saugeye: no statewide size limit."),
    dict(name="Muskie", where="Brookville (stocked since 1974; past state records over 30 lb), Patoka (periodic stocking), Webster Lake; Eagle Creek stocking suspended 2019",
         when="Best in fall.",
         how="Big bucktails, jerkbaits and topwater; figure-eight at the boat. Bring a big net and long pliers.",
         limit="1/day, 36-inch minimum (44 inches at Backwater, Kiser and Webster lakes)."),
    dict(name="Stocked trout (inland)", where="Brookville tailwater (rainbow and trophy brown trout below the dam) and many DNR-stocked lakes and ponds statewide",
         when="Inland streams: open 6 a.m. on the last Saturday in April through December 31; catch-and-release January 1 to April 14.",
         how="Small spinners, spoons, and flies; light line in clear tailwater.",
         limit="5/day, 7-inch minimum (verify in the current guide); Brookville brown trout 18-inch minimum, max 1 brown in the bag."),
    dict(name="Steelhead", where="St. Joseph River, Trail Creek (Michigan City), East Branch Little Calumet River, Salt Creek",
         when="Skamania summer-run July 1 to March 31; Michigan-strain winter-run October 15 to April 15 &mdash; nearly a 12-month fishery.",
         how="Spawn sacs, spinners and flies in the tributaries; single hook and artificial lure only in the special-regulation stretches.",
         limit="Trout & salmon aggregate 5/day, max 3 lake trout, 14-inch minimum; a trout/salmon stamp is required. Special tributary rules apply &mdash; no spears, gigs, gaffs, bowfishing or snag hooks; fish must be hooked in the mouth."),
]

def species_body():
    cards = ""
    for S in SPECIES:
        cards += f"""<article class="card">
          <h3>{S["name"]}</h3>
          <p><strong>Where:</strong> {S["where"]}.</p>
          <p><strong>When:</strong> {S["when"]}</p>
          <p><strong>How:</strong> {S["how"]}</p>
          <p><strong>Limit:</strong> {S["limit"]}</p>
        </article>
"""
    return f"""<section class="page active">
        <div class="crumb">Fish</div>
        <h1 class="pagetitle">Indiana fish species</h1>
        <p class="lede">Ten species Indiana anglers actually chase &mdash; where they live, when they bite, how to catch them, and the limits. Limits below are from the 2026&ndash;27 Indiana Fishing Regulation Guide as reported by sources citing DNR; they change, and the possession limit statewide is twice the daily bag. <strong>Always confirm the current limits in the official DNR guide at in.gov/dnr before you fish.</strong></p>
        <div style="height:16px"></div>
        <div class="grid">
{cards}
        </div>
        <p class="affnote">Where to find them: <a href="lakes.html">Indiana fishing lakes</a> &middot; <a href="rivers.html">Indiana rivers &amp; creeks</a></p>
      </section>"""

# --- gear pages (Dec 1 link pattern from day one) ---------------------------
# Prices are dated to the day each was actually checked (Nov 10-30, 2026,
# per the gear verification report). No price is stamped Dec 1 unless it was
# checked Dec 1. ASINs are being re-verified name-by-name before publish.
def gear_page(crumb, title, lede, discline, rows, cards):
    return f"""<section class="page active">
        <div class="crumb">{crumb}</div>
        <h1 class="pagetitle">{title}</h1>
        <p class="lede">{lede}</p>
        <p style="font-size:.9rem; margin-bottom:12px;">{discline} Links earn us a small commission at no extra cost to you &mdash; see our <a href="disclosure.html">Affiliate Disclosure</a>.</p>
        {quick_picks(rows)}
        <div style="height:16px"></div>
        <div class="grid">
{chr(10).join(cards)}
        </div>
      </section>"""

def rod_body():
    cards = [
        gear_card("Best overall combo",
            "Ugly Stik GX2 Spinning Combo, 6'6\" Medium, 2-Piece",
            "Most beginners &mdash; one box, rod and reel, ready to fish",
            ["One-box rod + reel, famously tough Clear Tip that bends instead of breaking",
             "6'6\" Medium handles panfish to bass from the bank"],
            "It is a combo, so the reel is decent rather than great &mdash; upgrade the reel later, keep the rod.",
            "The default first setup for Indiana bank fishing.",
            "B0D155SHMK", None, "Manufacturer list $79.95; check Amazon for the current price."),
        gear_card("Best rod only",
            "Ugly Stik GX2 Spinning Rod, 6'6\" Medium, 4-Piece",
            "Anglers who already own a reel, or want a packable rod",
            ["The same tough GX2 blank and Clear Tip as the combo, without paying for a second reel",
             "4-piece design packs down for the car trunk or a hike to the creek"],
            "Four pieces means four ferrules to check &mdash; make sure each joint is seated before you cast.",
            "Buy the rod if you have a reel; buy the combo if you don't.",
            "B0D15ZTCW7", "$59.95", "Price seen Nov 23, 2026; check Amazon for the current price."),
        gear_card("Best budget",
            "Berkley Cherrywood HD Spinning Rod, 5'6\" Light, 2-Piece",
            "Panfish, crappie and trout on ponds and small lakes",
            ["The cheapest credible rod in this guide, with a classic cork handle",
             "Light and fast &mdash; you feel every bluegill bite"],
            "Light power is wrong for bass in heavy cover or big catfish &mdash; this is a panfish rod first.",
            "Spend $25, catch fish all summer.",
            "B08DDF63TH", "$24.52", "Price seen Nov 23, 2026; check Amazon for the current price."),
        gear_card("Best step-up",
            "KastKing Perigee II Spinning Rod, 6'6\" Medium, Fast, 2-Piece",
            "Anglers ready to spend a little more for sensitivity",
            ["Light Toray 24-ton carbon blank with Fuji guides",
             "Sensitive enough to feel bites, still affordable"],
            "A step up in price from the Cherrywood without a step up in toughness &mdash; treat it better than an Ugly Stik.",
            "The rod to buy when the cheap rod starts holding you back.",
            "B07DC7CWPZ", "$44.79", "Price seen Nov 23, 2026; check Amazon for the current price."),
        gear_card("Best dock & backup",
            "Ugly Stik Dock Runner Spinning Combo, 36\"",
            "Kids, docks, and a backup rod in the truck",
            ["Ultra-cheap and ultra-short, pre-spooled and ready to fish",
             "Tough enough to live in a truck bed"],
            "36 inches is a dock toy, not a main rod &mdash; casting distance and leverage are both limited.",
            "A $20 rod that gets kids fishing today.",
            "B0BSR4HDPR", None, "List $19.99&ndash;$24.99; check Amazon for the current price."),
    ]
    rows = [
        ("Most beginners", "Ugly Stik GX2 Spinning Combo, 6'6\"", "B0D155SHMK", "Check price"),
        ("Rod only", "Ugly Stik GX2 Spinning Rod, 6'6\" (4-pc)", "B0D15ZTCW7", "$59.95"),
        ("Tightest budget", "Berkley Cherrywood HD, 5'6\" Light", "B08DDF63TH", "$24.52"),
        ("Best step-up", "KastKing Perigee II, 6'6\" Medium", "B07DC7CWPZ", "$44.79"),
        ("Kids & docks", "Ugly Stik Dock Runner, 36\"", "B0BSR4HDPR", "Check price"),
    ]
    return gear_page("Gear", "Best fishing rod for beginners in Indiana",
        "Five rods that cover every Indiana beginner &mdash; bank fishing, ponds, and the first boat trip &mdash; with nothing over $60. Prices below are dated to the day each was actually checked.",
        "Prices as seen on the dates noted on each card.",
        rows, cards)

def reel_body():
    cards = [
        gear_card("Best value",
            "Daiwa Crossfire LT Spinning Reel, 2000",
            "Most beginners &mdash; the best reel under $30",
            ["Lightweight LT design with a smooth Digigear",
             "Under $30, and the 2000 size is right for Indiana bass and panfish"],
            "It is a budget reel &mdash; rinse it after muddy or sandy days and it lasts; neglect it and it won't.",
            "The reel to pair with any rod on the best-rod page.",
            "B07VDN7X7F", "$29.20", "Price seen Nov 30, 2026; check Amazon for the current price."),
        gear_card("Best overall",
            "Pflueger President Spinning Reel, Size 25 (new model)",
            "Anglers who want one reel for years",
            ["The classic best-value reel &mdash; 10 bearings and a sealed drag",
             "Smooth enough to last years; size 25 suits 6'6\"&ndash;7' rods"],
            "Costs more than twice the Crossfire &mdash; buy it when you know you'll fish all season, not for one trip.",
            "Buy once, fish for years.",
            "B0CJZF2MV9", "$71.97", "Price seen Nov 23, 2026; check Amazon for the current price."),
        gear_card("Best beginner brand",
            "Shimano Sienna 2500HG FG Spinning Reel",
            "Beginners who want Shimano smoothness on a budget",
            ["Shimano smoothness and reliability at a budget price",
             "The 2500 is the right all-round size for Indiana bass and panfish"],
            "The high-gear (HG) model retrieves fast &mdash; slow your crank down for jigs and worms.",
            "Shimano quality without the Shimano price.",
            "B07WJ1KT5K", None, "Check Amazon for the current price."),
        gear_card("Best for big fish",
            "KastKing Sharky III Spinning Reel, Size 3000",
            "Catfish, carp, and anglers who hook surprises",
            ["Big 39.5 lb carbon-fiber drag and a sealed-feel build for the money",
             "Forgiving if a beginner hooks a catfish or carp"],
            "Heavier and overkill for pure panfish &mdash; don't pair it with a light rod.",
            "Insurance for the day a big fish finds your bait.",
            "B077JSSXYX", "About $50", "Price seen ~$49.99, Sept 2026; check Amazon for the current price."),
    ]
    rows = [
        ("Best value", "Daiwa Crossfire LT 2000", "B07VDN7X7F", "$29.20"),
        ("Best overall", "Pflueger President, Size 25", "B0CJZF2MV9", "$71.97"),
        ("Best beginner brand", "Shimano Sienna 2500HG FG", "B07WJ1KT5K", "Check price"),
        ("Big fish", "KastKing Sharky III 3000", "B077JSSXYX", "About $50"),
    ]
    return gear_page("Gear", "Best fishing reel for beginners in Indiana",
        "Four spinning reels that cover every Indiana beginner &mdash; panfish to catfish &mdash; with nothing over $72. Prices below are dated to the day each was actually checked.",
        "Prices as seen on the dates noted on each card.",
        rows, cards)

def tackle_body():
    cards = [
        gear_card("Best starter kit",
            "PLUSINNO Fishing Lures, 137-Piece Tackle Box",
            "Brand-new anglers who need everything at once",
            ["One $17 box covers crankbaits, spoons, hooks and weights",
             "An instant starter kit &mdash; no separate shopping trip"],
            "The lures are budget-grade &mdash; replace the hooks on the crankbaits if you fish them hard.",
            "One box, and you're fishing today.",
            "B0CT25MCP5", "About $17", "Price seen at ~$17; check Amazon for the current price."),
        gear_card("Best soft plastic",
            "YUM Dinger Classic Worm, 5\", 100-Pack, Watermelon Red Flake",
            "Bass anglers who fish Texas and wacky rigs",
            ["Cheap per worm in bulk &mdash; the standard Indiana bass worm",
             "Texas- and wacky-rig friendly, and it catches fish on a slow retrieve"],
            "A 100-pack is a commitment &mdash; if you've never fished a worm, start with the 30-pack.",
            "The worm to learn bass fishing on.",
            "B086TNYTF3", None, "100-pack was $28.99 in Mar 2026; check Amazon for the current price."),
        gear_card("Best stick bait",
            "Gary Yamamoto Senko Soft Plastic Worm",
            "Any bass angler &mdash; the one lure to own first",
            ["The original stick bait &mdash; it casts and fishes itself on a wacky rig",
             "Catches bass in every Indiana lake on this site"],
            "Soft plastic tears easily &mdash; expect to lose a Senko or two to every good fish. Confirm the size and pack on the listing before you buy &mdash; Senko listings mix 3-inch and 5-inch packs.",
            "If you buy one lure, buy this one.",
            "B00144FPPG", None, "Check Amazon for the current price."),
        gear_card("Best crankbait",
            "Strike King KVD 1.5 Squarebill Crankbait, Silent",
            "Bank anglers fishing around laydowns and riprap",
            ["Deflects off wood and rock instead of snagging",
             "The most productive beginner crankbait for Indiana bank fishing"],
            "Squarebills run shallow &mdash; they won't reach fish holding deep in summer.",
            "Cast it at wood, reel it back, repeat.",
            "B00N4ODA4M", "$7.53", "Price seen Nov 30, 2026; check Amazon for the current price."),
        gear_card("Best hooks & bobbers",
            "Smaky Fishing Tackle Kit, 80-Piece",
            "Bluegill and crappie anglers, and kids' first rigs",
            ["Hooks, bobbers and sinkers in one $8 box",
             "Everything for a basic bobber-and-worm rig"],
            "The hooks are fine for panfish but light for bass &mdash; size up before you target bass.",
            "Eight dollars to a working bobber rig.",
            "B08DG5G4RP", "About $8", "Price seen at $7.99; check Amazon for the current price."),
        gear_card("Best jig heads",
            "Lanmoon Crappie Jig Heads Kit, 75-Piece",
            "Crappie and panfish anglers",
            ["Three panfish weights (1/8, 1/16, 1/32 oz) in one box",
             "Pairs with the Senko and Dinger or any small soft plastic"],
            "Cheap enough to lose a few while you're learning to cast &mdash; and you will.",
            "The cheapest way to fish crappie properly.",
            "B0CDWDV44K", "About $14", "Price seen ~$14, Nov 10, 2026; check Amazon for the current price."),
    ]
    rows = [
        ("Starter kit", "PLUSINNO 137-Piece Tackle Box", "B0CT25MCP5", "About $17"),
        ("Soft plastic", "YUM Dinger 5\", 100-Pack", "B086TNYTF3", "Check price"),
        ("Stick bait", "Yamamoto Senko Soft Plastic Worm", "B00144FPPG", "Check price"),
        ("Crankbait", "Strike King KVD 1.5 Squarebill", "B00N4ODA4M", "$7.53"),
        ("Hooks & bobbers", "Smaky Tackle Kit, 80-Piece", "B08DG5G4RP", "About $8"),
        ("Jig heads", "Lanmoon Crappie Jig Heads, 75-Piece", "B0CDWDV44K", "About $14"),
    ]
    return gear_page("Gear", "Fishing tackle starter kit for Indiana",
        "Six pieces that cover a first tackle box &mdash; a kit, two soft plastics, a crankbait, hooks and bobbers, and jig heads &mdash; for about $50 all in. Prices below are dated to the day each was actually checked.",
        "Prices as seen on the dates noted on each card.",
        rows, cards)

def finders_body():
    cards = [
        gear_card("Best starter",
            "Garmin Striker 4 Fish Finder with Transducer, 3.5\"",
            "Kayak, jon boat and bank anglers who want depth and structure",
            ["The cheapest real GPS + CHIRP finder",
             "Small and simple, with no learning curve"],
            "The 3.5-inch screen is small &mdash; fine on a kayak, cramped on a big boat console.",
            "Real sonar for about the price of a rod and reel.",
            "B017NI17HQ", "$119.99", "Price seen Nov 19, 2026 (was $159.99); check Amazon for the current price."),
        gear_card("Best step-up",
            "Garmin Striker Vivid 4cv Fish Finder, 4\"",
            "Anglers who want colour sonar without a big screen",
            ["Colour ClearV&uuml; with vivid palettes that are easy to read",
             "Still one-button simple"],
            "Still a 4-inch screen &mdash; the upgrade is colour and clarity, not size.",
            "The Striker 4's smarter, easier-to-read sibling.",
            "B08LF13X8B", "$199.99", "Price confirmed at Amazon and Tackle Warehouse; check Amazon for the current price."),
        gear_card("Best maps",
            "Lowrance HOOK Reveal 5 SplitShot Fish Finder, 5\"",
            "Reservoir anglers who want built-in lake maps",
            ["5-inch screen with preloaded C-MAP US inland mapping and DownScan",
             "The easiest Lowrance to learn, and the maps matter on Indiana reservoirs"],
            "SplitShot is DownScan only &mdash; no SideScan on this model.",
            "Buy it for the maps as much as the sonar.",
            "B082XLK43P", "$319.95", "Price seen Nov 29, 2026; check Amazon for the current price."),
        gear_card("Best big-screen upgrade",
            "Garmin Striker 7sv Fish Finder with Transducer, 7\"",
            "Anglers buying once for a big boat console",
            ["Big 7-inch screen with SideV&uuml; scanning sonar",
             "The buy-once option for a serious boat setup"],
            "At roughly $400&ndash;$500 it is not a beginner price point &mdash; and listings mix up Striker 7sv model numbers, so confirm the model (010-01874-00) before you buy.",
            "The upgrade pick, not the starter pick.",
            "B076W9JSK1", None, "Price varies by model and seller; check Amazon for the current price."),
    ]
    rows = [
        ("Starter", "Garmin Striker 4, 3.5\"", "B017NI17HQ", "$119.99"),
        ("Step-up", "Garmin Striker Vivid 4cv, 4\"", "B08LF13X8B", "$199.99"),
        ("Best maps", "Lowrance HOOK Reveal 5 SplitShot", "B082XLK43P", "$319.95"),
        ("Big screen", "Garmin Striker 7sv, 7\"", "B076W9JSK1", "Check price"),
    ]
    return gear_page("Gear", "Best fish finder for Indiana lakes",
        "Four fish finders for Indiana reservoirs &mdash; from a $120 starter to a 7-inch upgrade &mdash; with the maps and sonar that matter on Monroe, Patoka and Brookville. Prices below are dated to the day each was actually checked. Garmin affiliate status is pending, not live &mdash; these are Amazon links.",
        "Prices as seen on the dates noted on each card.",
        rows, cards)

def waders_body():
    cards = [
        gear_card("Best budget",
            "TIDEWE Bootfoot Chest Waders, 2-Ply Nylon/PVC",
            "Occasional bank wading on Indiana rivers and ponds",
            ["The cheapest full bootfoot wader here &mdash; no separate boots to buy",
             "Light, and the best-selling budget wader on Amazon"],
            "Best for occasional wading, not all-day cold water &mdash; 2-ply nylon/PVC is light but not warm.",
            "The cheapest way to get in the water.",
            "B0779Q787S", "$59.99", "Price seen Nov 24, 2026; check Amazon for the current price."),
        gear_card("Best breathable",
            "FROGG TOGGS Hellbender Breathable Stockingfoot Chest Wader",
            "Warm-weather river and pond wading",
            ["The lightest, cheapest breathable wader &mdash; comfortable in warm weather",
             "Stockingfoot design fits your own wading boots"],
            "Stockingfoot means wading boots are a separate purchase &mdash; budget for them. Confirm the stockingfoot model on the listing before you buy &mdash; listings mix wader variants.",
            "Breathe easy on a summer creek.",
            "B0C9XVKKSQ", None, "Seen at ~$65&ndash;$79 in roundups; check Amazon for the current price."),
        gear_card("Best cold-water",
            "HISEA Neoprene Chest Waders with Insulated Boots",
            "Cold Indiana spring and fall water",
            ["The warmest option here &mdash; 4.5mm neoprene with insulated boots",
             "Bootfoot, so no separate boots to buy"],
            "Warm means heavy &mdash; neoprene sweats in summer, so this is a cold-water wader.",
            "For the angler who fishes before the water warms up.",
            "B07Q7YBMQR", None, "Check Amazon for the current price."),
    ]
    rows = [
        ("Best budget", "TIDEWE Bootfoot Chest Waders", "B0779Q787S", "$59.99"),
        ("Best breathable", "FROGG TOGGS Hellbender Waders", "B0C9XVKKSQ", "Check price"),
        ("Best cold-water", "HISEA Neoprene Chest Waders", "B07Q7YBMQR", "Check price"),
    ]
    return gear_page("Gear", "Best waders for Indiana bank fishing",
        "Three waders for Indiana bank fishing &mdash; budget bootfoot, breathable for summer, and neoprene for cold water. Buy by boot size first, then check the chest and waist range in the size chart. Stockingfoot waders need separate wading boots; bootfoot waders do not. Prices below are dated to the day each was actually checked.",
        "Prices as seen on the dates noted on each card.",
        rows, cards)

def gear_hub_body():
    return """<section class="page active">
        <div class="crumb">Gear</div>
        <h1 class="pagetitle">Indiana fishing gear guides</h1>
        <p class="lede">Beginner gear for Indiana water &mdash; rods, reels, tackle, fish finders and waders &mdash; picked for bank fishing, ponds and reservoirs, with prices dated to the day each was checked. Every guide follows the same pattern: a Quick Picks table, one award per product, honest drawbacks, and a full-width price button.</p>
        <div style="height:16px"></div>
        <div class="grid">
          <article class="card"><h3><a href="best-rod.html">Best fishing rod for beginners</a></h3><p>Five rods from $25 to $60 &mdash; the Ugly Stik GX2 combo, Berkley Cherrywood, KastKing Perigee II and a $20 dock rod.</p></article>
          <article class="card"><h3><a href="best-reel.html">Best fishing reel for beginners</a></h3><p>Four spinning reels &mdash; Daiwa Crossfire LT at $29.20, Pflueger President, Shimano Sienna and the KastKing Sharky III for big fish.</p></article>
          <article class="card"><h3><a href="tackle.html">Fishing tackle starter kit</a></h3><p>Six pieces for about $50 all in &mdash; a tackle box, soft plastics, a crankbait, hooks and bobbers, and jig heads.</p></article>
          <article class="card"><h3><a href="fish-finders.html">Best fish finder for Indiana lakes</a></h3><p>Garmin Striker 4, Striker Vivid 4cv, Lowrance HOOK Reveal 5 and the Striker 7sv upgrade &mdash; with the maps that matter on Indiana reservoirs.</p></article>
          <article class="card"><h3><a href="waders.html">Best waders for bank fishing</a></h3><p>TIDEWE bootfoot, FROGG TOGGS breathable, and HISEA neoprene &mdash; budget, summer and cold-water picks.</p></article>
        </div>
        <p class="affnote">Prices as seen on the dates noted on each guide's cards. Links earn us a small commission at no extra cost to you &mdash; see our <a href="disclosure.html">Affiliate Disclosure</a>.</p>
      </section>"""

# --- first trip, how, legal, contact, about ---------------------------------
FIRST_TRIP_PROSE = """<h2>Do you need a license?</h2>
<p>Yes, if you are 16 or older &mdash; with a few exceptions. An Indiana resident annual fishing license is $23, a nonresident annual is $60, a one-day license is $10 for residents and $15 for nonresidents, and a seven-day nonresident license is $35. A trout/salmon stamp is $11 on top, for residents and nonresidents alike. Seniors 64 and older pay $3 for an annual senior license, and anyone born before April 1, 1943 is exempt from needing a license at all. Youth under 18 generally do not need a license &mdash; confirm the exemption that applies to you on the DNR exemptions page. The license year runs April 1 to March 31. Buy online at gooutdoorsin.com or the GoOutdoorsIN app, or at bait shops, authorized retailers and DNR properties. There is a $3 tech fee online ($1 at retailers and DNR properties) plus a card processing fee. Prices verified from the Indiana DNR license-fees page, updated September 4, 2026.</p>
<h2>Where to go first</h2>
<p>Start somewhere with easy shore access and forgiving fish. Eagle Creek Reservoir in Indianapolis has a fishing pier and miles of bank access, plus white crappie and channel catfish. Monroe Lake's Paynetown causeway is a spring crappie hotspot with parking right there. Salamonie Lake's SR 105 causeway fishes well year-round. Any of the <a href="lakes.html">twelve lakes in this directory</a> will do &mdash; pick the one closest to home and go.</p>
<h2>What to bring</h2>
<ul>
<li><strong>Rod and reel:</strong> a 6'6\" medium spinning combo &mdash; the <a href="best-rod.html">Ugly Stik GX2 combo</a> is the default first setup.</li>
<li><strong>Tackle:</strong> hooks, bobbers, split-shot sinkers, and a few soft plastics &mdash; the <a href="tackle.html">starter kit page</a> covers it for about $50.</li>
<li><strong>Bait:</strong> nightcrawlers and red worms catch almost everything in Indiana.</li>
<li><strong>The rest:</strong> a valid license, pliers or forceps, a stringer or cooler, sunscreen, water, and a bag for your trash.</li>
</ul>
<h2>The rules that matter on day one</h2>
<p>Know the size and bag limits for what you're targeting before you keep a fish &mdash; the <a href="species.html">species page</a> lists them, and the current DNR Fishing Regulation Guide is the final word. Some waters have their own rules: Patoka Lake has a 15-inch minimum on largemouth bass, Hardy Lake a 9-inch minimum on crappie. If you are not sure, release it &mdash; a released fish can be caught again, and a kept fish can't be unkept. DNR runs several Free Fishing Days each year when no license is needed; check in.gov/dnr for the current dates.</p>
<h2>Catch and release, done right</h2>
<p>Wet your hands before handling a fish, hold it horizontally and support its weight, keep it out of the water for seconds rather than minutes, and revive it in the water facing into the current before you let go. Barbless hooks or crimped barbs make release faster and easier on the fish.</p>
<div class="callout"><strong>The one rule that matters</strong>Go somewhere close, fish something simple, and come home wanting to go again. The fancy gear can wait.</div>"""

HOW_PROSE = """<h2>One boring niche</h2>
<p>Indiana fishing &mdash; searched by anglers every single day. A small directory that answers those searches a couple of pages at a time, and earns from the gear and stay links on those pages.</p>
<h2>The loop</h2>
<p><strong>Pick the niche.</strong> One topic people search daily. Not &ldquo;fishing&rdquo; &mdash; Indiana fishing: narrow enough to own, big enough to matter.</p>
<p><strong>Ship pages.</strong> Each page answers one real search &mdash; a lake guide, a species page, a gear pick. Pages don&rsquo;t expire; they stack up like rent.</p>
<p><strong>Money from referrals.</strong> Gear picks carry shop links. The site is in Amazon Associates, so the Amazon links on the gear pages carry a tracking tag &mdash; an angler who buys a rod through a guide pays the same price; the retailer pays the site a cut. Stay links work the same way &mdash; Vrbo is live through the Expedia Creator Program, and Booking.com is pending approval. See the <a href="disclosure.html">Affiliate Disclosure</a>.</p>
<h2>What it is not</h2>
<p>It is not a guide service, a bait shop, or a store. It does not run trips, sell gear, or take a cut from any lake or lodge. Listings are picked for anglers, not for whoever pays &mdash; nobody currently pays for a featured spot, and the restaurants on this site pay nothing at all.</p>
<p>This site is the sister of <a href="https://hoosier-diamond-directory.vercel.app/" target="_blank" rel="noopener">Hoosier Diamond Directory</a> (baseball), <a href="https://hoosier-softball-diamond-directory.vercel.app/" target="_blank" rel="noopener">Hoosier Softball Diamond Directory</a>, and <a href="https://hoosier-small-town-weekends.vercel.app/" target="_blank" rel="noopener">Hoosier Small-Town Weekends</a>, run the same way.</p>"""

PRIVACY_PROSE = f"""<h2>Short version</h2>
<p>This site does not collect your personal information directly, and it does not sell or share anything for marketing.</p>
<h2>What this site collects</h2>
<p>Nothing directly. There are no accounts, no sign-up forms, and no forms on this site that store your name, email, address or phone number. The site does not set cookies of its own.</p>
<h2>If you email us</h2>
<p>Contact is by email at <a href="mailto:{EMAIL}">{EMAIL}</a>. If you write to us, we receive only what you send, and we use it only to reply to you. We do not add your address to a mailing list and we do not share it.</p>
<h2>Hosting and analytics</h2>
<p>The site is hosted on Vercel. The hosting provider may keep standard server logs (pages visited, approximate location, browser type) to keep the site running and secure. The site runs Vercel&rsquo;s privacy-friendly analytics, which count page visits without cookies and without identifying you.</p>
<h2>What we never do with your information</h2>
<p>We do not sell, rent or share personal information for marketing, and we do not run ads that track you across other sites.</p>
<h2>Children&rsquo;s privacy</h2>
<p>This site is written for adult anglers and for parents taking kids fishing. We do not knowingly collect information from children under 13, and no child should email us directly &mdash; a parent or guardian should write instead.</p>
<h2>Links to other sites</h2>
<p>This directory links to the Indiana DNR, retailers, booking sites, restaurants, and its sister sites. Those sites have their own privacy policies; this policy covers only Hoosier Fishing Directory.</p>
<h2>Changes</h2>
<p>If this policy changes, the &ldquo;last updated&rdquo; date above changes with it. Questions: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>"""

DISCLOSURE_PROSE = f"""<p>Last updated: December 1, 2026.</p>
<h2>The plain version first</h2>
<p>Some links on this site may earn the site a small commission if you buy or book through them. It never costs you extra, and it never changes what we recommend. As an Amazon Associate, Hoosier Fishing Directory earns from qualifying purchases.</p>
<h2>How it works</h2>
<p>Some of the product links on the gear pages &mdash; rods, reels, tackle, fish finders, waders &mdash; are affiliate links. If you click one and buy, the retailer pays this site a small commission at no extra cost to you. The price you pay is the same either way. Picks are chosen first, for fit and value; the link is added second. A link never makes a bad rod a good pick.</p>
<h2>Current status &mdash; read this before you click</h2>
<p>As of December 1, 2026, this site uses the same affiliate accounts as its sister sites, Hoosier Diamond Directory (baseball), Hoosier Softball Diamond Directory, and Hoosier Small-Town Weekends &mdash; one Amazon Associates account, one CJ account, one Impact account, one Awin account, one AvantLink application &mdash; so purchases and commissions pool together under the same accounts. <strong>Amazon Associates is live</strong>: gear links that point to Amazon carry the shared tracking tag (hoosierdiamon-20). <strong>Vrbo is live through the Expedia Group Travel Creator Program</strong> (accepted November 30, 2026), which covers Expedia, Hotels.com and Vrbo; Vrbo links are affiliate links once converted to tracked Creator Hub links, and plain property links until then. <strong>Garmin via Awin is pending</strong> &mdash; applied December 1, 2026 (2% on eligible products, 30-day cookie). <strong>Dick&rsquo;s Sporting Goods via the shared CJ account is pending</strong> &mdash; applied November 27, 2026 and awaiting manual review &mdash; so there are no Dick&rsquo;s links on this site yet. <strong>Rawlings via CJ is pending</strong> (applied November 29, 2026). <strong>Booking.com via CJ is pending</strong>, so stay links are plain search links for now and earn nothing. <strong>Pure Fishing and Simms Fishing via AvantLink are next in line</strong>: the AvantLink publisher application was submitted December 1, 2026 and website ownership was verified the same day; merchant applications follow once the account is approved (up to five business days). Their listed program terms are Pure Fishing 10% content / 6% loyalty, 14-day cookie, and Simms 10% headline, 30-day cookie. <strong>Bass Pro Shops / Cabela&rsquo;s via Impact is not applied</strong>: the shared Impact account (8341845) was created through Fanatics&rsquo; signup link and has no Brands Marketplace access, the same block that kept Wilson, Walmart and Scheels unreachable, so Bass Pro cannot be reached until that access is fixed through Impact support (ticket #933268, opened December 1, 2026) &mdash; no rate is claimed and no pages are built around it. <strong>Tackle Warehouse has no affiliate program we could find</strong> &mdash; checked in Awin and AvantLink, nothing listed. <strong>Karl&rsquo;s Bait &amp; Tackle was not found in Awin</strong> and its network is unverified. <strong>Tackle Direct via Rakuten is not yet applied</strong>. This page will be updated when any of that changes.</p>
<h2>Featured listings and sponsorships</h2>
<p>No lake, lodge, restaurant or business currently pays for a featured spot on this site. If one ever does, it will be labeled as featured or sponsored on the listing itself &mdash; a paid spot never reads as an earned recommendation. Restaurants on this site pay nothing and earn the site nothing.</p>
<h2>Questions</h2>
<p>Write to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>"""

ABOUT_PROSE = """<p>Hoosier Fishing Directory is a small, independent guide to Indiana fishing. It started with a simple problem: the information an angler needs before a trip &mdash; which lakes hold walleye, where the public ramps are, what the size limits are, which rod to buy first &mdash; is scattered across a dozen government PDFs, forum threads, and shop pages. This site puts it in one place, checked against real sources and written in plain language.</p>
<p>The directory covers Indiana lakes from Monroe in the south to Wawasee in the north, rivers and creek access from the Wabash to Sugar Creek, and the fish species Indiana anglers actually chase &mdash; bass, crappie, bluegill, catfish, walleye, muskie, trout, and steelhead. Every fishing spot is verified against an Indiana DNR survey, a DNR property page, or a park source before it goes public, and every gear pick is linked to a real product with its price dated to the day it was checked. Where the sources disagree, the site says so and leaves the claim out rather than guessing.</p>
<p>It is also practical about the trip itself: where to stay near the water, and the small-town restaurants worth stopping at on the way home. Nobody pays to be listed, and the restaurants pay nothing at all. The site earns from affiliate links on gear and stays &mdash; a small commission at no extra cost to the angler &mdash; and says so plainly on every page that carries one.</p>
<p>New pages go up one at a time &mdash; a lake, a river, a species, a gear guide &mdash; and one article a week on Indiana fishing, from winter fishing to trip planning. Corrections welcome at hoosierdiamonddirectory@gmail.com.</p>"""

CONTACT_PROSE = f"""<p>This site is a small independent directory for Indiana fishing &mdash; lakes, rivers, species, gear guides, and straight answers. It is not a guide service, a bait shop, or a store.</p>
<h2>Email</h2>
<p>Write to <a href="mailto:{EMAIL}">{EMAIL}</a>. Say which page you are writing about and what it should say, and it gets fixed and re-checked on the live page.</p>
<h2>What not to expect</h2>
<p>No phone number and no mailing address &mdash; email is the only contact. The site does not run trips, sell gear, or take bookings; it links to the people who do.</p>"""

# --- articles ---------------------------------------------------------------
ARTICLES = [
    dict(slug="article-winter-fishing-indiana.html",
         title="Winter fishing in Indiana: where to go when the water gets cold",
         date="December 1, 2026",
         blurb="The boats come out, the crowds go home, and the fish keep eating. Here's where Indiana fishing stays good all winter &mdash; and what changes when the water drops below 40 degrees.",
         body="""<p>December in Indiana does something useful for anglers: it empties the lakes. The pleasure boats come out, the jet skis disappear, and the fish &mdash; crappie, walleye, catfish, and the ones nobody else is chasing &mdash; keep eating. Winter fishing here is not a consolation prize. It is some of the best fishing of the year, if you know where to go and what changes when the water drops below 40 degrees.</p>
<p>Start with crappie. Salamonie Lake is the best winter crappie water in the state, and the DNR says so in its own fishing report: white crappie stay excellent year-round, and the ice fishing runs late December to late February at the SR 105 causeway, the Dora&ndash;New Holland area, and the beach. Fish small jigs under a bobber, or spider-rig over brush piles if you have a boat. Mississinewa Lake, just up the road, is the same story &mdash; white crappie are the most abundant fish in the lake, and the tailwater below the dam fishes well all winter.</p>
<p>Walleye are the second winter prize. Brookville Lake is Indiana's premier walleye fishery, and the fish stack up on drop-offs and channel edges once the water cools. Jigs tipped with minnows and blade baits are the winter tools. The Maumee River below Hosey Dam in Fort Wayne is the river version &mdash; the spring run gets the attention, but the fall feed before ice-up is a second, less-crowded season. And the tailwaters below the Tippecanoe River dams at Oakdale and Norway hold walleye all winter, because the water coming out of the dam stays open and moving.</p>
<p>What changes in winter is mostly you. Fish slow down, so you slow down &mdash; smaller baits, slower retrieves, deeper water. The fish are not gone; they are grouped up in the deepest holes, on channel edges, and around the warm-water discharges. Dress for it: the fish don't care if you're cold, but you will, and cold hands make bad knots. A pair of the <a href="waders.html">waders on our gear page</a> &mdash; neoprene for cold water &mdash; turns a miserable bank session into a comfortable one.</p>
<p>Two warnings before you go. First, ice is never a sure thing in Indiana. Salamonie's ice season is real but short, and a warm week can end it overnight. Never walk on ice you haven't checked, and never fish alone on it. Second, the rules don't take the winter off: size and bag limits still apply, and the inland trout streams are catch-and-release from January 1 to the last Saturday in April. The <a href="species.html">species page</a> has the limits; the current DNR Fishing Regulation Guide has the final word.</p>
<p>The quiet is the point. A December morning on Monroe Lake, fog on the water, nobody else on the ramp &mdash; that's the trip the summer crowds never get. Our <a href="lakes.html">lake guides</a> cover the ramps, the shore access, and where to stay if you make a weekend of it.</p>"""),
]

def article_body(a):
    return f"""<section class="page active">
        <div class="crumb"><a href="articles.html">Articles</a></div>
        <h1 class="pagetitle">{a["title"]}</h1>
        <p class="lede">{a["blurb"]}</p>
        <p class="meta">{a["date"]}</p>
        <div style="height:16px"></div>
        <div class="prose">
{a["body"]}
        </div>
        <p class="affnote">Prices as seen on the dates noted on the gear guides; they change. Some links on this page may earn the site a small commission at no extra cost to you &mdash; see the <a href="disclosure.html">Affiliate Disclosure</a>.</p>
      </section>"""

def articles_index_body():
    items = ""
    for a in ARTICLES:
        items += f"""<article class="card">
          <h3><a href="{a["slug"]}">{a["title"]}</a></h3>
          <p class="meta">{a["date"]}</p>
          <p>{a["blurb"]}</p>
        </article>
"""
    return f"""<section class="page active">
        <div class="crumb">Articles</div>
        <h1 class="pagetitle">Fishing articles</h1>
        <p class="lede">One article a week on Indiana fishing &mdash; gear, spots, seasonal fishing, trip planning, and how-tos. Written for anglers, not marketers.</p>
        <div style="height:16px"></div>
{items}
      </section>"""

# --- build ------------------------------------------------------------------
PAGES = [
    {"id": "home", "url": "index.html", "label": "Home",
     "title": "Hoosier Fishing Directory | Indiana Fishing Lakes, Rivers & Gear",
     "blurb": "Indiana fishing in one place: 12 lakes, 9 rivers and creeks, 10 fish species, and beginner gear guides with prices dated to the day they were checked.",
     "keys": "home fishing indiana lakes rivers"},
    {"id": "lakes", "url": "lakes.html", "label": "Lakes",
     "title": "Indiana Fishing Lakes: 12 Verified Lakes with Ramps & Species | Hoosier Fishing Directory",
     "blurb": "Twelve verified Indiana fishing lakes &mdash; Monroe, Patoka, Brookville, Geist, Eagle Creek, Wawasee and more &mdash; with species, boat ramps, shore access and places to stay.",
     "keys": "lakes monroe patoka brookville geist eagle creek wawasee"},
    {"id": "rivers", "url": "rivers.html", "label": "Rivers & Creeks",
     "title": "Indiana Rivers & Creeks for Fishing: Wabash, White, Tippecanoe & More | Hoosier Fishing Directory",
     "blurb": "Nine verified Indiana rivers and creeks for fishing &mdash; smallmouth streams, catfish rivers, and the Lake Michigan steelhead runs.",
     "keys": "rivers creeks wabash white tippecanoe sugar creek"},
    {"id": "species", "url": "species.html", "label": "Fish Species",
     "title": "Indiana Fish Species: Bass, Crappie, Walleye, Catfish, Muskie & More | Hoosier Fishing Directory",
     "blurb": "Ten Indiana fish species &mdash; where they live, when they bite, how to catch them, and the size and bag limits.",
     "keys": "species bass crappie walleye catfish muskie steelhead trout"},
    {"id": "gear", "url": "gear.html", "label": "Gear",
     "title": "Indiana Fishing Gear Guides: Rods, Reels, Tackle, Finders & Waders | Hoosier Fishing Directory",
     "blurb": "Beginner fishing gear for Indiana water &mdash; rods, reels, tackle, fish finders and waders, with prices dated to the day they were checked.",
     "keys": "gear rod reel tackle finder waders"},
    {"id": "best-rod", "url": "best-rod.html", "label": "None",
     "title": "Best Fishing Rod for Beginners in Indiana | Hoosier Fishing Directory",
     "blurb": "Five beginner fishing rods from $25 to $60 &mdash; Ugly Stik GX2, Berkley Cherrywood, KastKing Perigee II and a dock rod.",
     "keys": "best rod beginner ugly stik cherrywood perigee"},
    {"id": "best-reel", "url": "best-reel.html", "label": "None",
     "title": "Best Fishing Reel for Beginners in Indiana | Hoosier Fishing Directory",
     "blurb": "Four beginner spinning reels &mdash; Daiwa Crossfire LT, Pflueger President, Shimano Sienna and KastKing Sharky III.",
     "keys": "best reel spinning daiwa pflueger shimano kastking"},
    {"id": "tackle", "url": "tackle.html", "label": "None",
     "title": "Fishing Tackle Starter Kit for Indiana | Hoosier Fishing Directory",
     "blurb": "A first tackle box for about $50 &mdash; kit, soft plastics, crankbait, hooks and bobbers, jig heads.",
     "keys": "tackle starter kit senko crankbait jig"},
    {"id": "fish-finders", "url": "fish-finders.html", "label": "None",
     "title": "Best Fish Finder for Indiana Lakes | Hoosier Fishing Directory",
     "blurb": "Four fish finders for Indiana reservoirs &mdash; Garmin Striker 4, Striker Vivid 4cv, Lowrance HOOK Reveal 5 and the Striker 7sv.",
     "keys": "fish finder garmin striker lowrance hook reveal"},
    {"id": "waders", "url": "waders.html", "label": "None",
     "title": "Best Waders for Indiana Bank Fishing | Hoosier Fishing Directory",
     "blurb": "Three waders for Indiana bank fishing &mdash; TIDEWE bootfoot, FROGG TOGGS breathable, HISEA neoprene.",
     "keys": "waders tidewe frogg toggs hisea bootfoot"},
    {"id": "first-trip", "url": "first-trip.html", "label": "First Trip",
     "title": "Your First Fishing Trip in Indiana: License, Gear & Where to Go | Hoosier Fishing Directory",
     "blurb": "First fishing trip in Indiana: license prices, where to go first, what to bring, and the rules that matter on day one.",
     "keys": "first trip license beginner where to go"},
    {"id": "how", "url": "how.html", "label": "How It Works",
     "title": "How Hoosier Fishing Directory Runs | Hoosier Fishing Directory",
     "blurb": "How this Indiana fishing directory runs &mdash; the pages, the affiliate model, and the sister sites.",
     "keys": "how"},
    {"id": "about", "url": "about.html", "label": "None",
     "title": "About Hoosier Fishing Directory | Indiana Fishing Lakes, Rivers & Gear",
     "blurb": "Indiana fishing directory &mdash; lakes, rivers, and creek access across Indiana, plus the gear that works on them.",
     "keys": "about"},
    {"id": "privacy", "url": "privacy.html", "label": "None",
     "title": "Privacy Policy | Hoosier Fishing Directory",
     "blurb": "What Hoosier Fishing Directory collects (nothing, directly) and how to reach us.",
     "keys": "privacy"},
    {"id": "disclosure", "url": "disclosure.html", "label": "None",
     "title": "Affiliate Disclosure | Hoosier Fishing Directory",
     "blurb": "How Hoosier Fishing Directory earns from gear and stay links &mdash; and what it does not earn yet.",
     "keys": "disclosure"},
    {"id": "articles", "url": "articles.html", "label": "Articles",
     "title": "Fishing Articles: Indiana Lakes, Gear & Seasonal Tips | Hoosier Fishing Directory",
     "blurb": "One article a week on Indiana fishing &mdash; gear, spots, seasonal fishing, trip planning, and how-tos.",
     "keys": "articles blog news"},
    {"id": "article-winter", "url": "article-winter-fishing-indiana.html", "label": "None",
     "title": "Winter Fishing in Indiana: Where to Go When the Water Gets Cold | Hoosier Fishing Directory",
     "blurb": "The boats come out, the crowds go home, and the fish keep eating. Where Indiana fishing stays good all winter.",
     "keys": "winter fishing ice crappie walleye cold"},
    {"id": "contact", "url": "contact.html", "label": "None",
     "title": "Contact | Hoosier Fishing Directory",
     "blurb": "How to reach the Hoosier Fishing Directory &mdash; corrections, missing lakes, gear questions.",
     "keys": "contact email"},
]

def main():
    home = home_body()
    page("index.html", PAGES[0]["title"], PAGES[0]["blurb"], home)
    idx = os.path.join(OUT, "index.html")
    html = read(idx)
    html = html.replace("    </script>\n</body>", "    </script>" + home_script([p for p in PAGES if p["url"] in BUILT]) + "\n</body>", 1)
    with open(idx, "w", encoding="utf-8") as f:
        f.write(html)
    print("index search script added")

    page("lakes.html",
         "Indiana Fishing Lakes: 12 Verified Lakes with Ramps & Species | Hoosier Fishing Directory",
         "Twelve verified Indiana fishing lakes &mdash; Monroe, Patoka, Brookville, Geist, Eagle Creek, Wawasee and more &mdash; with species, boat ramps, shore access and places to stay.",
         lakes_body())
    page("rivers.html",
         "Indiana Rivers & Creeks for Fishing: Wabash, White, Tippecanoe & More | Hoosier Fishing Directory",
         "Nine verified Indiana rivers and creeks for fishing &mdash; smallmouth streams, catfish rivers, and the Lake Michigan steelhead runs.",
         rivers_body())
    page("species.html",
         "Indiana Fish Species: Bass, Crappie, Walleye, Catfish, Muskie & More | Hoosier Fishing Directory",
         "Ten Indiana fish species &mdash; where they live, when they bite, how to catch them, and the size and bag limits.",
         species_body())
    page("gear.html",
         "Indiana Fishing Gear Guides: Rods, Reels, Tackle, Finders & Waders | Hoosier Fishing Directory",
         "Beginner fishing gear for Indiana water &mdash; rods, reels, tackle, fish finders and waders, with prices dated to the day they were checked.",
         gear_hub_body())
    page("best-rod.html",
         "Best Fishing Rod for Beginners in Indiana | Hoosier Fishing Directory",
         "Five beginner fishing rods from $25 to $60 &mdash; Ugly Stik GX2, Berkley Cherrywood, KastKing Perigee II and a dock rod.",
         rod_body())
    page("best-reel.html",
         "Best Fishing Reel for Beginners in Indiana | Hoosier Fishing Directory",
         "Four beginner spinning reels &mdash; Daiwa Crossfire LT, Pflueger President, Shimano Sienna and KastKing Sharky III.",
         reel_body())
    page("tackle.html",
         "Fishing Tackle Starter Kit for Indiana | Hoosier Fishing Directory",
         "A first tackle box for about $50 &mdash; kit, soft plastics, crankbait, hooks and bobbers, jig heads.",
         tackle_body())
    page("fish-finders.html",
         "Best Fish Finder for Indiana Lakes | Hoosier Fishing Directory",
         "Four fish finders for Indiana reservoirs &mdash; Garmin Striker 4, Striker Vivid 4cv, Lowrance HOOK Reveal 5 and the Striker 7sv.",
         finders_body())
    page("waders.html",
         "Best Waders for Indiana Bank Fishing | Hoosier Fishing Directory",
         "Three waders for Indiana bank fishing &mdash; TIDEWE bootfoot, FROGG TOGGS breathable, HISEA neoprene.",
         waders_body())
    page("first-trip.html",
         "Your First Fishing Trip in Indiana: License, Gear & Where to Go | Hoosier Fishing Directory",
         "First fishing trip in Indiana: license prices, where to go first, what to bring, and the rules that matter on day one.",
         prose_page("Start here", "Your first fishing trip in Indiana",
                    "License prices, where to go first, what to bring, and the rules that matter on day one.",
                    FIRST_TRIP_PROSE))
    page("how.html",
         "How Hoosier Fishing Directory Runs | Hoosier Fishing Directory",
         "How this Indiana fishing directory runs &mdash; the pages, the affiliate model, and the sister sites.",
         prose_page("Behind the curtain", "How this site runs",
                    "One boring niche \u2014 Indiana fishing \u2014 searched by anglers every single day. A small directory that answers those searches a couple of pages at a time, and earns from the gear and stay links on those pages. Here\u2019s the whole machine.",
                    HOW_PROSE))
    page("about.html",
         "About Hoosier Fishing Directory | Indiana Fishing Lakes, Rivers & Gear",
         "Indiana fishing directory \u2014 lakes, rivers, and creek access across Indiana, plus the gear that works on them.",
         prose_page("About", "About Hoosier Fishing Directory",
                    "Indiana fishing directory \u2014 lakes, rivers, and creek access across Indiana, plus the gear that works on them.",
                    ABOUT_PROSE))
    page("privacy.html",
         "Privacy Policy | Hoosier Fishing Directory",
         "What Hoosier Fishing Directory collects (nothing, directly) and how to reach us.",
         prose_page("Site info", "Privacy Policy",
                    "Last updated: December 1, 2026. Short version: this site does not collect your personal information directly, and it does not sell or share anything for marketing.",
                    PRIVACY_PROSE))
    page("disclosure.html",
         "Affiliate Disclosure | Hoosier Fishing Directory",
         "How Hoosier Fishing Directory earns from gear and stay links \u2014 and what it does not earn yet.",
         prose_page("Site info", "Affiliate Disclosure",
                    "The plain version first: some links on this site may earn the site a small commission if you buy or book through them. It never costs you extra, and it never changes what we recommend.",
                    DISCLOSURE_PROSE))
    page("contact.html",
         "Contact | Hoosier Fishing Directory",
         "How to reach the Hoosier Fishing Directory \u2014 corrections, missing lakes, gear questions.",
         prose_page("Site info", "Contact",
                    "Email is the way to reach this site \u2014 corrections, a lake we missed, a ramp that closed, a gear question, or a broken link.",
                    CONTACT_PROSE))
    page("articles.html",
         "Fishing Articles: Indiana Lakes, Gear & Seasonal Tips | Hoosier Fishing Directory",
         "One article a week on Indiana fishing &mdash; gear, spots, seasonal fishing, trip planning, and how-tos.",
         articles_index_body())
    for a in ARTICLES:
        page(a["slug"],
             a["title"] + " | Hoosier Fishing Directory",
             a["blurb"], article_body(a))

    urls = [p["url"] for p in PAGES]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        loc = DOMAIN + ("/" if u == "index.html" else "/" + u)
        sm.append(f'  <url><loc>{loc}</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq></url>')
    sm.append("</urlset>")
    write_raw("sitemap.xml", "\n".join(sm) + "\n")
    write_raw("robots.txt",
              f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
    # No AdSense pub ID yet: fishing has not applied. Do NOT copy baseball's
    # pub-5227007751752536 here. Empty ads.txt until fishing's own application.
    write_raw("ads.txt", "")
    write_raw("googlee103a23f0f84c2b7.html",
              "google-site-verification: googlee103a23f0f84c2b7.html")
    write_raw("README.md", README_TEXT)

README_TEXT = """# Hoosier Fishing Directory

Indiana fishing in one place: lakes, rivers and creek access, fish species,
and beginner gear guides. Fourth hands-off directory, same model as Hoosier
Diamond Directory (baseball), Hoosier Softball Diamond Directory, and
Hoosier Small-Town Weekends.

Static site, built by `python3 build.py`, deployed on Vercel (free Hobby).
Live: https://hoosier-fishing-directory.vercel.app
Contact: hoosierdiamonddirectory@gmail.com

## Pages (18 at launch, Dec 1, 2026)

- `index.html` — home, hero (Monroe Lake aerial), search, featured spot: Monroe Lake
- `lakes.html` — 12 verified Indiana lakes (Monroe, Patoka, Brookville, Geist,
  Eagle Creek, Wawasee, Maxinkuckee, Morse, Salamonie, Mississinewa, Hardy,
  Lake Lemon) + 5-product gear block (the ported play: hub page carries gear)
  + "Where to stay" and "Where to eat" blocks where verified (11 lakes have
  stay blocks; Morse Reservoir stays were not covered in the Dec 1 research
  pass — follow-up for the daily runs. 9 lakes have eat blocks; Maxinkuckee,
  Hardy and Lemon have none yet — only search-only restaurant candidates were
  found for those, and they stay out until their own page is opened.)
- `rivers.html` — 9 verified rivers/creeks (Wabash, White E/W Fork, Tippecanoe,
  St. Joseph, Maumee, Sugar Creek, Blue River, Eel River)
- `species.html` — 10 species with limits (confirm in the current DNR guide)
- `gear.html` — gear hub; `best-rod.html` (5 picks), `best-reel.html` (4),
  `tackle.html` (6), `fish-finders.html` (4), `waders.html` (3)
- `first-trip.html` — license prices verified from DNR (resident annual $23,
  nonresident $60, 1-day $10/$15, trout/salmon stamp $11, senior $3)
- `how.html`, `about.html`, `privacy.html`, `disclosure.html`, `contact.html`
- `articles.html` + `article-winter-fishing-indiana.html` (first article)
- `sitemap.xml`, `robots.txt`, `ads.txt` (empty until AdSense applies),
  `googlee103a23f0f84c2b7.html` (same Search Console token as the other sites)

## Photos

Real Wikimedia Commons photos only, never AI-generated. 9 photos at launch
(see PHOTO-CREDITS.md): Monroe hero (Doc Searls, CC BY 2.0), Patoka (Sarah
Ewart, CC BY-SA 3.0), Brookville Dam (Wilson44691, CC0), Wawasee (Chris Light,
CC BY-SA 4.0), Eagle Creek (ComplexRational, CC BY-SA 4.0), Tippecanoe River
(Chris Light, CC BY-SA 4.0), Wabash River (Ken Lund, CC BY-SA 2.0), Sugar Creek
(Daniel Schwen, CC BY-SA 4.0), bank fishing at Tipsaw Lake (USDA Forest
Service, public domain). Lakes without a verified Commons photo have no photo.

## Money / affiliates (Dec 1, 2026)

- Amazon Associates LIVE (tag hoosierdiamon-20). All gear links are Amazon.
- Dick's via CJ: PENDING (applied Nov 27, 2026). No Dick's links yet.
- Bass Pro / Cabela's via Impact: NOT APPLIED — Impact account 8341845 has no
  Brands Marketplace access (same block as Wilson/Walmart/Scheels). Fix route:
  Impact support message in the daily-growth checks. Do not claim approval.
- Tackle Warehouse (Awin), Karl's, Simms, Pure Fishing (CJ), Tackle Direct
  (Rakuten), Garmin: NOT YET APPLIED. No rates claimed.
- Booking.com via CJ: PENDING — stay links are plain search links for now.
- Vrbo via Expedia Group Travel Creator Program: ACCEPTED Nov 30, 2026.
  Vrbo property links are plain links until converted to tracked Creator Hub
  links (vrbo.com/affiliate/<code>); conversion needs the dashboard.
- Restaurants: NO affiliate — plain helpful links only.

## Purchase-link pattern (Dec 1, 2026)

All gear pages built to ~/workspace/hoosier-diamond-link-design-pattern-dec1.md
from day one: Quick Picks table, full-width navy button with the price in it,
one award label per product, 2-3 reason bullets + one honest "Keep in mind"
drawback + "Bottom line". Prices are dated to the day each was actually
checked (Nov 10-30, 2026) — never stamp a fresh date without a re-check.
ASINs re-verified name-by-name before publish (see the baseball JUGS/Bownet
catch: B003NRV8V2 is a net, not JUGS balls).

## Featured spot

Home features one lake/river per build — #1 is Monroe Lake (Dec 1, 2026).
The feature rotates when new pages/articles land, not on a fixed date.

## Indexing plan (paced — Google's daily quota is small)

Search Console: add property https://hoosier-fishing-directory.vercel.app/
(URL-prefix, hoosierdiamonddirectory@gmail.com). Verification file is already
in the repo root (same per-account token as baseball/softball). Submit sitemap,
then request indexing 1-2 pages/day in this order:
1. `/` (home)  2. `/lakes.html`  3. `/rivers.html`  4. `/species.html`
5. `/best-rod.html`  6. `/best-reel.html`  7. `/tackle.html`
8. `/fish-finders.html`  9. `/first-trip.html`  10. `/gear.html`
11. `/waders.html`  12. `/articles.html`
13. `/article-winter-fishing-indiana.html`  14. `/how.html`
15. `/about.html`  16. `/contact.html`  17. `/privacy.html`  18. `/disclosure.html`
Expect indexing to take weeks; the sitemap does most of the work over time.

## AdSense watch

Apply the first time the site qualifies: 15-30+ original pages,
About/Contact/Privacy live, clean nav, no placeholders, steady traffic.
Launch has 18 pages — the bar is nearly met on pages, but traffic is ~0, so
DO NOT apply yet. Watch in the daily runs; apply the moment it clears the
bar. Flag Eric immediately if identity/payment/tax details are needed.
Do NOT use baseball's pub ID (pub-5227007751752536) — that is baseball's.

## Daily growth routine

Check fishing Facebook groups for questions and reply helpfully (as the
Hoosier Fishing Directory Page, never as Eric), post 2-3 Pinterest pins a
day, publish or improve one page a day. Weekly article run Mondays (rotation:
gear, spots, seasonal, trip planning, how-tos). Weekly link refresh Fridays
(re-check approvals, swap newly approved links in, fix stale prices and
re-date only after a real re-check).

## Sources

Full per-lake/per-river source list: research-report.md in this folder.
Key sources: Indiana DNR fish surveys and property pages (in.gov), US Army
Corps, Visit Indiana, DNR license-fees page (updated Sep 4, 2026). Species
limits are from the 2026-27 Indiana Fishing Regulation Guide as reported by
multiple sources citing DNR — confirm in the official guide before fishing.
Conflicts left OUT of the site: Hardy Lake motor rule (DNR sources differ),
Wawasee/Geist/Morse horsepower claims (secondary sites vs 312 IAC rules),
Brookville ramp count (10 survey vs 9 property page), Free Fishing Days 2026
dates (secondary only), stocked-trout waters list (use DNR stocking dashboard).
"""

if __name__ == "__main__":
    main()
