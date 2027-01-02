#!/usr/bin/env python3
"""Build the Hoosier Fishing Directory static site.

Copies the proven Hoosier Diamond / Softball Directory template (inline CSS,
sticky navy header, light theme) and assembles fishing pages. Run: python3 build.py
"""
import datetime
import json
import os
import re
import subprocess

HDD = "/home/hatch/workspace/hoosier-diamond-directory"
OUT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://hoosier-fishing-directory.vercel.app"
SITE = "Hoosier Fishing Directory"
EMAIL = "hoosierdiamonddirectory@gmail.com"
TODAY = datetime.date.today().isoformat()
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
# Nav flex-wrap: wrap adopted deliberately Dec 11, 2026 (Supervisor: fixed
# clipping on baseball, consistency wins). Template CSS comes from baseball.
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
      .spotimg { width:100%; height:auto; border-radius:10px; display:block; margin:10px 0 4px; }
      .gearhero img { width:100%; height:auto; border-radius:10px; display:block; margin:10px 0 4px; }
      .cardimg { width:100%; height:150px; object-fit:cover; border-radius:8px; display:block; margin:0 0 10px; }
      .nextstep-card .cardimg { height:110px; }
      .staycard .cardimg { height:120px; }
      .pickthumb { width:72px; height:54px; object-fit:cover; border-radius:6px; display:block; margin-bottom:6px; }
      .staycard { border:1px solid var(--line); border-radius:10px; padding:12px 14px; margin-bottom:10px; background:var(--surface); }
      .staycard h4 { margin:0 0 4px; font-size:1rem; }
      .staycard p { font-size:.92rem; margin:0 0 6px; }
      .nextsteps { margin:16px 0 18px; }
      .nextsteps h2 { font-size:1.08rem; margin:0 0 8px; }
      .nextsteps-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:10px; }
      .nextstep-card { display:block; background:#eef6f3; border:1px solid #b9d8ca; border-radius:12px; padding:13px 14px; color:var(--ink); text-decoration:none; min-height:92px; }
      .nextstep-card:hover, .nextstep-card:focus-visible { background:#e2f1ea; border-color:#2e8b8b; }
      .nextstep-card strong { display:block; color:var(--navy); font-size:1rem; line-height:1.25; margin-bottom:5px; }
      .nextstep-card span { display:block; color:var(--muted); font-size:.88rem; line-height:1.35; }
      .nextstep-card em { display:block; color:#176b6b; font-style:normal; font-weight:800; font-size:.86rem; margin-top:8px; }
      @media (max-width:700px) { .nextsteps-grid { grid-template-columns:1fr; } .nextstep-card { min-height:0; } }
</style>""")

_ni = _hdd_index.find("/* mobile nav toggle")
_nj = _hdd_index.find("</script>", _ni)
NAVJS = _hdd_index[_ni:_nj]

NAV = [
    ("index.html", "Home"),
    ("lakes.html", "Lakes"),
    ("rivers.html", "Rivers & Creeks"),
    ("canoe-kayak-rentals.html", "Rentals"),
    ("find-a-spot.html", "Find a Spot"),
    ("species.html", "Fish Species"),
    ("gear.html", "Gear"),
    ("first-trip.html", "First Trip"),
    ("articles.html", "Articles"),
    ("daily-trivia.html", "Daily Trivia"),
]

BUILT = {"index.html", "lakes.html", "rivers.html", "species.html", "gear.html",
         "best-rod.html", "best-reel.html", "tackle.html", "fish-finders.html",
         "waders.html", "first-trip.html", "privacy.html",
         "disclosure.html", "articles.html", "article-winter-fishing-indiana.html",
         "article-best-bass-lures-indiana.html", "article-spring-crappie-indiana.html",
         "article-ice-fishing-indiana.html",
         "article-fall-fishing-indiana.html",
         "article-largemouth-bass-indiana.html",
         "article-crappie-indiana.html",
         "article-catfish-indiana.html",
         "article-smallmouth-bass-indiana.html",
         "article-walleye-indiana.html", "article-steelhead-indiana.html",
         "article-sauger-indiana.html", "article-bluegill-indiana.html",
         "article-biggest-fishing-tournaments-indiana-2027.html",
         "best-fishing-line.html", "best-tackle-box.html",
         "monroe-lake.html", "patoka-lake.html", "brookville-lake.html",
         "wawasee-lake.html",
         "wabash-river.html", "tippecanoe-river.html", "seasonal-species-calendar.html",
         "maxinkuckee-lake.html", "geist-reservoir.html", "eagle-creek-reservoir.html",
         "white-river.html", "st-joseph-river.html", "maumee-river.html", "find-a-spot.html", "best-fishing-lakes-indiana.html",
         "contact.html", "about.html", "canoe-kayak-rentals.html",
         "fishing-tournaments-indiana.html", "free-fishing-days-indiana.html",
         "trout-stocking-indiana.html", "fishing-report-indiana.html",
         "winter-fishing-indiana-2026-27.html", "monroe-vs-patoka-lake.html",
         "lake-michigan-pier-fishing-indiana.html", "morse-reservoir.html", "daily-trivia.html"}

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
        <span><a href="about.html">About</a> &middot; Contact: <a href="contact.html">Contact</a> &middot; <a href="mailto:{EMAIL}">{EMAIL}</a> &middot; <a href="https://hoosier-diamond-directory.vercel.app/" target="_blank" rel="noopener">Hoosier Diamond Directory (baseball)</a> &middot; <a href="https://hoosier-softball-diamond-directory.vercel.app/" target="_blank" rel="noopener">Hoosier Softball Diamond Directory</a> &middot; <a href="privacy.html">Privacy Policy</a> &middot; <a href="disclosure.html">Affiliate Disclosure</a></span>
        <span>Listings &amp; prices are typical ranges unless a price is shown, verified before anything goes public. Fishing rules change &mdash; always confirm size and bag limits in the current Indiana DNR Fishing Regulation Guide before you fish.</span>
      </div>
    </footer>"""

# SEO Dec 13 night (Eric): trimmed titles/metas, money/seasonal first.
TITLE_OVERRIDES = {'article-sauger-indiana.html': 'Sauger Stack Below Ohio River Dams All Winter', 'about.html': 'About Hoosier Fishing Directory | Indiana Fishing', 'article-catfish-indiana.html': 'Catfish in Indiana: Where, When & How to Catch Them', 'article-crappie-indiana.html': 'Crappie in Indiana: Where, When & How to Catch Them', 'article-fall-fishing-indiana.html': 'Fall Fishing in Indiana: Walleye, Muskie & Bass', 'article-ice-fishing-indiana.html': 'Indiana First Ice: Which Lakes Freeze First?', 'article-largemouth-bass-indiana.html': 'Largemouth Bass in Indiana: Where, When & How', 'article-smallmouth-bass-indiana.html': 'Smallmouth Bass in Indiana: Where, When & How', 'article-walleye-indiana.html': 'Walleye in Indiana: Where, When & How to Catch Them', 'article-winter-fishing-indiana.html': 'Winter Fishing in Indiana: Where to Go When Cold', 'articles.html': 'Fishing Articles: Indiana Lakes, Gear & Seasons', 'best-fishing-lakes-indiana.html': 'Best Fishing Lakes in Indiana, Ranked: 12 Lakes', 'best-reel.html': 'Best Fishing Reel for Beginners in Indiana', 'best-rod.html': 'Best Fishing Rod for Beginners in Indiana', 'brookville-lake.html': 'Brookville Lake Fishing Guide: Walleye & Muskie', 'canoe-kayak-rentals.html': 'Canoe & Kayak Rentals in Indiana: River Liveries', 'eagle-creek-reservoir.html': 'Eagle Creek Reservoir Fishing Guide | Indianapolis', 'find-a-spot.html': 'Find Your Fishing Spot in Indiana by Fish & Region', 'first-trip.html': 'Your First Fishing Trip in Indiana: License & Gear', 'fishing-report-indiana.html': "Indiana Fishing Report: What's Biting This Week", 'fishing-tournaments-indiana.html': 'Indiana Fishing Tournaments: 2027 Calendar', 'free-fishing-days-indiana.html': 'Indiana Free Fishing Days: Fish Without a License', 'gear.html': 'Indiana Fishing Gear Guides: Rods, Reels & Waders', 'geist-reservoir.html': 'Geist Reservoir Fishing Guide: Bass & Crappie', 'lake-michigan-pier-fishing-indiana.html': 'Lake Michigan Pier Fishing in Indiana: Steelhead', 'lakes.html': 'Indiana Fishing Lakes: 12 Verified Lakes & Ramps', 'maumee-river.html': 'Maumee River Fishing Guide: Walleye Run & Hosey Dam', 'maxinkuckee-lake.html': 'Lake Maxinkuckee Fishing Guide: Walleye & Bass', 'monroe-lake.html': 'Monroe Lake Fishing Guide: Ramps & Shore Access', 'monroe-vs-patoka-lake.html': 'Monroe Lake vs Patoka Lake: Which to Fish?', 'patoka-lake.html': 'Patoka Lake Fishing Guide: Ramps & Bass Rule', 'rivers.html': 'Indiana Rivers & Creeks for Fishing: Wabash & More', 'seasonal-species-calendar.html': 'Indiana Fishing Seasons: What Bites Each Month', 'species.html': 'Indiana Fish Species: Bass, Crappie & Walleye', 'st-joseph-river.html': 'St. Joseph River Fishing Guide: Steelhead & Salmon', 'tackle.html': 'Fishing Tackle Starter Kit for Indiana', 'tippecanoe-river.html': 'Tippecanoe River Fishing Guide: Smallmouth & Walleye', 'trout-stocking-indiana.html': 'Indiana Trout Stocking: Lakes Open, Streams Catch-and-Release', 'wabash-river.html': 'Wabash River Fishing Guide: Flatheads & Walleye', 'wawasee-lake.html': 'Lake Wawasee Fishing Guide: Bass, Pike & Panfish', 'white-river.html': 'White River Fishing Guide: Smallmouth & Catfish', 'winter-fishing-indiana-2026-27.html': 'Indiana Winter Fishing 2026-27: Steelhead & Ice'}
META_OVERRIDES = {'article-sauger-indiana.html': 'Sauger fishing in Indiana: winter jigging below the Ohio River dams at Markland, McAlpine, Cannelton, Newburgh and J.T. Myers, access, and the 14-inch limit.', 'article-catfish-indiana.html': 'Catfish in Indiana: trophy flatheads on the Wabash, channel cats in reservoirs, best baits, seasons, and size and bag limits.', 'article-crappie-indiana.html': 'Crappie in Indiana: Monroe and Patoka brush piles, spring spawn timing, jigs and minnows, and the 25-fish daily limit explained.', 'article-ice-fishing-indiana.html': 'Ice fishing in Indiana: first-ice watch checked Dec 26, 2026, northern lakes to watch, DNR safety rules, and a pre-season gear checklist.', 'article-smallmouth-bass-indiana.html': 'Smallmouth bass in Indiana: Tippecanoe and White River riffles, best lures, peak seasons, and river slot limits explained.', 'article-walleye-indiana.html': 'Walleye in Indiana: Brookville and Maumee runs, stocked reservoirs, trolling and jigging tactics, seasons, and size limits.', 'article-winter-fishing-indiana.html': 'Winter fishing in Indiana: steelhead tributaries, Lake Michigan piers, sauger below Ohio River dams, and first ice on northern lakes.', 'best-fishing-lakes-indiana.html': 'The 12 Indiana fishing lakes this directory has verified, ranked by size, species, access and shore fishing, with a comparison table.', 'canoe-kayak-rentals.html': 'Float a river or paddle a lake without owning a boat: twelve verified Indiana canoe and kayak rentals, with shuttle service where it exists.', 'eagle-creek-reservoir.html': "Indianapolis's quiet crappie lake: 1,350 acres in Eagle Creek Park, 10-horsepower limit, fishing pier, white crappie, catfish and bass.", 'fishing-report-indiana.html': "Indiana's weekly fishing report: what the DNR reports on each water, plus USGS river flows. Checked December 28, 2026.", 'fishing-tournaments-indiana.html': "Indiana's 2027 bass tournament calendar: MLF Phoenix BFL, Hoosier Open, Indiana Bass Federation and Fishers of Men, with lakes and launches.", 'free-fishing-days-indiana.html': 'Four days a year Indiana residents fish public water without a license. 2026 dates are past; 2027 dates update here when DNR posts them.', 'lake-michigan-pier-fishing-indiana.html': "December pier fishing on Indiana's Lake Michigan shore: whitefish, lake trout and chrome steelhead at Michigan City and Portage. Checked Dec 12, 2026.", 'lakes.html': 'Twelve verified Indiana fishing lakes: Monroe, Patoka, Brookville, Geist, Eagle Creek, Wawasee and more, with ramps, species and shore access.', 'maumee-river.html': "Indiana's best spring walleye run: the Maumee from Fort Wayne to the Ohio line, Hosey Dam, sauger, smallmouth and white bass.", 'maxinkuckee-lake.html': "Indiana's second-largest natural lake: 1,910 acres near Culver, growing walleye fishery, bass, and one free public ramp.", 'monroe-lake.html': "Indiana's largest inland lake: 10,750 acres of crappie, bass, catfish and walleye near Bloomington, 9 ramps and Paynetown causeway bank fishing.", 'monroe-vs-patoka-lake.html': "Indiana's two biggest reservoirs head to head: Monroe (10,750 acres) vs Patoka (8,800): ramps, fees, species, shore access and verdicts.", 'patoka-lake.html': "Indiana's second-largest reservoir: 8,800 acres near French Lick, bass, crappie, catfish, stocked walleye and a 15-inch largemouth minimum.", 'st-joseph-river.html': "Indiana's Lake Michigan steelhead river: salmon and steelhead through South Bend and Mishawaka, plus top smallmouth fishing the rest of the year.", 'tippecanoe-river.html': "Indiana's premier smallmouth river: 182 miles from Winamac to Lafayette, Oakdale Dam tailwater walleye and a September-October peak.", 'trout-stocking-indiana.html': 'Indiana trout in January: streams are catch-and-release through Apr 14 and inland lakes stay open to keep fish. All 18 fall-stocked waters, DNR targets.', 'wawasee-lake.html': "Indiana's largest natural lake: 3,410 acres near Syracuse, largemouth, northern pike, bluegill, perch, one free ramp and weed-flat fishing.", 'white-river.html': "Indiana's central river: 362 miles of smallmouth water through Indianapolis, Williams Dam stretch and trophy flatheads on summer nights.", 'winter-fishing-indiana-2026-27.html': 'Indiana winter fishing 2026-27: January steelhead in Lake Michigan tributaries, first-ice watch, Ohio River sauger, and trout streams catch-and-release through April 14. Checked January 1, 2027.'}
ARTICLE_PAGES = {
'monroe-lake.html',
'patoka-lake.html',
'monroe-vs-patoka-lake.html',
'brookville-lake.html',
'wawasee-lake.html',
'wabash-river.html',
'tippecanoe-river.html',
'maxinkuckee-lake.html',
'geist-reservoir.html',
'eagle-creek-reservoir.html',
'white-river.html',
'st-joseph-river.html',
'maumee-river.html',
'lake-michigan-pier-fishing-indiana.html',
'winter-fishing-indiana-2026-27.html',
'fishing-report-indiana.html',
'best-fishing-lakes-indiana.html',
'morse-reservoir.html',
'article-biggest-fishing-tournaments-indiana-2027.html'
}
TITLE_OVERRIDES['morse-reservoir.html'] = 'Morse Reservoir Fishing Guide: Ramps & Shore Spots'
META_OVERRIDES['morse-reservoir.html'] = 'Morse Reservoir fishing: 1,500 acres near Cicero and Noblesville, bass, crappie, catfish and hybrid stripers, marina and park ramps, bank fishing at Morse Park.'
TITLE_OVERRIDES['article-biggest-fishing-tournaments-indiana-2027.html'] = "Indiana's Biggest Fishing Tournaments in 2027: $22,000 First Place"
META_OVERRIDES['article-biggest-fishing-tournaments-indiana-2027.html'] = "Indiana's largest 2027 fishing tournaments ranked: MLF BFL $22,000 first place, King Kat catfish at Evansville, Hoosier Open, Slab Masters crappie, kayak championship. Checked Dec 28, 2026."
TITLE_OVERRIDES['article-steelhead-indiana.html'] = 'Winter Steelhead Are In: Trail Creek & St. Joseph'
META_OVERRIDES['article-steelhead-indiana.html'] = 'Steelhead fishing in Indiana: winter-run fish in Trail Creek and the St. Joseph River, public access, spawn bags and spoons, and the $11 trout/salmon stamp.'

def json_ld(filename, title, description, faq=None, og_image='monroe-lake-hero.jpg'):
    """Structured data (Dec 2, 2026): WebPage on every page; FAQPage when the
    page carries an FAQ block. Built with json.dumps so quotes stay valid."""
    page_data = {"@context": "https://schema.org", "@type": "WebPage",
                 "name": title, "description": description,
                 "url": f"{DOMAIN}/{filename}",
                 "isPartOf": {"@type": "WebSite", "name": SITE, "url": DOMAIN + "/"}}
    out = ['<script type="application/ld+json">' + json.dumps(page_data) + '</script>']
    if filename != "index.html":
        crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList",
                 "itemListElement": [
                     {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
                     {"@type": "ListItem", "position": 2, "name": title.split(" | Hoosier")[0],
                      "item": f"{DOMAIN}/{filename}"}]}
        out.append('<script type="application/ld+json">' + json.dumps(crumb) + '</script>')
    if filename.startswith("article-") or filename in ARTICLE_PAGES:
        art = {"@context": "https://schema.org", "@type": "Article",
               "headline": title.split(" | Hoosier")[0], "description": description,
               "image": f"{DOMAIN}/{og_image}", "url": f"{DOMAIN}/{filename}",
               "mainEntityOfPage": f"{DOMAIN}/{filename}",
               "dateModified": TODAY,
               "author": {"@type": "Organization", "name": SITE, "url": DOMAIN + "/"},
               "publisher": {"@type": "Organization", "name": SITE, "url": DOMAIN + "/"}}
        out.append('<script type="application/ld+json">' + json.dumps(art) + '</script>')
    if faq:
        faq_data = {"@context": "https://schema.org", "@type": "FAQPage",
                    "mainEntity": [{"@type": "Question", "name": q,
                                    "acceptedAnswer": {"@type": "Answer", "text": a}}
                                   for q, a in faq]}
        out.append('<script type="application/ld+json">' + json.dumps(faq_data) + '</script>')
    return "\n    ".join(out)


# Dec 13, 2026 bottleneck fix: real Commons heroes for imageless money/seasonal
# pages (eye-checked files, max 1200px q78). og:image + on-page photo + credit.
HERO_PHOTOS = {
 "best-tackle-box.html": ("tackle-box-hero.jpg", 1200, 799, "An open tackle box full of lures, hooks and bobbers on a wooden dock, rod alongside", "Open tackle box on a dock &mdash; 350z33, CC BY-SA 3.0, via Wikimedia Commons."),
 "best-fishing-line.html": ("fishing-line-hero.jpg", 1200, 960, "Two spools of multicolour braided fishing line stacked", "Spools of braided fishing line &mdash; George Chernilevsky, CC BY 4.0, via Wikimedia Commons."),
 "best-fishing-lakes-indiana.html": ("best-lakes-hero.jpg", 1200, 799, "Aerial view of Salamonie Lake and dam winding through Indiana farmland", "Salamonie Lake aerial, Indiana &mdash; formulanone, CC BY-SA 2.0, via Wikimedia Commons."),
 "article-fall-fishing-indiana.html": ("fall-fishing-hero.jpg", 1200, 799, "Two anglers wading and casting in misty golden fall light on a river", "Fall fishing at sunrise &mdash; Jacob W. Frank, public domain, via Wikimedia Commons."),
 "article-winter-fishing-indiana.html": ("winter-fishing-hero.jpg", 1200, 815, "Anglers in rain gear winter steelhead fishing from a drift boat, rod bent", "Winter steelhead fishing &mdash; Doug Wilson, public domain, via Wikimedia Commons."),
 "article-spring-crappie-indiana.html": ("spring-crappie-hero.jpg", 1200, 900, "An angler in a boat holding up a large black crappie", "Black crappie &mdash; U.S. Fish and Wildlife Service Mountain-Prairie, public domain, via Wikimedia Commons."),
 "maumee-river.html": ("maumee-river-hero.jpg", 1200, 780, "The Maumee River at Fort Wayne, Indiana, tree-lined banks under a clear sky", "Three Rivers, Fort Wayne &mdash; Momoneymoproblemz, CC BY-SA 3.0, via Wikimedia Commons."),
}

def add_subids(filename, body):
    # Jan 1 attribution audit: per-page subIDs so clicks are attributable
    # to fishing + page (Awin clickref, CJ sid). Amazon/Expedia short
    # links have no subID param; their tag/affiliate code is the tracker.
    slug = "fishing-" + filename[:-5][:40]
    body = re.sub(r'(https://www\.awin1\.com/cread\.php\?[^"]*?)(?=")',
                  lambda m: m.group(1) if "clickref=" in m.group(1)
                  else m.group(1) + "&clickref=" + slug, body)
    body = re.sub(r'(https://www\.kqzyfj\.com/click-[^"]*?)(?=")',
                  lambda m: m.group(1) if "sid=" in m.group(1)
                  else m.group(1) + "&sid=" + slug, body)
    return body

# Jan 2 Eric direction: click items need pictures. Every clickable card
# (intent/next-step, gear picks, hub/article/lake/river/species cards,
# stay/rental/eat cards) and Quick Picks row carries a real, eye-checked
# photo already on the site (PHOTO-CREDITS.md; contact-sheet verified
# Jan 2). Alt text names what the photo actually shows, never a product
# or property it is not.
CARD_PHOTOS = {
 "index.html": ("monroe-lake-hero.jpg", "Aerial view of Monroe Lake in fall"),
 "lakes.html": ("best-lakes-hero.jpg", "Aerial view of Salamonie Lake and dam in Indiana"),
 "best-fishing-lakes-indiana.html": ("best-lakes-hero.jpg", "Aerial view of Salamonie Lake and dam in Indiana"),
 "rivers.html": ("wabash-river.jpg", "The Wabash River in Indiana"),
 "find-a-spot.html": ("fishing-tipsaw-lake.jpg", "Bank fishing at sunrise on Tipsaw Lake"),
 "species.html": ("crappie.jpg", "A black crappie swimming"),
 "gear.html": ("tackle-box-hero.jpg", "An open tackle box full of lures on a dock"),
 "best-rod.html": ("fishing-rod-hero.jpg", "An angler holding a spinning rod over a lake at dusk"),
 "best-reel.html": ("fishing-reel-closeup.jpg", "A spinning reel on a rod over the water"),
 "best-fishing-line.html": ("fishing-line-hero.jpg", "Two spools of multicolour braided fishing line"),
 "best-tackle-box.html": ("tackle-box-hero.jpg", "An open tackle box full of lures on a dock"),
 "tackle.html": ("tackle-box-hero.jpg", "An open tackle box full of lures on a dock"),
 "fish-finders.html": ("best-lakes-hero.jpg", "Aerial view of Salamonie Lake and dam in Indiana"),
 "waders.html": ("waders-hero.jpg", "An angler in chest waders fly fishing mid-river"),
 "fishing-report-indiana.html": ("fishing-report-hero.jpg", "An angler in waders fly fishing a river"),
 "article-ice-fishing-indiana.html": ("ice-fishing.jpg", "An angler kneeling on ice reeling a fish through a hole"),
 "winter-fishing-indiana-2026-27.html": ("winter-hub-hero.jpg", "An angler kneeling on ice reeling a fish through a hole"),
 "article-winter-fishing-indiana.html": ("winter-fishing-hero.jpg", "Anglers winter steelhead fishing from a drift boat"),
 "article-fall-fishing-indiana.html": ("fall-fishing-hero.jpg", "Two anglers wading in misty golden fall light"),
 "article-spring-crappie-indiana.html": ("spring-crappie-hero.jpg", "An angler holding up a large black crappie"),
 "article-bluegill-indiana.html": ("bluegill.jpg", "A bluegill swimming"),
 "article-crappie-indiana.html": ("crappie.jpg", "A black crappie swimming"),
 "article-catfish-indiana.html": ("catfish.jpg", "A channel catfish swimming underwater"),
 "article-largemouth-bass-indiana.html": ("largemouth-bass.jpg", "A largemouth bass swimming underwater"),
 "article-smallmouth-bass-indiana.html": ("smallmouth-bass.jpg", "A smallmouth bass swimming underwater"),
 "article-walleye-indiana.html": ("walleye.jpg", "A walleye swimming"),
 "article-sauger-indiana.html": ("sauger.jpg", "An angler holding a sauger over a net"),
 "article-steelhead-indiana.html": ("winter-fishing-hero.jpg", "Anglers winter steelhead fishing from a drift boat"),
 "article-best-bass-lures-indiana.html": ("tackle-box-hero.jpg", "An open tackle box full of lures on a dock"),
 "article-biggest-fishing-tournaments-indiana-2027.html": ("tournament-weighin.jpg", "Anglers at a tournament weigh-in"),
 "fishing-tournaments-indiana.html": ("tournament-weighin.jpg", "Anglers at a tournament weigh-in"),
 "trout-stocking-indiana.html": ("rainbow-trout.jpg", "A rainbow trout swimming underwater"),
 "free-fishing-days-indiana.html": ("family-fishing.jpg", "Adults and children fishing from a wooden pier"),
 "first-trip.html": ("family-fishing.jpg", "Adults and children fishing from a wooden pier"),
 "canoe-kayak-rentals.html": ("sugar-creek-turkey-run.jpg", "Sugar Creek in Turkey Run State Park"),
 "monroe-lake.html": ("monroe-lake-hero.jpg", "Aerial view of Monroe Lake in fall"),
 "patoka-lake.html": ("patoka-lake.jpg", "Patoka Lake in Indiana"),
 "monroe-vs-patoka-lake.html": ("patoka-lake.jpg", "Patoka Lake in Indiana"),
 "brookville-lake.html": ("brookville-lake-dam.jpg", "Brookville Lake Dam from the overlook"),
 "wawasee-lake.html": ("lake-wawasee.jpg", "Lake Wawasee public access area"),
 "maxinkuckee-lake.html": ("lake-maxinkuckee.jpg", "Lake Maxinkuckee public access site at Culver"),
 "geist-reservoir.html": ("geist-reservoir.jpg", "Aerial view of Geist Reservoir near Fishers"),
 "eagle-creek-reservoir.html": ("eagle-creek-reservoir.jpg", "Aerial view of Eagle Creek Reservoir"),
 "morse-reservoir.html": ("morse-reservoir.jpg", "Morse Reservoir in Indiana"),
 "wabash-river.html": ("wabash-river.jpg", "The Wabash River in Indiana"),
 "tippecanoe-river.html": ("tippecanoe-river.jpg", "The Tippecanoe River through Norway, Indiana"),
 "white-river.html": ("white-river.jpg", "The White River in Indianapolis"),
 "st-joseph-river.html": ("st-joseph-river.jpg", "The St. Joseph River at Mishawaka, Indiana"),
 "maumee-river.html": ("maumee-river-hero.jpg", "The Maumee River at Fort Wayne, Indiana"),
 "lake-michigan-pier-fishing-indiana.html": ("lake-michigan-pier-hero.jpg", "A Lake Michigan pier and lighthouse in winter waves"),
 "seasonal-species-calendar.html": ("fall-fishing-hero.jpg", "Two anglers wading in misty golden fall light"),
 "articles.html": ("fishing-rod-hero.jpg", "An angler holding a spinning rod over a lake at dusk"),
}
HEADING_PHOTOS = [
 ("largemouth", CARD_PHOTOS["article-largemouth-bass-indiana.html"]),
 ("smallmouth", CARD_PHOTOS["article-smallmouth-bass-indiana.html"]),
 ("crappie", CARD_PHOTOS["article-crappie-indiana.html"]),
 ("bluegill", CARD_PHOTOS["article-bluegill-indiana.html"]),
 ("catfish", CARD_PHOTOS["article-catfish-indiana.html"]),
 ("walleye", CARD_PHOTOS["article-walleye-indiana.html"]),
 ("sauger", CARD_PHOTOS["article-sauger-indiana.html"]),
 ("muskie", CARD_PHOTOS["brookville-lake.html"]),
 ("trout", CARD_PHOTOS["trout-stocking-indiana.html"]),
 ("steelhead", CARD_PHOTOS["article-steelhead-indiana.html"]),
 ("salamonie", CARD_PHOTOS["best-fishing-lakes-indiana.html"]),
 ("mississinewa", CARD_PHOTOS["article-spring-crappie-indiana.html"]),
 ("lemon", CARD_PHOTOS["article-bluegill-indiana.html"]),
 ("hardy", CARD_PHOTOS["free-fishing-days-indiana.html"]),
 ("monroe", CARD_PHOTOS["monroe-lake.html"]),
 ("patoka", CARD_PHOTOS["patoka-lake.html"]),
 ("brookville", CARD_PHOTOS["brookville-lake.html"]),
 ("wawasee", CARD_PHOTOS["wawasee-lake.html"]),
 ("maxinkuckee", CARD_PHOTOS["maxinkuckee-lake.html"]),
 ("geist", CARD_PHOTOS["geist-reservoir.html"]),
 ("eagle creek", CARD_PHOTOS["eagle-creek-reservoir.html"]),
 ("morse", CARD_PHOTOS["morse-reservoir.html"]),
 ("wabash", CARD_PHOTOS["wabash-river.html"]),
 ("tippecanoe", CARD_PHOTOS["tippecanoe-river.html"]),
 ("white river", CARD_PHOTOS["white-river.html"]),
 ("st. joseph", CARD_PHOTOS["st-joseph-river.html"]),
 ("maumee", CARD_PHOTOS["maumee-river.html"]),
 ("sugar creek", CARD_PHOTOS["canoe-kayak-rentals.html"]),
 ("canoe", CARD_PHOTOS["canoe-kayak-rentals.html"]),
 ("kayak", CARD_PHOTOS["canoe-kayak-rentals.html"]),
 ("wader", CARD_PHOTOS["waders.html"]),
 ("reel", CARD_PHOTOS["best-reel.html"]),
 ("rod", CARD_PHOTOS["best-rod.html"]),
 ("line", CARD_PHOTOS["best-fishing-line.html"]),
 ("tackle", CARD_PHOTOS["tackle.html"]),
 ("finder", CARD_PHOTOS["fish-finders.html"]),
 ("ice", CARD_PHOTOS["article-ice-fishing-indiana.html"]),
]
def _card_img(photo, eager=False):
    src, alt = photo
    load = "" if eager else ' loading="lazy"'
    return f'<img class="cardimg" src="{src}" alt="{alt}"{load} />'
def _photo_for(block, filename):
    m = re.search(r'href="([a-z0-9-]+\.html)(?:#[^"]*)?"', block)
    if m and m.group(1) in CARD_PHOTOS:
        return CARD_PHOTOS[m.group(1)]
    head = re.sub(r"<[^>]+>", " ", block[:600]).lower()
    for key, photo in HEADING_PHOTOS:
        if key in head:
            return photo
    return CARD_PHOTOS.get(filename, CARD_PHOTOS["find-a-spot.html"])
def add_card_photos(filename, body):
    # Intent / next-step cards: picture first, then the ask.
    def nextstep(m):
        block = m.group(0)
        if "<img" in block:
            return block
        photo = _photo_for(block, filename)
        return re.sub(r'(<a class="nextstep-card"[^>]*>)', r"\1" + _card_img(photo, eager=True), block, count=1)
    body = re.sub(r'<a class="nextstep-card".*?</a>', nextstep, body, flags=re.S)
    # Article/hub/gear-pick cards (skip any already carrying a photo at
    # card level; nested eat staycards are handled below).
    def article_card(m):
        block = m.group(0)
        head = block.split('<div class="staycard">')[0]
        if 'class="cardimg"' in head or 'class="spotimg"' in head:
            return block
        photo = _photo_for(block, filename)
        return re.sub(r'(<article class="card[^"]*">)', r"\1\n  " + _card_img(photo), block, count=1)
    body = re.sub(r'<article class="card[^"]*">.*?</article>', article_card, body, flags=re.S)
    # Stay / rental / eat cards: area photo for the water on this page.
    def stay_card(m):
        block = m.group(0)
        if "<img" in block:
            return block
        photo = _photo_for(block, filename)
        return re.sub(r'(<div class="staycard">)', r"\1" + _card_img(photo), block, count=1)
    body = re.sub(r'<div class="staycard">.*?</div>', stay_card, body, flags=re.S)
    # Quick Picks rows are money clicks too: category thumb in product cell.
    if filename in {"best-rod.html","best-reel.html","best-fishing-line.html","best-tackle-box.html","tackle.html","fish-finders.html","waders.html"} and 'class="costs"' in body:
        src, alt = CARD_PHOTOS[filename]
        thumb = f'<img class="pickthumb" src="{src}" alt="{alt}" loading="lazy" />'
        body = re.sub(r'(<table class="costs">.*?<tbody>)(.*?)(</tbody>)',
                      lambda m: m.group(1) + re.sub(r'(<tr><td>[^<]*</td><td>)', r"\1" + thumb, m.group(2)) + m.group(3),
                      body, flags=re.S)
    # Early buy buttons on species landings get a pictured lead-in.
    early_photo = {
        "article-bluegill-indiana.html": CARD_PHOTOS["tackle.html"],
        "article-crappie-indiana.html": CARD_PHOTOS["tackle.html"],
        "article-catfish-indiana.html": CARD_PHOTOS["best-rod.html"],
        "article-ice-fishing-indiana.html": CARD_PHOTOS["article-ice-fishing-indiana.html"],
    }.get(filename)
    if early_photo and '<a class="buybtn"' in body:
        body = body.replace('<a class="buybtn"', _card_img(early_photo) + '<a class="buybtn"', 1)
    return body


def page(filename, title, description, body, extra_head="", faq=None, og_image="monroe-lake-hero.jpg"):
    body = add_subids(filename, body)
    title = TITLE_OVERRIDES.get(filename, title)
    description = META_OVERRIDES.get(filename, description)
    # Dec 16 bounce fix: visible next-step strip right under lede
    if filename != "index.html" and 'class="lede"' in body:
        # Dec 27 bounce fix: page-specific next steps above the fold on top pages
        next_steps = {
            "maxinkuckee-lake.html": '<strong>Next step:</strong> <a href="article-ice-fishing-indiana.html">First-ice watch</a> &middot; <a href="fishing-report-indiana.html">This week\'s report</a> &middot; <a href="article-walleye-indiana.html">Walleye guide</a>',
            "monroe-lake.html": '<strong>Next step:</strong> <a href="fishing-report-indiana.html">This week\'s report</a> &middot; <a href="article-crappie-indiana.html">Crappie guide</a> &middot; <a href="fishing-tournaments-indiana.html">2027 tournament calendar</a>',
            "patoka-lake.html": '<strong>Next step:</strong> <a href="fishing-report-indiana.html">This week\'s report</a> &middot; <a href="article-largemouth-bass-indiana.html">Largemouth guide</a> &middot; <a href="fishing-tournaments-indiana.html">2027 tournament calendar</a>',
            "article-ice-fishing-indiana.html": '<strong>Next step:</strong> <a href="gear.html">Indiana gear guides</a> &middot; <a href="best-rod.html">Beginner rod &amp; combo picks</a> &middot; <a href="lakes.html">Northern lake guides</a> &middot; <a href="winter-fishing-indiana-2026-27.html">Winter fishing hub</a>',
            "article-bluegill-indiana.html": '<strong>Next step:</strong> <a href="best-rod.html">Light panfish rod picks</a> &middot; <a href="gear.html">Indiana gear guides</a> &middot; <a href="lakes.html">Bluegill lake guides</a> &middot; <a href="article-ice-fishing-indiana.html">First-ice watch</a>',
            "article-crappie-indiana.html": '<strong>Next step:</strong> <a href="best-rod.html">Light panfish rod picks</a> &middot; <a href="gear.html">Indiana gear guides</a> &middot; <a href="lakes.html">Crappie lake guides</a> &middot; <a href="article-ice-fishing-indiana.html">First-ice watch</a>',
            "article-catfish-indiana.html": '<strong>Next step:</strong> <a href="best-rod.html">Medium-heavy rod picks</a> &middot; <a href="best-reel.html">Sturdy reel picks</a> &middot; <a href="best-fishing-line.html">20-30 lb line guide</a> &middot; <a href="tackle.html">Tackle starter kit</a>',
        }.get(filename, '<strong>Keep exploring:</strong> <a href="fishing-report-indiana.html">This week\'s fishing report</a> &middot; '
                 '<a href="article-ice-fishing-indiana.html">First-ice watch</a> &middot; '
                 '<a href="lakes.html">Indiana lake guides</a> &middot; '
                 '<a href="winter-fishing-indiana-2026-27.html">Winter fishing hub</a>')
        # Dec 31 bounce fix: top landing pages get three intent choices as
        # large tap targets instead of a generic four-link text strip.
        landing_cards = {
            "article-ice-fishing-indiana.html": (
                "Planning a first-ice trip? Pick your next step",
                [("wawasee-lake.html", "Pick the lake", "Start with Lake Wawasee, then compare the other northern waters that freeze first.", "Open the Wawasee guide &rarr;"),
                 ("fishing-report-indiana.html", "Check conditions first", "See the latest DNR entries and river readings before you plan around ice.", "Read this week's report &rarr;"),
                 ("gear.html", "Get the right gear", "Rods, reels, line, tackle and waders for a safe, simple first trip.", "Browse gear guides &rarr;")]),
            "article-bluegill-indiana.html": (
                "Want to catch more bluegill? Pick your next step",
                [("lakes.html", "Find a bluegill lake", "Compare Indiana lakes by species, ramps and shore access.", "Compare lake guides &rarr;"),
                 ("article-crappie-indiana.html", "Fish the same schools", "Crappie often hold near winter bluegill — here is the 25-fish rule and where to look.", "Read the crappie guide &rarr;"),
                 ("best-rod.html", "Use lighter tackle", "A light panfish setup makes small jigs and hand-size fish much more fun.", "See rod picks &rarr;")]),
            # Jan 1 extension: Dec 31 bounce fell 89% -> 62% after intent
            # cards on ice/bluegill/home, so the species rotation pages get
            # the same place / conditions / gear choices.
            "article-crappie-indiana.html": (
                "Want a limit of crappie? Pick your next step",
                [("monroe-lake.html", "Pick a crappie lake", "Start with Monroe Lake, then compare the other brush-pile lakes in the guide below.", "Open the Monroe guide &rarr;"),
                 ("article-bluegill-indiana.html", "Fish the same schools", "Bluegill often hold near winter crappie — and Indiana has no daily bluegill limit on most waters.", "Read the bluegill guide &rarr;"),
                 ("best-rod.html", "Use lighter tackle", "A light panfish setup casts small jigs farther and telegraphs soft bites.", "See rod picks &rarr;")]),
            "article-catfish-indiana.html": (
                "Chasing Indiana catfish? Pick your next step",
                [("wabash-river.html", "Pick catfish water", "The Wabash is Indiana's big catfish river, from channel cats to trophy flatheads.", "Open the Wabash guide &rarr;"),
                 ("fishing-report-indiana.html", "Check river conditions", "See the latest DNR entries and river readings before a night on the bank.", "Read this week's report &rarr;"),
                 ("best-rod.html", "Gear up heavier", "Medium-heavy rod picks that can handle current, cut bait and a big flathead.", "See rod picks &rarr;")]),
            "article-largemouth-bass-indiana.html": (
                "Want bigger largemouth? Pick your next step",
                [("patoka-lake.html", "Pick a bass lake", "Start with Patoka Lake, then compare the other Indiana bass waters below.", "Open the Patoka guide &rarr;"),
                 ("article-best-bass-lures-indiana.html", "Choose what to throw", "The lures that earn their keep in Indiana lakes, season by season.", "Read the lure guide &rarr;"),
                 ("fishing-report-indiana.html", "Check what's biting", "See the latest DNR entries before you pick a ramp this week.", "Read this week's report &rarr;")]),
            "article-smallmouth-bass-indiana.html": (
                "Want river smallmouth? Pick your next step",
                [("tippecanoe-river.html", "Fish the riffles", "The Tippecanoe is Indiana's premier smallmouth river — riffles, access and seasons.", "Open the Tippecanoe guide &rarr;"),
                 ("fishing-report-indiana.html", "Check river conditions", "River levels decide smallmouth trips. See the latest readings first.", "Read this week's report &rarr;"),
                 ("article-best-bass-lures-indiana.html", "Choose what to throw", "Tube jigs, ned rigs and the other lures Indiana smallmouth actually eat.", "Read the lure guide &rarr;")]),
            "article-walleye-indiana.html": (
                "Chasing Indiana walleye? Pick your next step",
                [("brookville-lake.html", "Pick walleye water", "Brookville is Indiana's premier deep, clear walleye reservoir — ramps and shore access in the guide.", "Open the Brookville guide &rarr;"),
                 ("maumee-river.html", "Fish the spring run", "The Maumee from Fort Wayne to the Ohio line is Indiana's best spring walleye run.", "Read the Maumee guide &rarr;"),
                 ("best-reel.html", "Gear up for jigging", "A smooth-drag reel matters when a walleye surges at the boat.", "See reel picks &rarr;")]),
            "trout-stocking-indiana.html": (
                "Planning a trout trip? Pick your next step",
                [("lakes.html", "Pick a stocked lake", "Inland lakes stay open to keep trout year-round — compare waters and access.", "Compare lake guides &rarr;"),
                 ("waders.html", "Wade the streams", "Streams are catch-and-release through Apr 14. Good waders make winter water fishable.", "See wader picks &rarr;"),
                 ("best-rod.html", "Go light", "A light setup protects light line and makes stocked rainbows a fair fight.", "See rod picks &rarr;")]),
        }
        if filename == "article-bluegill-indiana.html":
            # Jan 2 hierarchy test (judge Jan 7): one primary card to the
            # money path, lake/crappie demoted to a secondary text line.
            strip = ('<nav class="nextsteps" aria-label="Next steps">'
                     '<h2>Want to catch more bluegill? Pick your next step</h2>'
                     '<a class="nextstep-card" style="background:#dff0e8;border:2px solid #2e8b8b" href="best-rod.html">'
                     '<strong>Use lighter tackle</strong>'
                     '<span>A light panfish setup makes small jigs and hand-size fish much more fun.</span>'
                     '<em>See rod picks &rarr;</em></a>'
                     '<p style="margin:10px 2px 0;font-size:.95rem"><a href="lakes.html">Find a bluegill lake &rarr;</a>'
                     ' &middot; <a href="article-crappie-indiana.html">Fish the same schools: crappie &rarr;</a></p>'
                     '</nav>\n        ')
        elif filename in landing_cards:
            heading, cards = landing_cards[filename]
            strip = (f'<nav class="nextsteps" aria-label="Next steps"><h2>{heading}</h2>'
                     '<div class="nextsteps-grid">'
                     + "".join(f'<a class="nextstep-card" href="{url}"><strong>{title}</strong>'
                               f'<span>{text}</span><em>{cta}</em></a>'
                               for url, title, text, cta in cards)
                     + '</div></nav>\n        ')
        else:
            strip = ('<p style="background:#eef6f3;border:1px solid #cfe3da;border-radius:10px;padding:10px 14px;margin:14px 0">'
                     + next_steps + '</p>\n        ')
        # Jan 2 Eric direction: stays are optional bottom content, never a first-screen CTA. Early buttons below are gear/content only.
        # Dec 29 money steering: bluegill (9 visitors, high bounce) + ice reuse each page's existing affiliate link verbatim
        early_cta = {
            "article-bluegill-indiana.html": '<a class="buybtn" href="https://www.amazon.com/dp/B0CT25MCP5?tag=hoosierdiamon-20" target="_blank" rel="noopener sponsored">Winter bluegill kit: small jigs &amp; spoons, check price on Amazon &rarr;</a><p class="meta">Amazon affiliate link &mdash; a purchase through it earns the site a small commission at no extra cost to you. Rig details below.</p>\n        ',
            "article-crappie-indiana.html": '<a class="buybtn" href="https://www.amazon.com/dp/B0CT25MCP5?tag=hoosierdiamon-20" target="_blank" rel="noopener sponsored">Crappie kit: small jigs &amp; spoons, check price on Amazon &rarr;</a><p class="meta">Amazon affiliate link &mdash; a purchase through it earns the site a small commission at no extra cost to you. Rig details below.</p>\n        ',
            "article-catfish-indiana.html": '<a class="buybtn" href="best-rod.html">Catfish setup: medium-heavy rod picks &rarr;</a><p class="meta">Rod, reel, and 20-30 lb line picks for channel cats to flatheads, in the gear guides.</p>\n        ',
            "article-ice-fishing-indiana.html": '<a class="buybtn" href="https://www.amazon.com/dp/B0FLDRZZH8?tag=hoosierdiamon-20" target="_blank" rel="noopener sponsored">First-ice ready: tungsten jig kit, check price on Amazon &rarr;</a><p class="meta">Amazon affiliate link &mdash; a purchase through it earns the site a small commission at no extra cost to you. Full quick picks below.</p>\n        ',
        }.get(filename, '')
        strip = strip + early_cta
        body = re.sub(r'(<p class="lede">.*?</p>)', r'\1\n        ' + strip, body, count=1, flags=re.S)
    if filename in HERO_PHOTOS:
        img, w, h, alt, credit = HERO_PHOTOS[filename]
        og_image = img
        if f'src="{img}"' not in body:
            tag = f'<img class="spotimg" src="{img}" width="{w}" height="{h}" alt="{alt}" /><p class="photocredit">Photo: {credit}</p>\n        '
            body = re.sub(r'(<p class="lede">.*?</p>)', r'\1\n        ' + tag, body, count=1, flags=re.S)
    body = add_card_photos(filename, body)
    schema = json_ld(filename, title, description, faq, og_image)
    page_url = DOMAIN + ("/" if filename == "index.html" else "/" + filename)
    html = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
    <meta name="color-scheme" content="light" />
    <link rel="icon" href="monroe-lake-hero.jpg" />
    <title>{title}</title>
    <meta name="description" content="{description}" />
    <link rel="canonical" href="{page_url}" />
    <meta property="og:title" content="{title}" />
    <meta property="og:description" content="{description}" />
    <meta property="og:type" content="website" />
    <meta property="og:url" content="{page_url}" />
    <meta property="og:image" content="{DOMAIN}/{og_image}" />
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="{title}" />
    <meta name="twitter:description" content="{description}" />
    <meta name="twitter:image" content="{DOMAIN}/{og_image}" />
    {schema}
    <script type="text/javascript">(function(c,l,a,r,i,t,y){{c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);}})(window, document, "clarity", "script", "zt0sldksyd");</script>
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

# --- stay links: Expedia Creator tracked links (Dec 5, 2026) for the 18
# hotels found on Expedia; direct booking URLs for the 8 not listed there.
# Booking.com via CJ was DECLINED Dec 4, 2026 — no Booking.com property links.
# Keyed by the exact property name used in STAYS. (url, is_tracked)
STAY_LINKS = {
    "Fourwinds Lakeside Inn & Marina": ("https://expedia.com/affiliate/b61p58T", True),
    "Acorn Resort": ("https://www.acornresort.com/", False),
    "Graduate by Hilton Bloomington": ("https://expedia.com/affiliate/WW2xIJU", True),
    "French Lick Springs Hotel": ("https://www.frenchlick.com/french-lick-springs-hotel.htm", False),
    "Best Western Plus French Lick": ("https://expedia.com/affiliate/fwnDkkS", True),
    "Comfort Suites French Lick": ("https://expedia.com/affiliate/C9NL5OR", True),
    "Cobblestone Inn & Suites \u2013 Brookville": ("https://expedia.com/affiliate/P4usfRG", True),
    "Stone Gate Vacation Cabins": ("https://stonegatecabins.com/", False),
    "The Hermitage Bed and Breakfast": ("https://www.bbonline.com/united-states/indiana/brookville/hermitage.html", False),
    "Oakwood Resort": ("https://expedia.com/affiliate/6Jwt3V4", True),
    "Brook Pointe Resort": ("https://expedia.com/affiliate/LMijztZ", True),
    "Inn By the Lake": ("https://www.innbtl.com/", False),
    "The Clemens Vonnegut Jr. House": ("https://vonneguthouse.com/", False),
    "Clarion Inn & Suites Northwest": ("https://expedia.com/affiliate/GJqxmMN", True),
    "Fairfield by Marriott Inn & Suites Indianapolis Fishers": ("https://expedia.com/affiliate/h2Rg6zu", True),
    "Hampton Inn & Suites Indianapolis-Fishers": ("https://expedia.com/affiliate/Empq75V", True),
    "Charley Creek Inn": ("https://www.charleycreekinn.com/", False),
    "Hampton Inn Wabash": ("https://expedia.com/affiliate/kTxZdkd", True),
    "Holiday Inn Express Wabash": ("https://expedia.com/affiliate/ouPx8z0", True),
    "Best Western Circus City Inn": ("https://expedia.com/affiliate/JIU5eIX", True),
    "Knights Inn Peru": ("https://expedia.com/affiliate/OeaZacs", True),
    "Holiday Inn Express & Suites Scottsburg": ("https://expedia.com/affiliate/wYawjo5", True),
    "Hampton Inn & Suites Scottsburg": ("https://expedia.com/affiliate/21iN0Wy", True),
    "Scenic View Lodge": ("https://scenicviewbloomington.com/lodge/", False),
    "Holiday Inn Bloomington": ("https://expedia.com/affiliate/ulkrES0", True),
    "Hampton Inn Bloomington": ("https://expedia.com/affiliate/8gWOlgl", True),
    "Holiday Inn Express Hotel & Suites Plymouth": ("https://expedia.com/affiliate/IFXqyon", True),
    "Drury Inn & Suites Lafayette": ("https://expedia.com/affiliate/i2iK1ei", True),
    "Monticello Inn": ("https://expedia.com/affiliate/JDuXPFD", True),
}

# Town-level "search all stays" links — tracked Expedia Creator Hub short links,
# generated Dec 7, 2026 in the Link Builder ("Shorten links" ON). Each points at
# that town's Expedia hotel-search page. Replaces the plain Booking.com search
# hrefs that earned nothing (Booking.com via CJ declined Dec 4, 2026).
TOWN_SEARCH_LINKS = {
    "Bloomington": "https://expedia.com/affiliate/6ZI3hxL",
    "French Lick": "https://expedia.com/affiliate/zc7tvrM",
    "Brookville": "https://expedia.com/affiliate/QRANknr",
    "Syracuse": "https://expedia.com/affiliate/qPAacta",
    "Culver": "https://expedia.com/affiliate/1Mrpxpe",
    "Indianapolis": "https://expedia.com/affiliate/ese0uEx",
    "Fishers": "https://expedia.com/affiliate/clYb7oE",
    "Wabash": "https://expedia.com/affiliate/IMyVdma",
    "Peru": "https://expedia.com/affiliate/dlI73TC",
    "Scottsburg": "https://expedia.com/affiliate/eGEd35d",
    "Lafayette": "https://expedia.com/affiliate/JWc4M2U",
}

# Dated decision tables (Dec 27, 2026): verdict-first rows above the cards
# on the top-traffic lake guide, tracked options first, no stale prices.
STAY_DECISION = {
    "Lake Maxinkuckee": """<p><strong>The short version (checked Dec 27, 2026):</strong> no hotel in Culver itself is on Expedia, so the tracked chain option is in Plymouth, about 15 minutes away. Stay in Culver to walk to the lake; stay in Plymouth for a chain hotel with breakfast and a pool. <strong>Pick a weekend</strong> &mdash; Jan 8&ndash;10, Jan 15&ndash;17, or Jan 22&ndash;24, 2027 &mdash; then check rates for those dates; enter your dates on the booking page, since rates change by date.</p>
<table><thead><tr><th>Best for</th><th>Stay</th><th>Why</th><th>Book</th></tr></thead><tbody>
<tr><td>Chain hotel, tracked rates</td><td>Holiday Inn Express Plymouth</td><td>Closest Expedia-listed hotel, ~15 min, indoor pool, breakfast included</td><td><a href="https://expedia.com/affiliate/IFXqyon" target="_blank" rel="noopener sponsored">Check rates &rarr;</a></td></tr>
<tr><td>Walk to the lake</td><td>Inn By the Lake, Culver</td><td>Boutique inn a short walk from the water; books direct, not on Expedia</td><td><a href="https://www.innbtl.com/" target="_blank" rel="noopener">Book direct &rarr;</a></td></tr>
<tr><td>House near the lake</td><td>Culver house on Vrbo</td><td>4-bed house, 8-minute walk to Lake Maxinkuckee; rates change by date</td><td><a href="https://vrbo.com/affiliate/sNXjAhP" target="_blank" rel="noopener sponsored">Check dates &rarr;</a></td></tr>
<tr><td>Big group (sleeps 24)</td><td>The Clemens Vonnegut Jr. House</td><td>Historic Culver vacation home for a full crew; books direct</td><td><a href="https://vonneguthouse.com/" target="_blank" rel="noopener">Book direct &rarr;</a></td></tr>
<tr><td>Compare everything</td><td>All Culver stays on Expedia</td><td>Every tracked listing near the lake in one search</td><td><a href="https://expedia.com/affiliate/1Mrpxpe" target="_blank" rel="noopener sponsored">Search Culver &rarr;</a></td></tr>
</tbody></table>\n""",
}

def stay_block(lake, town, stays):
    """stays: list of (name, kind, booking_ss, vrbo_url_or_None, note).
    booking_ss is no longer used for property cards (kept in the data);
    each property's button comes from STAY_LINKS — a tracked Expedia link
    where the hotel is listed there, else a direct link to its own site."""
    cards = ""
    for name, kind, ss, vrbo, note in stays:
        link, tracked = STAY_LINKS[name]
        if tracked:
            stay_line = f'<a href="{link}" target="_blank" rel="noopener sponsored">Check Rates on Expedia &rarr;</a>'
        else:
            stay_line = f'<a href="{link}" target="_blank" rel="noopener">Book direct &rarr;</a>'
        vrbo_line = f' &middot; <a href="{vrbo}" target="_blank" rel="noopener sponsored">Vrbo property &rarr;</a>' if vrbo else ""
        cards += f"""<div class="staycard"><h4>{name}</h4><p>{kind} &mdash; {note}</p><p>{stay_line}{vrbo_line}</p></div>"""
    town_link = TOWN_SEARCH_LINKS.get(town)
    town_line = f'<p class="meta">Optional: <a href="{town_link}" target="_blank" rel="noopener sponsored">search places to stay in {town} on Expedia &rarr;</a></p>' if town_link else ""
    return f"""<h2 id="stays">Optional: places to stay near {lake}</h2>
<p>Only if you are staying overnight. <strong>Affiliate disclosure:</strong> where a hotel is listed on Expedia, its link below is a tracked affiliate link through the Expedia Creator Program &mdash; a booking through it earns the site a small commission at no extra cost to you. Where a hotel is not on Expedia, the link goes straight to the hotel&rsquo;s own booking page. Vrbo links, where shown, are tracked affiliate links through the same program. The RVShare link below is a tracked affiliate link through CJ &mdash; a completed RV rental through it earns the site a small commission at no extra cost to you.</p>
{STAY_DECISION.get(lake, "")}{cards}
<p class="meta">Optional: renting an RV for the trip? <a href="https://www.kqzyfj.com/click-101947178-15734916?url=https%3A%2F%2Frvshare.com%2Frv-rental%2Findiana%2F" target="_blank" rel="noopener sponsored">Browse RV rentals on RVShare &rarr;</a> &mdash; pick one up near the lake and stay at a campground or RV park nearby.</p>
<p class="meta">Optional: bringing your own rig or tent? <a href="https://www.awin1.com/cread.php?awinmid=22326&awinaffid=3172017" target="_blank" rel="noopener sponsored">Book RV parks and campgrounds on Campspot &rarr;</a> &mdash; search near {lake} and check site details before you reserve. Tracked affiliate link through Awin; a completed booking earns the site a small commission at no extra cost to you.</p>
{town_line}"""

# --- stays: filled from verified research (Expedia Creator tracked links
# for 19 hotels + direct booking URLs for 8, swapped in Dec 5, 2026;
# Holiday Inn Express Plymouth added Dec 6, 2026 for Lake Maxinkuckee;
# Vrbo tracked Creator Hub links, converted Dec 2, 2026) --------
# Vrbo prices are Vrbo's own "from $X" quotes as shown Dec 1, 2026 — date
# dependent, not fixed rates. No Vrbo found for Salamonie or Hardy Lake.
# Morse Reservoir stays were not covered in this research pass (follow-up).
STAYS = {
    "Monroe Lake": [
        ("Fourwinds Lakeside Inn & Marina", "Lakeside inn & resort on the lake",
         "Fourwinds Lakeside Inn, Bloomington", "https://vrbo.com/affiliate/6uLSEtu",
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
         "French Lick Springs Hotel, French Lick", "https://vrbo.com/affiliate/E57Lcc0",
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
         "Cobblestone Inn Brookville, Brookville", "https://vrbo.com/affiliate/Ul3bqsz",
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
         "Oakwood Resort, Syracuse", "https://vrbo.com/affiliate/n4cGrt7",
         "Lakeside resort on Wawasee's south shore. Also on Vrbo: a 5-bedroom lake house on the Wawasee channel with a private beach, from $393/night (as shown Dec 1, 2026)."),
        ("Brook Pointe Resort", "Resort (rooms + cabin)",
         "Brook Pointe Resort, Syracuse", None,
         "Resort with rooms and a cabin on the lake."),
    ],
    "Lake Maxinkuckee": [
        ("Holiday Inn Express Hotel & Suites Plymouth", "Hotel in Plymouth",
         "Holiday Inn Express Plymouth, Plymouth", None,
         "Closest chain hotel to the lake, about 15 minutes away in Plymouth, with an indoor pool and breakfast included."),
        ("Inn By the Lake", "Boutique inn / B&B in Culver",
         "Inn By the Lake, Culver", "https://vrbo.com/affiliate/sNXjAhP",
         "Boutique inn in Culver, a short walk from the lake. Also on Vrbo: a 4-bed Culver house, an 8-minute walk to Lake Maxinkuckee (rates change by date; checked Dec 27, 2026)."),
        ("The Clemens Vonnegut Jr. House", "Historic vacation home (sleeps 24)",
         "Vonnegut House, Culver", None,
         "Historic vacation home in Culver for big groups."),
    ],
    "Eagle Creek Reservoir": [
        ("Clarion Inn & Suites Northwest", "Hotel in Indianapolis",
         "Clarion Inn Northwest, Indianapolis", "https://vrbo.com/affiliate/TOFNCCQ",
         "Hotel on the northwest side, near Eagle Creek Park. Also on Vrbo: a 4-bed home near Eagle Creek Park (price not stated on the listing)."),
    ],
    "Geist Reservoir": [
        ("Fairfield by Marriott Inn & Suites Indianapolis Fishers", "Hotel in Fishers",
         "Fairfield Inn Fishers, Fishers", "https://vrbo.com/affiliate/0MkkVcw",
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
         "Best Western Circus City Inn, Peru", "https://vrbo.com/affiliate/6DFGdzB",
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
         "Scenic View Lodge, Bloomington", "https://vrbo.com/affiliate/zcqi8as",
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
          <img src="monroe-lake-hero.jpg" width="1200" height="465" alt="Aerial view of Monroe Lake, Indiana's largest inland lake, in fall" />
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

        <nav class="nextsteps" aria-label="Next steps">
          <h2>What are you trying to do?</h2>
          <div class="nextsteps-grid">
            <a class="nextstep-card" href="fishing-report-indiana.html"><strong>Fish this week</strong><span>Start with the latest DNR entries, river readings and first-ice status.</span><em>Read the fishing report &rarr;</em></a>
            <a class="nextstep-card" href="find-a-spot.html"><strong>Pick a place</strong><span>Match a lake or river to the fish, region and access you want.</span><em>Find your spot &rarr;</em></a>
            <a class="nextstep-card" href="gear.html"><strong>Get set up</strong><span>Beginner rods, reels, tackle, line and waders without overspending.</span><em>Browse gear guides &rarr;</em></a>
          </div>
        </nav>
        <div class="quicklinks" aria-label="Popular searches">
          <span>Popular:</span>
          <a href="article-ice-fishing-indiana.html">First-ice watch</a>
          <a href="article-bluegill-indiana.html">Bluegill</a>
          <a href="monroe-vs-patoka-lake.html">Monroe vs Patoka</a>
          <a href="best-fishing-lakes-indiana.html">Best lakes</a>
        </div>
        <div id="searchresults"></div>

        <div class="feature" aria-label="Featured: Indiana winter fishing 2026-27">
          <div>
            <h2>Featured: Indiana winter fishing 2026&ndash;27</h2>
            <p><strong>Steelhead are running, first ice is coming, and sauger are stacked below the Ohio River dams</strong> &mdash; January steelhead, the first-ice watch, Ohio River sauger, trout streams catch-and-release through April 14, and the 2026&ndash;27 ice gear, all on one page. Checked January 1, 2027.</p>
          </div>
          <div class="cta">
            <a class="btn light" href="winter-fishing-indiana-2026-27.html" style="text-decoration:none; display:inline-flex; align-items:center;">Read the winter fishing hub</a>
          </div>
        </div>

        <div class="feature" aria-label="Featured: Monroe vs Patoka Lake">
          <div>
            <h2>Monroe vs Patoka: which big lake fits your trip?</h2>
            <p><strong>Indiana's two largest reservoirs, compared side by side</strong> &mdash; ramps, fees, species, shore access, and the verdict by angler type. DNR-checked December 11, 2026.</p>
          </div>
          <div class="cta">
            <a class="btn light" href="monroe-vs-patoka-lake.html" style="text-decoration:none; display:inline-flex; align-items:center;">Read the head-to-head</a>
          </div>
        </div>

        <section class="block">
          <h2>Start here</h2>
          <p class="sub">The first pages of the fishing directory &mdash; lakes, rivers, species and gear guides, added one verified page at a time.</p>
          <div class="tiles" id="hometiles"></div>
          <p class="golinks">More: <a href="lakes.html">Lakes</a> &middot; <a href="rivers.html">Rivers &amp; Creeks</a> &middot; <a href="canoe-kayak-rentals.html">Canoe &amp; Kayak Rentals</a> &middot; <a href="species.html">Fish Species</a> &middot; <a href="gear.html">Gear</a> &middot; <a href="first-trip.html">First Trip</a> &middot; <a href="articles.html">Articles</a> &middot; <a href="daily-trivia.html">Daily Trivia</a></p>
        </section>

        <div class="stats" aria-label="Directory at a glance">
          <div><strong>12</strong><span>fishing lakes</span></div>
          <div><strong>9</strong><span>rivers &amp; creeks</span></div>
          <div><strong>10</strong><span>fish species covered</span></div>
          <div><strong>7</strong><span>gear guides</span></div>
        </div>

      </section>"""

def home_script(pages):
    entries = ",\n        ".join(
        '{ id: "%s", url: "%s", label: "%s", title: "%s", blurb: "%s", keys: "%s" }'
        % (p["id"], p["url"], p["label"], p["title"], p["blurb"], p["keys"])
        for p in pages)
    featured = ["lakes", "rivers", "species", "best-rod", "first-trip"]
    featured = [f for f in featured if any(p["id"] == f for p in pages)]
    fmeta = {
        "lakes": ("Lakes", "12 lakes \u00b7 Updated Jan 2027"),
        "rivers": ("Rivers", "9 rivers & creeks \u00b7 Updated Jan 2027"),
        "species": ("Species", "10 species \u00b7 Updated Jan 2027"),
        "best-rod": ("Gear", "Beginner rods \u00b7 Updated Jan 2027"),
        "first-trip": ("First Trip", "License & kit \u00b7 Updated Jan 2027"),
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
      function dec(s) {{ var t = document.createElement("textarea"); t.innerHTML = s; return t.value; }}
      FEATURED.forEach(function (id) {{
        var p = PAGES.filter(function (x) {{ return x.id === id; }})[0];
        if (!p) return;
        var a = document.createElement("a");
        a.className = "tile"; a.href = p.url;
        a.innerHTML = '<span class="eyebrow"></span><span class="t"></span><span class="d"></span><span class="meta"></span>';
        a.querySelector(".eyebrow").textContent = FMETA[id].eyebrow;
        a.querySelector(".t").textContent = p.title.replace(" | Hoosier Fishing Directory", "");
        a.querySelector(".d").textContent = dec(p.blurb);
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
          a.querySelector(".d").textContent = dec(p.blurb);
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
         img="geist-reservoir.jpg", credit="Aerial of Geist Reservoir and Fishers &mdash; Carol M. Highsmith, public domain, via Wikimedia Commons.",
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
         species="Largemouth bass, northern pike, bluegill, redear, yellow perch; also crappie and smallmouth bass",
         access="One DNR public access ramp &mdash; 9822 N Turkey Creek Rd, Syracuse; no launch fee.",
         shore="Limited &mdash; most shoreline is private. Fish the public access site.",
         note="No outboard restriction and no state lake permit required.",
         img="lake-wawasee.jpg", credit="Lake Wawasee public access area, southern tip &mdash; Chris Light, CC BY-SA 4.0, via Wikimedia Commons.",
         src="https://www.in.gov/dnr/fish-and-wildlife/files/fmp/fw-LakeWawasee_Kosciusko_ST_2022.pdf"),
    dict(name="Lake Maxinkuckee", area="Marshall County, near Culver",
         acres="1,910 acres, up to 86 ft deep",
         species="Walleye, largemouth & smallmouth bass, bluegill, crappie, yellow perch",
         access="One DNR-mapped ramp &mdash; the Tri-County Fish & Wildlife Area ramp, concrete with a fishing pier, courtesy dock and restrooms; no fee.",
         shore="The fishing pier at the ramp; most of the rest of the shoreline is private.",
         note="Walleye were stocked in October 2026 (18,540 fingerlings). Natural lake, no permit required.",
         img="lake-maxinkuckee.jpg", credit="Lake Maxinkuckee public access site &mdash; Chris Light, CC BY-SA 4.0, via Wikimedia Commons.",
         src="https://statefishingspots.com/indiana/lakes/lake-maxinkuckee/"),
    dict(name="Morse Reservoir", area="Hamilton County, near Cicero and Noblesville, ~20 mi N of Indianapolis",
         acres="1,500 acres, ~35 mi of shoreline",
         species="Largemouth & smallmouth bass, crappie, bluegill, channel & flathead catfish, hybrid stripers, walleye, white bass",
         access="Morse Lake Marina (3-lane concrete, fee), Morse Park & Beach (carry-in, free), Red Bridge Park, Carrigan Rd.",
         shore="Morse Park & Beach near the dam is the main bank spot.",
         note="Owned by Citizens Energy. Open horsepower, with idle zones north of 236th St, at Carrigan Rd and Little Chicago Rd, in the upper arms, and within 300 ft of the spillway.",
         img="morse-reservoir.jpg", credit="Morse Reservoir near Cicero &mdash; Stickman42, CC BY-SA 4.0, via Wikimedia Commons.",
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
          {eats}
        </article>
"""
    gear = gear_block_lakes()
    return f"""<section class="page active">
        <div class="crumb">Where to fish</div>
        <h1 class="pagetitle">Indiana fishing lakes</h1>
        <p class="lede">Twelve verified Indiana lakes &mdash; reservoirs and natural lakes, north to south &mdash; with the species, ramps, shore access and rules that actually matter. Every lake below was checked against an Indiana DNR survey, a DNR property page, or a park source. Fishing rules change; confirm size and bag limits in the current DNR Fishing Regulation Guide before you fish.</p>
        <p class="golinks">Ranked: <a href="best-fishing-lakes-indiana.html">Best fishing lakes in Indiana</a> &middot; Filter them: <a href="find-a-spot.html">Find a fishing spot</a> &middot; <a href="canoe-kayak-rentals.html">Canoe &amp; kayak rentals</a> &middot; Deep guides: <a href="monroe-lake.html">Monroe Lake</a> &middot; <a href="patoka-lake.html">Patoka Lake</a> &middot; <a href="brookville-lake.html">Brookville Lake</a> &middot; <a href="wawasee-lake.html">Lake Wawasee</a> &middot; <a href="maxinkuckee-lake.html">Lake Maxinkuckee</a> &middot; <a href="geist-reservoir.html">Geist Reservoir</a> &middot; <a href="eagle-creek-reservoir.html">Eagle Creek Reservoir</a> &middot; <a href="morse-reservoir.html">Morse Reservoir</a> &middot; Head to head: <a href="monroe-vs-patoka-lake.html">Monroe vs Patoka</a> &middot; <a href="seasonal-species-calendar.html">Fishing seasons, month by month</a> &middot; <a href="fishing-report-indiana.html">This week's fishing report</a></p>
        <div style="height:16px"></div>
        <div class="grid">
{cards}
        </div>
        <div style="height:24px"></div>
        {gear}
        <h2>Optional: staying overnight?</h2>
        <p>The fishing comes first on this page. If you are making a weekend of it, the individual lake guides carry an optional places-to-stay section near the bottom, with affiliate disclosure before any booking links: <a href="monroe-lake.html#stays">Monroe Lake</a> &middot; <a href="patoka-lake.html#stays">Patoka Lake</a> &middot; <a href="brookville-lake.html#stays">Brookville Lake</a> &middot; <a href="wawasee-lake.html#stays">Lake Wawasee</a> &middot; <a href="maxinkuckee-lake.html#stays">Lake Maxinkuckee</a> &middot; <a href="geist-reservoir.html#stays">Geist Reservoir</a> &middot; <a href="eagle-creek-reservoir.html#stays">Eagle Creek Reservoir</a>.</p>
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
<p class="golinks">Full guides: <a href="best-rod.html">Best Rod</a> &middot; <a href="best-reel.html">Best Reel</a> &middot; <a href="best-fishing-line.html">Best Line</a> &middot; <a href="best-tackle-box.html">Best Tackle Box</a> &middot; <a href="tackle.html">Tackle Kit</a> &middot; <a href="fish-finders.html">Fish Finders</a> &middot; <a href="waders.html">Waders</a></p>"""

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
         img="white-river.jpg", credit="White River West Fork in Indianapolis &mdash; IndyTaylor, CC BY-SA 4.0, via Wikimedia Commons.",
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
        <p class="golinks">Deep guides: <a href="wabash-river.html">Wabash River</a> &middot; <a href="tippecanoe-river.html">Tippecanoe River</a> &middot; <a href="white-river.html">White River</a> &middot; <a href="st-joseph-river.html">St. Joseph River</a> &middot; <a href="maumee-river.html">Maumee River</a> &middot; <a href="seasonal-species-calendar.html">Fishing seasons, month by month</a> &middot; <a href="canoe-kayak-rentals.html">Canoe &amp; kayak rentals</a> &middot; <a href="fishing-report-indiana.html">This week's fishing report</a></p>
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
         limit="5/day combined black bass, 14-inch minimum on lakes. Rivers: slot &mdash; no 12&ndash;15 in fish kept, max 2 over 15 in. Patoka Lake: 15-inch minimum.",
         baits=[("Gary Yamamoto Senko", "B00144FPPG", "Texas- or wacky-rigged around weed edges and laydowns"),
                ("YUM Dinger 5-inch", "B086TNYTF3", "the same stick-worm job for less"),
                ("Strike King KVD 1.5 Squarebill", "B00N4ODA4M", "deflects off riprap and timber")]),
    dict(name="Smallmouth bass", where="Sugar Creek, Tippecanoe River, White River (both forks), Blue River, Eel River, St. Joseph River, Maumee River; lakes Monroe, Brookville, Wawasee, Maxinkuckee",
         when="Best in spring and fall; September&ndash;October is peak on the Tippecanoe.",
         how="Small jigs, tube baits, crankbaits and topwater in current; wade the riffles and fish the seams.",
         limit="Same combined black-bass limit as largemouth: 5/day, 14-inch minimum on lakes.",
         baits=[("Strike King KVD 1.5 Squarebill", "B00N4ODA4M", "a small crankbait that deflects off rock in current"),
                ("Gary Yamamoto Senko", "B00144FPPG", "wacky-rigged in clear river pools")]),
    dict(name="Crappie", where="Salamonie (the best in the state), Mississinewa, Monroe, Eagle Creek, Patoka, Hardy",
         when="Best during the spring spawn in shallow brush; winter ice fishing at Salamonie from late December to late February.",
         how="Small jigs under a bobber, minnows, spider-rigging from a boat over brush piles.",
         limit="25/day, no size limit statewide; 9-inch minimum at Dogwood and Hardy lakes only.",
         baits=[("Lanmoon crappie jig heads", "B0CDWDV44K", "pair with a small soft-plastic body under a bobber"),
                ("PLUSINNO 137-piece lure kit", "B0CT25MCP5", "its small jigs and spoons cover brush piles")]),
    dict(name="Bluegill", where="Statewide &mdash; Monroe, Patoka, Wawasee, Hardy (redear grow best there)",
         when="Best from the late-spring spawn through summer.",
         how="Worms and crickets under a bobber; tiny jigs and flies. The perfect first fish for kids.",
         limit="No statewide bag limit; no size limit (some lakes excepted).",
         baits=[("Lanmoon crappie jig heads", "B0CDWDV44K", "tiny jigs under a bobber"),
                ("PLUSINNO 137-piece lure kit", "B0CT25MCP5", "small spinners and jigs sized for panfish mouths")]),
    dict(name="Channel catfish", where="Wabash River, White River, Monroe, Patoka, Mississinewa, Salamonie, Eagle Creek, Lake Lemon",
         when="Best on summer nights.",
         how="Cut bait, chicken liver and stinkbaits on the bottom near deep holes and dam tailwaters.",
         limit="Lakes: 10/day combined channel/blue/flathead, no minimum. Rivers: no limit, 13-inch minimum. Trophy rule both: max 1 blue 35 in+, 1 flathead 35 in+, 1 channel 28 in+.",
         baits=[("Circle hooks, 5/0 to 10/0", "B0CPFNL4QC", "cut bait or chicken liver on a 5/0 on the bottom near deep holes — the hook sets itself")]),
    dict(name="Flathead catfish", where="Wabash River (Davis Ferry), East Fork White River from Brownstown to Shoals (20&ndash;40+ lb fish, Williams Dam), Monroe, Patoka",
         when="Best on summer nights.",
         how="Live bait &mdash; bluegill or shad &mdash; fished tight to logjams and deep holes.",
         limit="Same as channel catfish: lakes 10/day combined, rivers no limit with a 13-inch minimum, trophy rule applies.",
         baits=[("Circle hooks, 5/0 to 10/0", "B0CPFNL4QC", "live bluegill or shad on a big 8/0, tight to logjams and deep holes")]),
    dict(name="Walleye", where="Brookville (the premier fishery), Mississinewa, Maumee River (Hosey Dam), Tippecanoe tailwaters, Salamonie tailwater, Wawasee, Maxinkuckee, Monroe & Patoka (stocked)",
         when="Best in spring (April&ndash;May) and fall (September&ndash;October); the Maumee run peaks March&ndash;April.",
         how="Jigs tipped with minnows, blade baits, and trolling crankbaits along drop-offs and dam tailwaters.",
         limit="6/day combined walleye/sauger/saugeye; 14-inch minimum south of SR 26, 16-inch minimum north. Sauger/saugeye: no statewide size limit.",
         baits=[("PLUSINNO 137-piece lure kit", "B0CT25MCP5", "its jigs tipped with a minnow are the standard river presentation")]),
    dict(name="Muskie", where="Brookville (stocked since 1974; past state records over 30 lb), Patoka (periodic stocking), Webster Lake; Eagle Creek stocking suspended 2019",
         when="Best in fall.",
         how="Big bucktails, jerkbaits and topwater; figure-eight at the boat. Bring a big net and long pliers.",
         limit="1/day, 36-inch minimum (44 inches at Backwater, Kiser and Webster lakes).",
         baits=[("Mepps Musky Killer bucktail", None, "the standard big bucktail, plus jerkbaits and topwater — figure-eight at the boat")]),
    dict(name="Stocked trout (inland)", where="Brookville tailwater (rainbow and trophy brown trout below the dam) and many DNR-stocked lakes and ponds statewide",
         when="Inland streams: open 6 a.m. on the last Saturday in April through December 31; catch-and-release January 1 to April 14.",
         how="Small spinners, spoons, and flies; light line in clear tailwater.",
         limit="5/day, 7-inch minimum (verify in the current guide); Brookville brown trout 18-inch minimum, max 1 brown in the bag.",
         baits=[("Mepps Aglia Plain Treble, 1/6 oz, copper", "B0000AUWQT", "a small inline spinner for clear tailwater")]),
    dict(name="Steelhead", where="St. Joseph River, Trail Creek (Michigan City), East Branch Little Calumet River, Salt Creek",
         when="Skamania summer-run July 1 to March 31; Michigan-strain winter-run October 15 to April 15 &mdash; nearly a 12-month fishery.",
         how="Spawn sacs, spinners and flies in the tributaries; single hook and artificial lure only in the special-regulation stretches.",
         limit="Trout & salmon aggregate 5/day, max 3 lake trout, 14-inch minimum; a trout/salmon stamp is required. Special tributary rules apply &mdash; no spears, gigs, gaffs, bowfishing or snag hooks; fish must be hooked in the mouth.",
         baits=[("Mepps Aglia Size 5", "B000AL37JY", "a big inline spinner for tributary runs")]),
]

def species_body():
    cards = ""
    for S in SPECIES:
        bait = ""
        if S.get("baits"):
            parts = []
            for label, asin, why in S["baits"]:
                if asin:
                    parts.append(f'<a href="{amz(asin)}" target="_blank" rel="noopener sponsored">{label}</a> &mdash; {why}')
                else:
                    parts.append(f'{label} &mdash; {why}')
            bait = f'<p><strong>Best bait &amp; lures:</strong> {"; ".join(parts)}.</p>'
        cards += f"""<article class="card">
          <h3>{S["name"]}</h3>
          <p><strong>Where:</strong> {S["where"]}.</p>
          <p><strong>When:</strong> {S["when"]}</p>
          <p><strong>How:</strong> {S["how"]}</p>
          {bait}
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
        <h2>Read next</h2>
        <p><a href="monroe-vs-patoka-lake.html">Monroe vs Patoka Lake, head to head</a> &middot; <a href="fishing-report-indiana.html">Indiana fishing report</a> &middot; <a href="winter-fishing-indiana-2026-27.html">Winter fishing 2026-27</a> &middot; <a href="lake-michigan-pier-fishing-indiana.html">Lake Michigan pier fishing</a> &middot; <a href="lakes.html">Indiana fishing lakes</a> &middot; <a href="rivers.html">Indiana rivers &amp; creeks</a> &middot; <a href="trout-stocking-indiana.html">Trout stocking</a>.</p>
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
        <h2>Read next</h2>
        <p><a href="fishing-report-indiana.html">Indiana fishing report</a> &middot; <a href="winter-fishing-indiana-2026-27.html">Winter fishing 2026-27</a> &middot; <a href="monroe-vs-patoka-lake.html">Monroe vs Patoka Lake, head to head</a> &middot; <a href="best-fishing-lakes-indiana.html">Best fishing lakes in Indiana</a>.</p>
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
    section = gear_page("Gear", "Best fishing rod for beginners in Indiana",
        "Five rods that cover every Indiana beginner &mdash; bank fishing, ponds, and the first boat trip &mdash; with nothing over $60. Prices below are dated to the day each was actually checked.",
        "Prices as seen on the dates noted on each card.",
        rows, cards)
    # Dec 8, 2026 daily run: real rod hero photo (visually verified) —
    # baked into the build so a rebuild keeps it, with og:image to match.
    section = section.replace('<h2>Read next</h2>', '<p>Complete the combo: pair the rod with a <a href="best-reel.html">smooth-drag beginner reel</a> and fresh <a href="best-fishing-line.html">line for Indiana bank fishing</a> before your first cast.</p>\n        <h2>Read next</h2>', 1)
    section = section.replace('        <p style="font-size:.9rem; margin-bottom:12px;">Prices as seen on the dates noted on each card.',
        '        <img class="spotimg" src="fishing-rod-hero.jpg" width="1200" height="901" alt="An angler holding a spinning rod over a lake at dusk" /><p class="photocredit">Photo: Spinning rod over the water &mdash; Santeri Viinam&auml;ki, CC BY-SA 4.0, via Wikimedia Commons.</p>\n        <p style="font-size:.9rem; margin-bottom:12px;">Prices as seen on the dates noted on each card.', 1)
    return section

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
    section = gear_page("Gear", "Best fishing reel for beginners in Indiana",
        "Four spinning reels that cover every Indiana beginner &mdash; panfish to catfish &mdash; with nothing over $72. Prices below are dated to the day each was actually checked.",
        "Prices as seen on the dates noted on each card.",
        rows, cards)
    # Dec 8, 2026 daily run: real reel close-up photo (visually verified) —
    # baked into the build so a rebuild keeps it, with og:image to match.
    section = section.replace('        <p style="font-size:.9rem; margin-bottom:12px;">Prices as seen on the dates noted on each card.',
        '        <img class="spotimg" src="fishing-reel-closeup.jpg" alt="A spinning reel on a fishing rod over the water" /><p class="photocredit">Photo: Spinning rod and reel &mdash; Moheen Reeyad, CC BY-SA 4.0, via Wikimedia Commons.</p>\n        <p style="font-size:.9rem; margin-bottom:12px;">Prices as seen on the dates noted on each card.', 1)
    piscifun = """
        <h2>Step up direct: Piscifun Carbon X</h2>
        <p>When you outgrow a starter reel, the Piscifun Carbon X is the direct-from-the-maker step up: a carbon-fiber-body spinning reel in sizes 500&ndash;4000, from $56.99 on Piscifun's own store (checked December 14, 2026; Piscifun runs frequent sales, so check the live price). The 2000 size is the all-round Indiana bass and panfish pick. <a href="https://www.awin1.com/cread.php?awinmid=89509&awinaffid=3172017" target="_blank" rel="noopener sponsored">Shop Piscifun reels direct &rarr;</a> That is a tracked affiliate link through Awin (approved December 14, 2026): a purchase through it earns the site a small commission at no extra cost to you.</p>
"""
    # Nightly education Dec 14: affiliate block before Read next, not after it.
    section = section.replace('        <h2>Read next</h2>', piscifun + '        <h2>Read next</h2>', 1)
    return section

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
    section = gear_page("Gear", "Best waders for Indiana bank fishing",
        "Three waders for Indiana bank fishing &mdash; budget bootfoot, breathable for summer, and neoprene for cold water. Buy by boot size first, then check the chest and waist range in the size chart. Stockingfoot waders need separate wading boots; bootfoot waders do not. Prices below are dated to the day each was actually checked.",
        "Prices as seen on the dates noted on each card.",
        rows, cards)
    # Dec 10, 2026 daily run: real waders hero photo (visually verified) —
    # baked into the build so a rebuild keeps it, with og:image to match.
    section = section.replace('        <p style="font-size:.9rem; margin-bottom:12px;">Prices as seen on the dates noted on each card.',
        '        <img class="spotimg" src="waders-hero.jpg" alt="An angler in chest waders fly fishing mid-river in the Gardner River, Yellowstone" /><p class="photocredit">Photo: Fly fishing the Gardner River &mdash; Mike Cline, public domain, via Wikimedia Commons.</p>\n        <p style="font-size:.9rem; margin-bottom:12px;">Prices as seen on the dates noted on each card.', 1)
    return section

def line_body():
    # Prices: NO live Amazon price could be verified on Dec 1, 2026 for any
    # of these 10 products (cached pages months old; third-party prices dated
    # Nov 4-27, not today). All get no-price buttons until a live-browser
    # Amazon check confirms a price. Never stamp a price without that check.
    cards = [
        gear_card("Best all-round mono",
            "Berkley Trilene XL Monofilament Fishing Line, Clear, 8 lb, 330 yd",
            "Most beginners &mdash; the default all-round line for Indiana spinning reels",
            ["Classic soft, low-memory mono that resists twists and kinks for smooth casting",
             "8 lb is a good all-round test for Monroe, Patoka and Brookville bass and crappie",
             "Clear colour is low-visibility in clear water; 330 yd fills a reel with spare for re-spooling"],
            "Monofilament stretches, so bite sensitivity is lower than fluorocarbon or braid, and 8 lb is too light for big flathead catfish or pulling bass out of heavy weeds.",
            "The line to spool first on any beginner spinning reel.",
            "B0091HDERE", None),
        gear_card("Best fluorocarbon",
            "Seaguar Red Label Fluorocarbon Fishing Line, Clear, 20 lb, 175 yd",
            "Clear-water bass and fishing around timber, riprap and dock pilings",
            ["100% fluorocarbon, near-invisible underwater &mdash; good for clear-water bass on Monroe and Brookville and pressured fish",
             "High abrasion resistance, useful around riprap, timber and dock pilings",
             "20 lb is a solid baitcaster test for jigs and Texas rigs, and doubles as a heavy leader for catfish"],
            "Fluorocarbon is stiff &mdash; it tends to spring off spinning-reel spools, so it is best on a baitcaster; the 175 yd spool is short, so it fills fewer reels per spool than mono or braid bulk spools.",
            "The invisible line for clear water and heavy cover.",
            "B002QVQVR2", None),
        gear_card("Best braided",
            "PowerPro Spectra Fiber Braided Fishing Line, White, 30 lb, 500 yd",
            "Bass in weeds and catfish on the big rivers",
            ["Near-zero stretch, so hooksets and bite detection are sharp for bass in weeds and catfish on the Wabash and White River",
             "Thin diameter for its strength (30 lb braid is about 8 lb mono diameter), so it casts far from the bank and holds more line",
             "500 yd spool fills several reels, or one big catfish reel with plenty to spare"],
            "Braid is highly visible in clear water &mdash; white especially &mdash; so it usually needs a fluorocarbon leader; it has no stretch, so a locked-down drag can pull hooks, and it is harder to cut and knot than mono for beginners.",
            "Maximum sensitivity and strength for the money.",
            "B004TLY9GM", None),
        gear_card("Best copolymer",
            "P-Line CXX-Xtra Strong Copolymer Fishing Line, Moss Green, 12 lb, 300 yd",
            "Dragging jigs through timber and rock, and strong fish in stained water",
            ["Abrasion-resistant coating and high shock resistance &mdash; built for dragging jigs through timber and rock and for strong fish",
             "12 lb is a versatile all-round bass test for Indiana lakes and rivers",
             "Moss Green blends into stained river and lake water (Wabash, White River, Geist); the 300 yd filler spool fills a baitcaster or spinning reel"],
            "CXX is stiffer and has more memory than standard mono &mdash; it can be wiry and is best on a baitcaster rather than a light spinning reel; moss green is also more visible than clear in very clear water. Confirm the 12 lb Moss Green filler spool (model CXXFG-12) on the listing before you buy &mdash; listings mix CXX sizes.",
            "The tough line for rough cover.",
            "B003CTWFAE", None),
        gear_card("Best budget",
            "Stren Original Monofilament Fishing Line, Clear/Blue Fluorescent, 8 lb, 330 yd",
            "The cheapest credible line for a first setup",
            ["Long-running, dependable mono with a balance of strength, sensitivity, suppleness and abrasion resistance, with low memory for easy casting",
             "8 lb / 330 yd is the same all-round crappie and bass spinning setup as the Trilene XL pick, at a typically lower price",
             "330 yd is enough to fill a reel and re-spool after snags"],
            "Same mono trade-offs as the Trilene pick &mdash; stretch reduces sensitivity, line memory builds over time, and the Clear/Blue Fluorescent colour is more visible than plain clear in clear water; 8 lb is too light for heavy cover or big catfish.",
            "Spend the least, fish the most.",
            "B00LDYHT42", None),
    ]
    rows = [
        ("Most beginners", "Berkley Trilene XL Mono, 8 lb, 330 yd", "B0091HDERE", "Check price"),
        ("Clear water", "Seaguar Red Label Fluoro, 20 lb, 175 yd", "B002QVQVR2", "Check price"),
        ("Weeds & catfish", "PowerPro Spectra Braid, 30 lb, 500 yd", "B004TLY9GM", "Check price"),
        ("Tough cover", "P-Line CXX Copolymer, 12 lb, 300 yd", "B003CTWFAE", "Check price"),
        ("Tightest budget", "Stren Original Mono, 8 lb, 330 yd", "B00LDYHT42", "Check price"),
    ]
    return gear_page("Gear", "Best fishing line for Indiana fishing",
        "Five lines that cover every Indiana angler &mdash; mono, fluorocarbon, braid, copolymer, and the cheapest credible spool. No prices are shown on this page yet: no live Amazon price could be verified on Dec 1, 2026, so every button says Check Price until a price is checked live. That is deliberate &mdash; a guessed price is worse than no price.",
        "No prices verified Dec 1, 2026 &mdash; check Amazon for the current price.",
        rows, cards)

def box_body():
    cards = [
        gear_card("Best hard box",
            "Plano EDGE 3700 Premium Tackle Utility Box, Gray and Yellow",
            "Anglers who want one tough, waterproof tray that lasts",
            ["Waterproof Dri-Loc seal and Rustrictor rust-preventive base &mdash; protects hooks and tackle from Indiana humidity, rain and wet boat decks",
             "Customizable vented dividers and EZ Label system, so bass, crappie and catfish tackle can be sorted by trip",
             "Stackable 3700 footprint fits standard tackle bags, boat compartments and bank-fishing crates"],
            "It is Plano's premium single tray &mdash; heavier and more expensive than a basic StowAway &mdash; and it is one tray, not a carry system, so it needs a bag or boat compartment to travel in.",
            "The tray to build a kit around.",
            "B07YF9LTFH", None),
        gear_card("Best soft bag",
            "Plano Weekend Series 3500 Tackle Case, Gray, with 2 StowAway Boxes",
            "Bank fishing walks and light days on Indiana lakes",
            ["Light, soft-sided case with two included trays &mdash; easy to carry on bank-fishing walks around Indiana lakes and reservoirs",
             "MOLLE attachments for pliers and extra pouches",
             "Small 3500 footprint fits in a car trunk or kayak without taking over the boat"],
            "Soft fabric sides give less crush protection than a hard box, and the 3500 size holds noticeably less than a 3700 system &mdash; not enough for a full multi-species boat kit.",
            "Grab it and walk to the water.",
            "B08Q7V99GJ", None),
        gear_card("Best backpack",
            "KastKing KarryAll Fishing Tackle Backpack, Green, Large, 40/26L, with 4 Tackle Boxes",
            "Hiking to remote spots, kayak trips, and full days on the water",
            ["40/26L adjustable main compartment with a foldable divider &mdash; tackle below, clothes, snacks and rain gear above for a full day",
             "Ships with four 3600 trays included, so it is a complete system out of the box",
             "Rod-holder straps and water-resistant 600D Oxford fabric with a non-slip base suit muddy riverbanks and kayak trips"],
            "Fully loaded at 40L with four loaded trays it gets heavy and is not an ultralight setup; water-resistant is not fully waterproof, so a dunking or heavy downpour can still let moisture in.",
            "Hands-free tackle for the angler who walks in.",
            "B0BKJXDTN3", None),
        gear_card("Best tray system",
            "Plano Two-Tier StowAway 3700 Utility Box, Smoke",
            "Anglers who want lures and terminal tackle separated in one box",
            ["Two independently accessible tiers let you separate terminal tackle (hooks and weights) from lures in one box",
             "13&ndash;45 adjustable compartments cover everything from tiny crappie jigs to bass crankbaits",
             "Bulk storage in the base holds larger items, and the 3700 footprint fits standard 3700 tackle bags"],
            "The smoke-tinted lid makes contents slightly harder to identify at a glance than a fully clear box, and the deeper two-tier layout is bulkier than a single flat tray.",
            "Two tiers, one box, everything sorted.",
            "B0000BW2UA", None),
        gear_card("Best budget",
            "Plano ProLatch 3700 StowAway, Half-Size, Clear",
            "A cheap, compact box for a crappie or panfish kit",
            ["Exactly half the size of a classic 3700 &mdash; a cheap, compact box for a crappie or panfish kit, or a bank bag where a full 3700 is overkill",
             "ProLatch snap-close and transparent body so contents are visible and the lid stays shut in a bag",
             "Removable dividers create 4&ndash;16 compartments for jigs, hooks and small terminal tackle"],
            "Half capacity &mdash; it will not hold larger crankbaits or spinnerbaits, and it is a single small box, not a carry system, so it is a starter or secondary box rather than a whole kit.",
            "The cheapest way to get organized.",
            "B000E39T5U", None),
    ]
    rows = [
        ("Best hard box", "Plano EDGE 3700", "B07YF9LTFH", "Check price"),
        ("Best soft bag", "Plano Weekend Series 3500", "B08Q7V99GJ", "Check price"),
        ("Best backpack", "KastKing KarryAll 40/26L", "B0BKJXDTN3", "Check price"),
        ("Best tray system", "Plano Two-Tier StowAway 3700", "B0000BW2UA", "Check price"),
        ("Tightest budget", "Plano ProLatch 3700 Half-Size", "B000E39T5U", "Check price"),
    ]
    return gear_page("Gear", "Best tackle box for Indiana fishing",
        "Five ways to carry tackle &mdash; a hard box, a soft bag, a backpack, a two-tier tray system, and the cheapest credible box. No prices are shown on this page yet: no live Amazon price could be verified on Dec 1, 2026, so every button says Check Price until a price is checked live.",
        "No prices verified Dec 1, 2026 &mdash; check Amazon for the current price.",
        rows, cards)

def gear_hub_body():
    return """<section class="page active">
        <div class="crumb">Gear</div>
        <h1 class="pagetitle">Indiana fishing gear guides</h1>
        <p class="lede">Beginner gear for Indiana water &mdash; rods, reels, line, tackle boxes, tackle, fish finders and waders &mdash; picked for bank fishing, ponds and reservoirs, with prices dated to the day each was checked. Every guide follows the same pattern: a Quick Picks table, one award per product, honest drawbacks, and a full-width price button.</p>
        <div style="height:16px"></div>
        <div class="grid">
          <article class="card"><h3><a href="best-rod.html">Best fishing rod for beginners</a></h3><p>Five rods from $25 to $60 &mdash; the Ugly Stik GX2 combo, Berkley Cherrywood, KastKing Perigee II and a $20 dock rod.</p></article>
          <article class="card"><h3><a href="best-reel.html">Best fishing reel for beginners</a></h3><p>Four spinning reels &mdash; Daiwa Crossfire LT at $29.20, Pflueger President, Shimano Sienna and the KastKing Sharky III for big fish.</p></article>
          <article class="card"><h3><a href="best-fishing-line.html">Best fishing line</a></h3><p>Five lines &mdash; mono, fluorocarbon, braid, copolymer and a budget spool &mdash; for Indiana lakes and rivers. Prices not yet verified live; every button says Check Price until one is checked.</p></article>
          <article class="card"><h3><a href="best-tackle-box.html">Best tackle box</a></h3><p>Five ways to carry tackle &mdash; a hard box, a soft bag, a backpack, a two-tier tray system and a budget box. Prices not yet verified live; every button says Check Price until one is checked.</p></article>
          <article class="card"><h3><a href="tackle.html">Fishing tackle starter kit</a></h3><p>Six pieces for about $50 all in &mdash; a tackle box, soft plastics, a crankbait, hooks and bobbers, and jig heads.</p></article>
          <article class="card"><h3><a href="fish-finders.html">Best fish finder for Indiana lakes</a></h3><p>Garmin Striker 4, Striker Vivid 4cv, Lowrance HOOK Reveal 5 and the Striker 7sv upgrade &mdash; with the maps that matter on Indiana reservoirs.</p></article>
          <article class="card"><h3><a href="waders.html">Best waders for bank fishing</a></h3><p>TIDEWE bootfoot, FROGG TOGGS breathable, and HISEA neoprene &mdash; budget, summer and cold-water picks.</p></article>
        </div>
        <p class="affnote">Prices as seen on the dates noted on each guide's cards. Links earn us a small commission at no extra cost to you &mdash; see our <a href="disclosure.html">Affiliate Disclosure</a>.</p>
      </section>"""

# --- first trip, how, legal, contact, about ---------------------------------
FIRST_TRIP_PROSE = """<h2>Do you need a license?</h2>
<p>Yes, if you are 18 or older &mdash; with a few exceptions. An Indiana resident annual fishing license is $23, a nonresident annual is $60, a one-day license is $10 for residents and $15 for nonresidents, and a seven-day nonresident license is $35. A trout/salmon stamp is $11 on top, for residents and nonresidents alike. Seniors 64 and older pay $3 for an annual senior license, and anyone born before April 1, 1943 is exempt from needing a license at all. Youth under 18 generally do not need a license &mdash; confirm the exemption that applies to you on the DNR exemptions page. The license year runs April 1 to March 31. Buy online at gooutdoorsin.com or the GoOutdoorsIN app, or at bait shops, authorized retailers and DNR properties. There is a $3 tech fee online ($1 at retailers and DNR properties) plus a card processing fee. Prices verified from the Indiana DNR license-fees page, updated September 4, 2026.</p>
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
<p>Know the size and bag limits for what you're targeting before you keep a fish &mdash; the <a href="species.html">species page</a> lists them, and the current DNR Fishing Regulation Guide is the final word. Some waters have their own rules: Patoka Lake has a 15-inch minimum on largemouth bass, Hardy Lake a 9-inch minimum on crappie. If you are not sure, release it &mdash; a released fish can be caught again, and a kept fish can't be unkept. DNR runs several Free Fishing Days each year when no license is needed; see <a href="free-fishing-days-indiana.html">Indiana Free Fishing Days</a> for the current dates.</p>
<h2>Catch and release, done right</h2>
<p>Wet your hands before handling a fish, hold it horizontally and support its weight, keep it out of the water for seconds rather than minutes, and revive it in the water facing into the current before you let go. Barbless hooks or crimped barbs make release faster and easier on the fish.</p>
<div class="callout"><strong>The one rule that matters</strong>Go somewhere close, fish something simple, and come home wanting to go again. The fancy gear can wait.</div>"""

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

DISCLOSURE_PROSE = f"""<p>Last updated: December 6, 2026.</p>
<h2>The plain version first</h2>
<p>Some links on this site may earn the site a small commission if you buy or book through them. It never costs you extra, and it never changes what we recommend. As an Amazon Associate, Hoosier Fishing Directory earns from qualifying purchases.</p>
<h2>How it works</h2>
<p>Some of the product links on the gear pages &mdash; rods, reels, tackle, fish finders, waders &mdash; are affiliate links. If you click one and buy, the retailer pays this site a small commission at no extra cost to you. The price you pay is the same either way. Picks are chosen first, for fit and value; the link is added second. A link never makes a bad rod a good pick.</p>
<h2>Current status &mdash; read this before you click</h2>
<p>As of December 6, 2026, this site uses the same affiliate accounts as its sister sites, Hoosier Diamond Directory (baseball), Hoosier Softball Diamond Directory, and Hoosier Small-Town Weekends &mdash; one Amazon Associates account, one CJ account, one Impact account, one Awin account, and one AvantLink application (denied December 1, 2026) &mdash; so purchases and commissions pool together under the same accounts. <strong>Amazon Associates is live</strong>: gear links that point to Amazon carry the shared tracking tag (hoosierdiamon-20). <strong>Vrbo is live through the Expedia Group Travel Creator Program</strong> (accepted November 30, 2026), which covers Expedia, Hotels.com and Vrbo; Vrbo property links are tracked affiliate links through the Creator Hub (converted December 2, 2026). <strong>RVShare via CJ is live</strong> &mdash; approved December 5, 2026 (4% commission on completed stays, $7 for every new RV listed, 30-day cookie); the RV rental links on the stay blocks are tracked affiliate links through CJ. <strong>SAILO via Awin is live</strong> &mdash; approved December 8, 2026 (up to 5% commission on completed boat rentals, 60-day cookie); the SAILO link on the rentals page is a tracked affiliate link through Awin. <strong>Piscifun via Awin is live</strong> &mdash; approved December 14, 2026 (10% or higher commission, 30-day cookie); the Piscifun links on the best-reel guide are tracked affiliate links through Awin. <strong>Boats Group (Boat Trader) via Awin is live</strong> &mdash; approved December 17, 2026 (3% commission and $8 lead groups, 30-day cookie); the Boat Trader link on the rentals page is a tracked affiliate link through Awin. <strong>Campspot via Awin is live</strong> &mdash; joined December 18, 2026 (3% commission on completed bookings, 30-day cookie); the Campspot link on the rentals page is a tracked affiliate link through Awin. <strong>Garmin via Awin is pending</strong> &mdash; applied December 1, 2026 (2% on eligible products, 30-day cookie). <strong>Dick&rsquo;s Sporting Goods via the shared CJ account is pending</strong> &mdash; applied November 27, 2026 and awaiting manual review &mdash; so there are no Dick&rsquo;s links on this site yet. <strong>Rawlings via CJ is pending</strong> (applied November 29, 2026). <strong>Booking.com via CJ was DECLINED December 4, 2026</strong>, so there are no Booking.com links on property cards; the town-level &ldquo;search all stays&rdquo; links are tracked Expedia Creator links (converted December 7, 2026). Do not reapply until around February 2027. <strong>Expedia hotel links are live through the Expedia Group Travel Creator Program</strong> (converted December 5, 2026): 21 hotels link to tracked Expedia affiliate links, and 8 hotels not listed on Expedia link straight to the hotel&rsquo;s own booking page, which earns nothing. The 8 were re-checked on Expedia on December 6, 2026 and are still not listed there; the nearest Expedia-listed hotel to Lake Maxinkuckee (Holiday Inn Express Plymouth, about 15 minutes away) was added the same day. Two more tracked hotels were added December 7, 2026 &mdash; Drury Inn &amp; Suites Lafayette and Monticello Inn &mdash; with stay blocks on the Wabash, Tippecanoe, and White River guides. <strong>Pure Fishing and Simms Fishing via AvantLink are not available</strong>: the AvantLink publisher application (submitted December 1, 2026, website ownership verified the same day) was DENIED December 1, 2026 &mdash; AvantLink said the website or affiliate model did not appear to be a fit for its network. No merchant application to Pure Fishing (listed 10% content / 6% loyalty, 14-day cookie) or Simms (listed 10% headline, 30-day cookie) can be made until an AvantLink account exists; the only route AvantLink offered is a merchant invitation, so the site will re-apply once it is more established. No Pure Fishing or Simms links are on this site. <strong>Bass Pro Shops / Cabela&rsquo;s via Impact is not applied</strong>: the shared Impact account (8341845) was created through Fanatics&rsquo; signup link and has no Brands Marketplace access, the same block that kept Wilson, Walmart and Scheels unreachable, so Bass Pro cannot be reached until that access is fixed through Impact support (ticket #933268, opened December 1, 2026; re-evaluation requested December 10, 2026 and DECLINED December 14, 2026 &mdash; Impact said domain and social traffic does not yet meet Marketplace minimums and invited a reapplication after 6 months of growth; direct brand invitations remain possible) &mdash; no rate is claimed and no pages are built around it. <strong>Tackle Warehouse has no affiliate program we could find</strong> &mdash; checked in Awin and AvantLink, nothing listed. <strong>Karl&rsquo;s Bait &amp; Tackle was not found in Awin</strong> and its network is unverified. <strong>Tackle Direct is not on Rakuten</strong> (checked December 2, 2026), so it cannot be applied to there; its program, if any, is on another network. <strong>Sportsman&rsquo;s Guide via CJ was DECLINED December 7, 2026</strong>. <strong>Academy Sports via CJ was DECLINED December 9, 2026</strong>. <strong>Orvis via Rakuten cannot be applied to</strong>: the account shows the program does not meet its terms (an account-level block, confirmed December 7, 2026); no Orvis application has been filed and no Orvis links are on this site. This page will be updated when any of that changes.</p>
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
    dict(slug="article-biggest-fishing-tournaments-indiana-2027.html",
         title="Indiana's Biggest Fishing Tournaments in 2027: $22,000 First Place",
         date="December 28, 2026",
         blurb="Indiana's largest 2027 fishing tournaments ranked by money, field and reach: MLF's rebuilt BFL pays $22,000 for first, King Kat brings national catfish to Evansville, and the Hoosier Open, Slab Masters, kayak and muskie trails fill the calendar. Verified dates and entry fees, checked December 28, 2026.",
         body="""<img class="spotimg" src="tournament-weighin.jpg" alt="Anglers bagging fish over weigh-in tanks under a tent, with a bass boat behind them" width="1200" height="795" /><p class="photocredit">Photo: Tournament weigh-in &mdash; U.S. Army, public domain, via Wikimedia Commons.</p>
<p>Indiana's biggest tournament check in 2027 is not close. Major League Fishing rebuilt its Phoenix Bass Fishing League into a team-or-solo format, and the Indiana Division now pays <strong>$22,000 for first place at 150 boats</strong> &mdash; with stops on <a href="monroe-lake.html">Lake Monroe</a> and <a href="patoka-lake.html">Patoka Lake</a> this spring. But the biggest bass check is only one way to rank a tournament. A national catfish trail stops at Evansville, a homegrown bass series founded in 1996 runs four divisions, crappie anglers get a state championship, and kayak and muskie anglers each have a title worth chasing. Here are the seven biggest Indiana fishing tournaments of 2027, ranked, with the dates and entry fees we could verify from official sources on December 28, 2026. Where an organizer has not published a fee or a lake yet, we say so instead of guessing.</p>
<h2>The seven biggest, at a glance</h2>
<table>
<tr><th>Rank</th><th>Tournament</th><th>Fish</th><th>2027 Indiana dates</th><th>Entry</th></tr>
<tr><td>1</td><td>MLF Phoenix BFL, Indiana Division</td><td>Bass</td><td>Apr 24 Monroe; May 15 Patoka; Jun 19 Monroe; Jul 10 Ohio River; Aug 21 Ohio River</td><td>$500 per boat</td></tr>
<tr><td>2</td><td>King Kat Tournament Trail, Evansville</td><td>Catfish</td><td>May 8, Ohio River at Evansville</td><td>Confirm with organizer</td></tr>
<tr><td>3</td><td>Hoosier Open</td><td>Bass</td><td>Four divisions, four events each, April&ndash;July</td><td>$200 per team</td></tr>
<tr><td>4</td><td>Indiana Slab Masters</td><td>Crappie</td><td>Mar 20&ndash;Oct 17, eight events</td><td>$75 per team</td></tr>
<tr><td>5</td><td>Indiana Kayak Bass Nation Championship</td><td>Bass (kayak)</td><td>Aug 7&ndash;8, Lake Monroe</td><td>$75 per event</td></tr>
<tr><td>6</td><td>Indiana Muskie Classic</td><td>Muskie</td><td>May 21&ndash;23</td><td>Confirm with organizer</td></tr>
<tr><td>7</td><td>Indiana Bass Federation Zone 1</td><td>Bass</td><td>Apr 17&ndash;18 Lake James; May 8 <a href="wawasee-lake.html">Lake Wawasee</a>; Oct 2 Tournament of Champions</td><td>Confirm with IBF</td></tr>
</table>
<p>Every date on this page can move for weather, water levels or ramp closures. Confirm with the organizer before you travel, and bring an Indiana fishing license &mdash; you need one at 18 or older even to fish a tournament. The full month-by-month list is on our <a href="fishing-tournaments-indiana.html">2027 Indiana tournaments calendar</a>.</p>
<h2>1. MLF Phoenix BFL Indiana Division &mdash; the biggest money</h2>
<p>This is the headline. MLF's rebuilt Phoenix BFL lets you fish as a two-angler team or solo from the same boat for <strong>$500 per boat</strong>, and the payout is the largest verified first-place check in Indiana for 2027: <strong>$22,000 for first at 150 boats</strong>, including a $7,000 Phoenix bonus, rising to $29,000 at the 225-boat maximum. First place is guaranteed at $10,000 or more, the top 20 percent of the field gets paid, and the minimum check is $700. No other Indiana trail we checked comes near that.</p>
<p>The Indiana Division fishes five events: <strong>April 24 on Lake Monroe, May 15 on Patoka Lake, June 19 back on Monroe, July 10 on the Ohio River at Rocky Point, and August 21 on the Ohio River at Tanners Creek near Lawrenceburg.</strong> Qualifiers advance to the Central All-American on October 14&ndash;16 at Pickwick Lake, Tennessee, which has no entry fee and puts a Phoenix boat valued at $120,000 on the line, with a path to REDCREST 2028. If you fish one big-money event in Indiana this year, the April Monroe opener is the one &mdash; start with our <a href="monroe-lake.html">Monroe Lake guide</a> for ramps and shore access, and the <a href="article-largemouth-bass-indiana.html">largemouth bass guide</a> for how those fish set up in spring. A <a href="fish-finders.html">fish finder</a> you trust matters more on Monroe's timber than anywhere else on this list.</p>
<h2>2. King Kat at Evansville &mdash; national catfish comes to Indiana</h2>
<p>The King Kat Tournament Trail is a national catfish circuit, and its 2027 schedule brings it to the <strong>Ohio River at Evansville on May 8, 2027</strong>. That makes it the biggest catfish stage in the state this year: a national field, on big-river water, chasing the blue catfish the Ohio is known for. King Kat's schedule page, checked December 28, lists the date and place but does not state the entry fee or payout, so confirm both with the organizer before you plan the trip &mdash; we would rather leave a blank than invent a number.</p>
<p>New to river catfish? Our <a href="article-catfish-indiana.html">catfish guide</a> covers channel cats, flatheads and Ohio River blues, baits and limits. One honest note for southeast Indiana: the Ohio Valley River Cats event at Rising Sun bills itself as that corner of the state's largest catfish tournament, but its 2027 dates had not been announced as of December 28. In 2026 it ran September 12&ndash;13 for its 21st annual edition, so watch for a fall announcement rather than counting on a date.</p>
<h2>3. Hoosier Open &mdash; Indiana's homegrown big field</h2>
<p>The Hoosier Open is the tournament Indiana built for itself. Founded in 1996, it runs <strong>four divisions with four events each from April through July</strong>, fields have historically peaked near 150 boats, and there is no membership to buy. The 2027 rules put full entry at <strong>$200 per team</strong>, and fishing all four events in a division qualifies you for the Classic. For most Indiana bass anglers, this is the realistic big stage: real fields, familiar lakes, and a season-long points race instead of a single expensive Saturday.</p>
<p>Dates we verified from the official schedule include <strong>April 4 on Patoka Lake, April 11 on <a href="brookville-lake.html">Brookville Lake</a>, May 23 on Lake Monroe, June 13 at Rocky Point on the Ohio River, and July 18 back on Monroe</strong>. Note the Brookville date: it is April 11, not April 25 &mdash; we corrected our own calendar to match the official schedule when we checked it on December 28. Brookville in April also means walleye water, so the <a href="article-walleye-indiana.html">walleye guide</a> is worth a read before you launch.</p>
<h2>4. Indiana Slab Masters &mdash; the crappie championship trail</h2>
<p>Crappie anglers get a proper state trail. Indiana Slab Masters runs eight events in 2027: <strong>March 20 on Lake Monroe, April 3 on Patoka Lake, a two-day Super Event April 24&ndash;25 on Mississinewa and Salamonie, May 22 on Brookville Lake, June 12 at Tanners Creek, September 18 on Monroe, October 2 back on Mississinewa and Salamonie, and the State Championship October 16&ndash;17 at Rocky Point.</strong> Regular events are <strong>$75 per team including big fish</strong>; the championship is $150 with 100 percent payback, and fishing four regular events qualifies you for it.</p>
<p>That March 20 Monroe opener is the earliest big date on this list, and it lands right as crappie stage before the spawn. Our <a href="article-crappie-indiana.html">crappie guide</a> covers brush piles, jigs and the 25-fish daily limit, and the <a href="best-rod.html">best rod guide</a> covers the light spinning setups slab hunters actually use.</p>
<h2>5. Indiana Kayak Bass Nation Championship &mdash; biggest kayak title</h2>
<p>The biggest kayak bass title in the state is decided <strong>August 7&ndash;8, 2027, on Lake Monroe</strong>. Indiana Kayak Bass Nation's series leading into it includes <strong>April 10 on Brookville Lake, May 1 on Lake Wawasee, June 5 on Summit Lake, and July 10 on Patoka Lake</strong>, at <strong>$75 per event plus a $55 membership</strong>. Kayak tournaments are the cheapest way onto a big stage in Indiana &mdash; no boat payment, no gas bill, and Monroe in August rewards anglers who can slip into timber a bass boat cannot reach. If you need a boat first, our <a href="canoe-kayak-rentals.html">canoe and kayak rentals guide</a> lists verified Indiana liveries and lake rentals.</p>
<h2>6. Indiana Muskie Classic &mdash; the trophy fish, May 21&ndash;23</h2>
<p>The Indiana Muskie Classic returns <strong>May 21&ndash;23, 2027</strong>, announced December 17 in the event's official group. As of our December 28 check, the 2027 lake and entry fee had not been published in the sources we could verify, so confirm both with the organizer &mdash; we will not name a lake we cannot source. For scale, the 2026 Classic ran May 15&ndash;17 with a 50-team limit, and muskie events traditionally pay in trophies and bragging rights more than cash. That is the honest trade: this is the hardest fish on the list, and the field knows it. Brookville Lake is Indiana's best-known muskie water in the meantime; the <a href="brookville-lake.html">Brookville guide</a> covers access.</p>
<h2>7. Indiana Bass Federation Zone 1 &mdash; the federation route</h2>
<p>The Indiana Bass Federation's Zone 1 has three verified 2027 dates: the <strong>Regional Championship April 17&ndash;18 on Lake James, an Open May 8 on Lake Wawasee, and the Tournament of Champions October 2</strong>, with the championship lake still to confirm &mdash; federation minutes list it as to be announced. The full 2027 IBF Trail had not been announced as of December 28. The federation route suits club anglers who want a path from a local club to a state and national stage, and the Wawasee Open lands on Indiana's largest natural lake at the best time of year. Our <a href="wawasee-lake.html">Lake Wawasee guide</a> has the ramps and weed flats, and the <a href="best-reel.html">best reel guide</a> covers the spinning reels that handle Wawasee's pike when they crash a bass bait.</p>
<h2>Also worth knowing</h2>
<p><strong>USA Bassin</strong> runs Indiana regionals in the fall &mdash; September 26 on Monroe, October 3 on <a href="geist-reservoir.html">Geist Reservoir</a>, October 17 on Brookville and October 24 on Patoka, plus a Shafer Lake date &mdash; though its 2027 payout was not confirmed when we checked. The <strong>Fishers of Men</strong> weeknight series on Dogwood Lake is the budget end of the sport at $40 with a 25-boat cap, and it is the friendliest first tournament on this page. Geist and nearby <a href="morse-reservoir.html">Morse Reservoir</a> also host club events all season for Indianapolis anglers who do not want to drive to Monroe.</p>
<p>Two honest gaps. <strong>Bassmaster has no Indiana stop in 2027</strong> &mdash; no Opens, College or High School event in the state; the closest Opens stop is the St. Marys River in Michigan, June 23&ndash;25. And we found <strong>no large verified Indiana walleye trail for 2027</strong> as of December 28: Brookville is a real walleye fishery, but it is not home to a big walleye circuit, and we would rather say that plainly than pad this list.</p>
<h2>Which one should you fish?</h2>
<p>Chase the money and the MLF BFL is the only answer &mdash; $500 a boat for a shot at $22,000, on Monroe and Patoka water you can pre-fish from our lake guides. Want a season, not a Saturday, and the Hoosier Open at $200 a team or Slab Masters at $75 a team are the best value in the state. Fish from a kayak and the August Monroe championship is your title. Chase catfish or muskie and Evansville on May 8 and the Muskie Classic on May 21&ndash;23 are your weekends &mdash; just confirm the unpublished fees and lakes with those organizers first. Every date, lake and launch we have is on the <a href="fishing-tournaments-indiana.html">2027 tournaments calendar</a>, and the <a href="fishing-report-indiana.html">weekly fishing report</a> will tell you what those lakes are doing before you launch.</p>
<p class="golinks">Plan the season: <a href="fishing-tournaments-indiana.html">2027 tournaments calendar</a> &middot; <a href="monroe-lake.html">Monroe Lake guide</a> &middot; <a href="patoka-lake.html">Patoka Lake guide</a> &middot; <a href="brookville-lake.html">Brookville Lake guide</a> &middot; <a href="article-largemouth-bass-indiana.html">Largemouth bass</a> &middot; <a href="article-crappie-indiana.html">Crappie</a> &middot; <a href="article-catfish-indiana.html">Catfish</a> &middot; <a href="best-rod.html">Best rod</a> &middot; <a href="best-reel.html">Best reel</a> &middot; <a href="fish-finders.html">Fish finders</a></p>
<p class="meta">Sources checked December 28, 2026: Major League Fishing Phoenix BFL announcement and Indiana Division information (majorleaguefishing.com); King Kat 2027 schedule (<a href="https://kingkatusa.com/schedule.cfm?s=2027" target="_blank" rel="noopener">kingkatusa.com</a>); Hoosier Open official schedule and 2027 rules (<a href="https://hoosieropen.com/schedule" target="_blank" rel="noopener">hoosieropen.com/schedule</a>); Indiana Slab Masters December 16, 2026 schedule post and <a href="https://indianaslabmasters.com/membership-and-rules" target="_blank" rel="noopener">membership and rules</a>; Indiana Kayak Bass Nation <a href="https://indianakayakbassnation.com/pages/schedule" target="_blank" rel="noopener">schedule</a>; Indiana Muskie Classic official group announcement, December 17, 2026; Indiana Bass Federation Zone 1 minutes (indianabass.com). Fees, lakes or payouts not published by an organizer are marked confirm with organizer. Dates move &mdash; confirm before you travel.</p>"""),
    dict(slug="article-bluegill-indiana.html",
         title="Bluegill in Indiana: winter schools, spring beds, and the no-limit rule",
         date="December 28, 2026",
         blurb="Bluegill are the most fished fish in Indiana and the easiest to overlook. Where they school in winter, where they bed in May, the lakes that grow hand-size fish, and the unlimited statewide limit with four exceptions worth knowing.",
         body="""<img class="spotimg" src="bluegill.jpg" alt="A bluegill in profile showing the solid black ear flap and deep, flat body" width="1200" height="720" /><p class="photocredit">Photo: Bluegill (Lepomis macrochirus) &mdash; Trisha Shears, public domain, via USGS / Wikimedia Commons.</p>
<p>Ask a room of Indiana anglers what they caught first and most of them will say bluegill. The DNR calls sunfish the most fished species in the state, and bluegill are the reason: they live in farm ponds, glacial lakes, reservoirs, and slow stretches of river, they bite in every month of the year, and a hand-size one on light line fights well above its weight. Indiana is home to ten sunfish species, but bluegill and redear are the two that fill stringers. The quick identification check is the ear flap &mdash; solid black on a bluegill, with five to nine faint vertical bars down the side and a dark spot at the back of the dorsal fin. Our <a href="species.html">species page</a> lines the sunfish up side by side if the pumpkinseeds and green sunfish in your pond keep confusing the count.</p>
<p>Right now, in late December, bluegill are a deep-water school fish. As the temperature falls they slide off the banks into deeper water, group up, and slow down &mdash; the DNR's description is that they still feed in winter, just less aggressively, and once you locate one you have found the rest close by. That is the whole winter game, whether the water is open or capped: find the school over deeper weed edges and basin breaks, then fish small and slow right in front of them. On the northern glacial lakes that means the same water our <a href="article-ice-fishing-indiana.html">ice fishing guide</a> covers &mdash; Wawasee, Maxinkuckee, Sylvan, Clear, and Big Long all hold bluegill through the ice &mdash; and on open southern reservoirs it means vertical fishing over brush and channel edges, the same structure that holds winter <a href="article-crappie-indiana.html">crappie</a>. A tiny jig tipped with a wax worm or bee moth, barely moving, will outfish anything you have to talk them into chasing.</p>
<p>The lakes that grow the bluegill worth bragging about are mostly the northern natural lakes, where clear water and weed beds let fish reach eight, nine, even ten inches. <a href="wawasee-lake.html">Lake Wawasee</a> in Kosciusko County, Indiana's largest natural lake at 3,410 acres, is the headliner, with weed flats that hold panfish all year. <a href="maxinkuckee-lake.html">Lake Maxinkuckee</a> near Culver fishes the same way. Big Long Lake in LaGrange County and Clear Lake in Steuben County have the quality-over-quantity reputation, Sylvan Lake in Noble County is a DNR-picked bluegill lake, and Summit Lake in Henry County is the central-Indiana option with easy shore access. The big southern reservoirs &mdash; Monroe, Patoka, Brookville &mdash; all have bluegill in numbers, and the <a href="lakes.html">lakes page</a> covers the ramps and access for each. Honestly, though, the best bluegill water in Indiana might be a farm pond with permission and no pressure. The fish do not care how famous the lake is.</p>
<p>The season everyone waits for is the spawn. Sunfish bed in May when the water warms to around 65 degrees, males fanning circular nests in gravel and mud in the shallows and guarding them hard enough to strike at anything that wanders too close. A bedding colony looks like a patch of saucers on the bottom in two to five feet of water, usually near a bank with some cover, and for a couple of weeks the fishing is as close to guaranteed as it gets. Two honest cautions come with that. First, the biggest males are the ones guarding nests, and a lake can lose its best bluegill genetics if every bedding bull goes home in a bucket &mdash; the DNR notes that harvesting too many large bluegill leaves a population with few large fish, while harvesting too few stunts them small. Keeping a mess of seven- and eight-inch fish and releasing the true bulls is the balance most panfish anglers settle on. Second, beds are easy to find and easy to hammer; if a colony has three boats on it, go find your own.</p>
<p>Through summer the pattern flips to the clock. Bluegill feed by sight, peak early and late, and slide shallow in the morning and evening before retreating to deeper, cooler, oxygen-rich water in the heat of the day. Weed edges, dock shade, submerged trees, and the shady side of a point are the summer addresses. In fall they follow the cooling water back toward the shallows for a while, then the whole cycle resets into the deep winter schools. Our <a href="seasonal-species-calendar.html">seasonal calendar</a> puts bluegill against everything else month by month, which is handy when you are deciding whether a Saturday belongs to panfish or something with teeth.</p>
<p>The tackle could not be simpler, and the DNR's own list is the right one: 4- to 6-pound monofilament, a size 6 hook, a small round or pencil bobber, and a size 6 split shot pinched on four to eight inches above the hook so the rig stands the bobber up and gets the bait down. Red worms and bee moths are the classic baits; a piece of nightcrawler works when that is what the bait shop has. Adjust the bobber until the bait hangs just above the weeds or the bottom &mdash; if the bobber lays on its side, your rig is too long and the bait is sitting in the mud. Small jigs and tiny spinners catch plenty too, especially on the bigger fish, but if you are taking a kid or a first-timer, the bobber rig from our <a href="first-trip.html">first-trip guide</a> is still the fastest way to a bent rod. The link below is an Amazon affiliate link, and a purchase through it earns the site a small commission at no extra cost to you; prices change, so it checks the current price.</p>
<ul>
<li><strong>PLUSINNO 137-piece lure kit</strong> &mdash; small jigs and spoons in one box, sized right for bluegill and crappie when you want to cast instead of watching a bobber, and the same kit the species page lists for panfish work. <a href="https://www.amazon.com/dp/B0CT25MCP5?tag=hoosierdiamon-20" rel="noopener sponsored">Check price on Amazon &rarr;</a></li>
</ul>
<p>Now the rule that surprises people: Indiana has no statewide daily bag limit and no minimum size on bluegill. The state tried a 25-fish limit back in 1961 and repealed it in 1970 after research showed overfishing was not a concern on most lakes, and DNR surveys since have found the large majority of anglers keep fewer than 25 anyway. Redear sunfish, the bluegill's bigger cousin, are capped at 25 a day. Four waters carry their own panfish limits and they are worth memorizing if you fish them: J.C. Murphey Lake in Newton County allows 25 bluegill or redear a day combined, and Fidler Pond in Elkhart County, Failing Lake in Steuben County, and the Flat Fork Creek Park ponds in Hamilton County allow 15 a day of bluegill, redear, and crappie combined. Everywhere else, the limit is your conscience and the size of your cooler &mdash; and the <a href="species.html">species page</a> has the rest of the limits before you keep anything. You still need a license at 18 or older, $23 for a resident annual on the DNR's current fee page, good April 1 through March 31.</p>
<p><strong>The short version:</strong> bluegill are Indiana's everywhere fish, and winter is no reason to ignore them &mdash; they school deep, bite small and slow, and carry the ice season on the northern lakes. Wawasee, Maxinkuckee, Big Long, Clear, and Sylvan grow the hand-size fish; May beds at 65 degrees are the easiest fishing of the year; a size 6 hook, light line, and a bobber rig catch them in every season. Statewide there is no bag or size limit, with J.C. Murphey, Fidler Pond, Failing Lake, and Flat Fork Creek the exceptions to know. Keep a mess, release the bulls, and check the <a href="fishing-report-indiana.html">fishing report</a> for what the DNR is seeing this week. The <a href="gear.html">gear guides</a> cover the rod and reel side if your panfish setup needs an upgrade before spring.</p>"""),
    dict(slug="article-sauger-indiana.html",
         title="Sauger in Indiana: winter fishing below the Ohio River dams",
         date="December 21, 2026",
         blurb="December is when Indiana's southern border starts fishing. Sauger stack below the Ohio River dams all winter — where the public access is, how to jig them, and the 14-inch rule that catches people out.",
         body="""<img class="spotimg" src="sauger.jpg" alt="An angler holding a sauger with dark saddles across its back and a spotted spiny dorsal fin" width="1200" height="900" /><p class="photocredit">Photo: Sauger &mdash; USDA NRCS, public domain, via Wikimedia Commons.</p>
<p>When the reservoirs go quiet and the northern lakes are still deciding whether to freeze, the best moving-water fishing in Indiana is along the southern border. Sauger &mdash; the walleye's darker, river-built cousin &mdash; spend the winter gathering below the Ohio River locks and dams, and they stay catchable right through the coldest weeks of the year. The DNR puts it plainly: in winter and early spring sauger congregate downstream of the dams, numbers keep building until the late-March and early-April spawn, and Indiana's stretch of the Ohio provides abundant angling for them, especially for sauger. December is not the peak. It is the start of a season that gets better every week the water stays cold, which makes it exactly the right time to learn a dam tailwater before the crowds figure out the fish are there.</p>
<p>First, know which fish you are holding, because the limit counts sauger together with walleye and saugeye. A sauger is darker olive to brown than a walleye, with dark saddles across the back and rows of dark spots on the spiny dorsal fin, and &mdash; the quickest check on the bank &mdash; no white tip on the lower tail fin. A walleye is olive-gold with a black spot at the back of the spiny dorsal and that white tail edge. Saugeye, the hatchery cross, sit in between with faint saddles. Our <a href="species.html">species page</a> carries all three side by side, and the <a href="article-walleye-indiana.html">walleye guide</a> covers the stocked-lake side of the family. For scale: Indiana's sauger record is 6 pounds 1 ounce from the Tippecanoe River, so a 2-pound Ohio River fish is a good one and a 3-pounder is a story.</p>
<p>The access is better than most people expect, because the dams are the access. Working east to west along the Indiana bank, the state's own Ohio River guide lists Markland Dam near Markland in Switzerland County, reachable at DamVue River Camp or the Vevay boat ramp; McAlpine Dam at Clarksville, with the Falls of the Ohio State Park and its boat ramp at the George Rogers Clark Homesite, plus access at New Albany off Water Street in Jaycee Riverfront Park; Cannelton Dam, by following Taylor Street south from SR 66 in Cannelton; Newburgh Dam in the town of Newburgh off SR 66; and J.T. Myers Dam, 15 miles southwest of Mount Vernon in Posey County, accessible at Hovey Lake Fish &amp; Wildlife Area. Some sites may charge an access fee. That is five tailwaters spread across the whole southern tier, so most Hoosiers are within a reasonable drive of one of them &mdash; pick the dam closest to home and learn it properly instead of sampling all five badly. Our <a href="rivers.html">rivers page</a> puts the Ohio alongside the state's other moving water, and the <a href="winter-fishing-indiana-2026-27.html">winter fishing hub</a> covers what else is biting while you are down there.</p>
<p>How you fish them is refreshingly unglamorous. The DNR's own advice for walleye and sauger below dams is leadhead jigs with white or chartreuse soft plastics, and a warning every tailwater angler learns the expensive way: bring plenty, because the rocky bottom will claim its share. That is the whole game. Cast up and across, let the jig sink to the rocks, and work it back slow with short lifts, ticking bottom without dragging it. From a boat, vertical jigging over the deeper slack water below the dam does the same job with less snagging. A jig tipped with a minnow, a slowly retrieved crankbait, and blade baits lifted and dropped on a tight line all take fish when the jig bite slows. Sauger in cold water do not chase &mdash; they sit in the softer current behind rocks and along the seam where fast water meets slow, and they eat what drifts or hops past their nose. If you are not occasionally hanging up, you are probably fishing over their heads.</p>
<p>The rules on the Ohio are their own rulebook, and this is where visiting anglers get tripped up. On the main stem of the river &mdash; not the tributaries or embayments, where general Indiana regulations apply &mdash; the limit is 6 walleye, sauger, and saugeye per day in any combination, with a 14-inch minimum size and a possession limit of 12. That 14-inch floor is the one to remember: inland Indiana has no statewide size limit on sauger, but the Ohio River does, so measure before a fish goes on the stringer. Within 200 yards below any dam you may fish only with a fishing pole or hand line, and snagging is prohibited as a sport fishing method on the river. Indiana and Kentucky recognize each other's fishing licenses on the main stem, bank to bank, so an Indiana license covers you across the whole river &mdash; but step into a Kentucky tributary or embayment and you need a Kentucky license, and if you fish from the bank you follow the regulations of the state whose bank you are standing on. License prices checked December 21, 2026 on the Indiana DNR license-fees page: a resident annual fishing license is $23 and a nonresident annual is $60, and annual licenses run April 1 through March 31, so a 2026 license is good through March 31, 2027. Confirm the current rule for the exact water in the DNR's Ohio River regulations before you keep a fish.</p>
<p>A word on the water itself, because a dam tailwater in December deserves respect. The current below a lock and dam changes with generation and lock traffic, sometimes quickly, and the rocks and riprap that hold the fish are slick when they are wet or frosty. Fish from the bank where the access allows it, wear a life jacket in a boat &mdash; cold water gives you minutes, not a second chance &mdash; and check the river level and flow before you make the drive, because a flooded, muddy Ohio fishes poorly and banks that were dry last week can be under water. Dress for standing still in wind off the river, which is colder than the forecast makes it sound. None of this is a reason to stay home. It is the reason the anglers who do well down there look unhurried: they picked a safe spot, they brought enough jigs to lose, and they fished slow.</p>
<p><strong>Gear for the dams.</strong> You do not need a specialty setup: a medium-light to medium spinning rod, line you trust around rock, and a box of leadhead jigs and white and chartreuse soft plastics will catch sauger all winter. The starter kit this site already recommends for river walleye work covers the jig side of it &mdash; the link below is an Amazon affiliate link, and a purchase through it earns the site a small commission at no extra cost to you. Prices change, so the link checks the current price. Live minnows come from a local bait shop, not Amazon &mdash; buy those on the way to the river.</p>
<ul>
<li><strong>PLUSINNO 137-piece lure kit</strong> &mdash; small jigs and spoons in one box, the same kit the species page lists for walleye and sauger: its jigs tipped with a minnow are the standard river presentation, and losing a few to the rocks below a dam hurts less at kit prices. <a href="https://www.amazon.com/dp/B0CT25MCP5?tag=hoosierdiamon-20" rel="noopener sponsored">Check price on Amazon &rarr;</a></li>
</ul>
<p><strong>The short version:</strong> sauger are Indiana's winter river fish, stacked below the Ohio River dams from December into the late-March spawn. Learn one tailwater &mdash; Markland, McAlpine and the Falls of the Ohio, Cannelton, Newburgh, or J.T. Myers &mdash; fish a white or chartreuse jig slow along the rocks, bring more jigs than you think you need, and measure every fish against the Ohio's 14-inch minimum and 6-fish combined limit. An Indiana or Kentucky license covers the main stem bank to bank. The <a href="fishing-report-indiana.html">fishing report</a> tracks what the DNR is reporting each week, the <a href="article-winter-fishing-indiana.html">winter guide</a> covers steelhead and first ice for the other end of the state, and the <a href="gear.html">gear guides</a> cover the rod and reel side. Southern Indiana in December is not the off-season. It is sauger season, and it is just getting started.</p>"""),
    dict(slug="article-steelhead-indiana.html",
         title="Steelhead in Indiana: the winter run most anglers drive past",
         date="December 14, 2026",
         blurb="While the reservoirs ice over, chrome steelhead are pushing up Trail Creek and the St. Joseph River. Where the public access is, what to drift, and the stamp you need before you cast.",
         body="""<p>Most Indiana anglers put the rods away when the reservoirs start skinning over, and that is exactly when one of the state's best fish shows up. Steelhead &mdash; big, lake-run rainbow trout that live in Lake Michigan and run up its tributaries to spawn &mdash; are a December-through-March fishery here, not a summer one. The DNR stocks two strains: Skamania, the summer-run fish that come in from mid-July into fall, and the Michigan winter-run strain, which the DNR puts in the streams from mid-November to mid-March, with the bulk of the return in February and March. If you have never hooked one, understand what you are signing up for: a fresh steelhead in a small creek fights harder than anything else that swims in Indiana, and it will find every snag in the hole on its way out.</p>
<p>Three tributaries get stocked: Trail Creek at Michigan City, the East Branch of the Little Calumet River in Porter County, and the St. Joseph River through South Bend and Mishawaka. Trail Creek is the one to learn first, because the access is real. The DNR lists 10 public fishing sites on it, two of them handicap accessible &mdash; Hansen Park on E Street, Winding Creek Cove at 8th and Dickson, Fire Station #2 on U.S. 12, the Robert Peo access on Liberty Trail, Karwick Nature Park, the U.S. 35 crossing, Trail Creek Forks at U.S. 20, Johnson Road, and Creek Ridge Park. That matters more than it sounds: most Lake Michigan tributary banks run through private property, and the DNR is blunt that you need the landowner's permission to fish them. On Trail Creek you can park, walk in, and fish legally all day without guessing where the property line is.</p>
<p>The St. Joseph River is the other name to know, and it fishes differently &mdash; bigger water, more current, and steelhead mixed with salmon through South Bend and Mishawaka. Our <a href="st-joseph-river.html">St. Joseph River guide</a> covers the access and the seasons, and the <a href="rivers.html">rivers page</a> puts it alongside the state's other moving water. The East Branch of the Little Calumet and Salt Creek round out the northwest corner: Salt Creek runs through Imagination Glen and Haven Hollow parks near Portage, with two state-managed public fishing areas near Valparaiso. And when the creeks are blown out or locked up, the lake itself still gives you a shot &mdash; the Michigan City pier and the warmwater discharge at the NIPSCO generating station, just west of the DNR's Lake Michigan office on Water Street, are open to shore anglers, the discharge from sunrise to sunset. Our <a href="lake-michigan-pier-fishing-indiana.html">Lake Michigan pier guide</a> covers that shore game.</p>
<p>How you fish them is simpler than the fly-shop talk makes it sound. In the creeks, steelhead hold in the deeper runs and the soft water behind boulders and logjams, facing into the current, and they eat what drifts past their nose. The standard rig is a spawn bag, a waxworm, or a small jig drifted under a float at the speed of the current, ticking just above the bottom &mdash; set the float too shallow and you drift over their heads, too deep and you hang up every cast. Small spoons and spinners in silver, chrome, and chartreuse work when fish are fresh and aggressive, especially right after a rain pushes new fish in. On the pier and at the discharges, the DNR's own list is spawn bags, shrimp, nightcrawlers, and small spoons on 6- to 10-pound line, with a long-handled net &mdash; 8 to 12 feet &mdash; because you are often standing well above the water. Bring the net. Losing a steelhead at the wall because your net is six feet short is a story you only want to tell once.</p>
<p>Timing is about water, not the calendar. A good rain that raises the creek and stains it slightly is the starting gun: fish stage near shore in the lake and rush upstream on the rise, then settle into the holes as it clears. Dead-low, gin-clear water in a hard freeze is the toughest fishing of the winter; a mild afternoon after two days of rain is the best. Dress like you mean it &mdash; you will be standing in near-freezing water or on a windy pier for hours, and the angler who leaves at 10 a.m. with numb hands misses the fish that move at noon. Neoprene waders are the cold-water answer, and the <a href="waders.html">waders guide</a> has the picks; the cold-water pair there is the <a href="https://www.amazon.com/dp/B07Q7YBMQR?tag=hoosierdiamon-20" target="_blank" rel="noopener sponsored">HISEA neoprene chest waders on Amazon</a>. A medium spinning setup from the <a href="best-rod.html">best-rod</a> and <a href="best-reel.html">best-reel</a> pages handles the creek work fine &mdash; you do not need a specialty rod to start, just a smooth drag, because a steelhead's first run will test it.</p>
<p>Paperwork first, though, because this fishery has a rule the bass lakes don't: to fish for trout or salmon in Indiana you need the trout/salmon stamp on top of your fishing license. On the DNR's current fee page the stamp is $11, the resident annual license is $23, and a one-day resident license that includes trout/salmon privileges is $10 &mdash; a cheap way to try Trail Creek for a Saturday before committing to the season. In Lake Michigan and its tributaries, trout and salmon run under their own limits too, separate from the inland trout rules, so read the Lake Michigan section of the current DNR Fishing Regulation Guide before you keep a fish, and check the <a href="species.html">species page</a> for how the site lays the limits out. Licenses and stamps run April 1 through March 31, which means a stamp bought for the winter run covers you through the best of it in February and March.</p>
<p>That is the honest pitch: Indiana's steelhead run asks for cold hands, a drive to the northwest corner or South Bend, and a little patience between fish &mdash; and in return it gives you the strongest fish in the state, in moving water, in the months when most anglers are watching fishing shows instead of fishing. Start on Trail Creek at one of the public sites, drift a spawn bag through the deep run below the bridge, and keep your drag loose. Our <a href="winter-fishing-indiana-2026-27.html">winter fishing hub</a> and <a href="article-winter-fishing-indiana.html">winter guide</a> cover the rest of the cold-weather options &mdash; first ice, Ohio River sauger, and the pier bite &mdash; for the days the creeks don't cooperate.</p>"""),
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
    dict(slug="article-best-bass-lures-indiana.html",
         title="Best bass lures for Indiana lakes",
         date="December 1, 2026",
         blurb="Two kinds of Indiana water, two kinds of cover — timber down south, weeds up north. Match the lure to the cover and the season, and the bass come to you.",
         body="""<p>Indiana gives a bass angler two very different kinds of water to learn, and the lure that wins depends on which one you are on. The big southern reservoirs &mdash; Monroe Lake (10,750 acres, Indiana's largest inland lake), Patoka Lake (about 8,800 acres, the state's second-largest lake), and Brookville Lake (5,260 acres) &mdash; are steep, timber-filled, and full of points, creek channels, and standing wood. The northern natural lakes &mdash; Lake Wawasee, Indiana's largest natural lake at 3,410 acres, plus Webster, Tippecanoe, and the Barbee chain &mdash; are shallower, clearer, and weed-driven, with lily pads, milfoil, and docks doing most of the work that timber does down south. Central Indiana's Geist Reservoir (1,890 acres) and Eagle Creek Reservoir (about 1,350 acres) sit in between: lots of docks, riprap, and laydowns, close to Indianapolis. Start by matching the lure to the cover in front of you, not to a favourite lure.</p>
<p>In spring, when water climbs into the 50s and low 60s, bass move from winter depth toward shallow staging areas and then to spawning cover, and reaction baits earn their keep. On Patoka, lipless crankbaits and spinnerbaits worked slowly along secondary points, channel swings, and old roadbeds leading into coves are the standard pre-spawn approach, with jerkbaits and squarebill crankbaits taking over as the water warms into the mid-50s. On Monroe, spinnerbaits through flooded brush and around standing timber in creek arms such as Moores Creek and Salt Creek are a proven spring pattern, and jigs and creature baits fished tight to timber pick up fish that will not chase. Once bass are on beds in the high 50s and low 60s, slow down: a wacky-rigged Senko, a Texas-rigged creature bait, or a jig flipped into cover is the way to tempt a fish that is guarding a nest rather than feeding.</p>
<p>Summer splits the day in two. At dawn and dusk, bass push shallow to ambush bluegill, shad, and frogs along weed edges, shorelines, and docks &mdash; that is topwater time, with buzzbaits, walking baits, frogs, and poppers worked along weed lines, over lily pads, and parallel to docks. Wawasee is the classic example: frogs and buzzbaits over weed mats in July mornings, and a wacky-rigged Senko along the weedlines when the topwater bite fades. By midday, most fish slide deeper or under shade. On Monroe and Patoka that means deep-diving crankbaits along main-lake points, Carolina rigs and Texas rigs on deep flats, and football jigs around timber. On Brookville, drop-shot rigs on rocky points are a noted smallmouth presentation, and Ned rigs are reported effective there year-round. On Geist, docks are the summer structure that matters most &mdash; skip a weightless Senko or small jig as far back under the darkest part of the dock as you can, and fish swim jigs around docks and boat lifts.</p>
<p>The wacky-rigged Senko deserves its reputation in Indiana because it fishes cleanly in both kinds of cover. Rigged weightless on a finesse hook, it sinks slowly with a shimmy that tempts pressured fish, and it is at home along Wawasee's weedlines, on Eagle Creek's west-shore flats, and around Monroe's brush. Fish it on light line with a spinning setup &mdash; the kind of rod and reel covered on the site's <a href="best-rod.html">best-rod</a> and <a href="best-reel.html">best-reel</a> pages &mdash; cast past the cover, let it fall on a slack line, and watch the line rather than feeling for the bite. In timber, a Texas-rigged Senko or creature bait in green pumpkin or watermelon red flake is the snag-resistant alternative; in open water over a weed edge, the wacky rig is usually the better first cast.</p>
<p>Jigs and crankbaits are the workhorses for the rest of the year. A black-and-blue jig with a craw trailer, pitched to standing timber on Monroe or flipped into Patoka's laydowns, is a big-fish bait that stays in the strike zone and comes through wood better than a treble-hooked lure. Squarebill crankbaits in a shad pattern shine in shallow wood on Patoka because they deflect off cover and trigger reaction strikes; shallow crankbaits along riprap are likewise a noted pattern at Eagle Creek, including along the dam and the 56th Street causeway. For smallmouth, think rock, not wood: drop-shots and small swimbaits on Brookville's rocky points, and Ned rigs on the deeper, clearer structure that smallmouth prefer.</p>
<p>In fall, bass feed hard before winter, and covering water beats picking apart one spot. On Patoka, September through November is described as rivalling spring, with spinnerbaits, shallow and deep crankbaits, and larger topwater baits all producing as bass follow shad. The same logic holds on Monroe and Brookville: cast spinnerbaits and crankbaits along main-lake points, creek-channel intersections, and windblown banks where shad concentrate, and slow down with a jig when you find fish holding on a specific piece of timber or a rock break. As water cools through the 50s, bites get less frantic but the fish that do bite tend to be feeding deliberately &mdash; a good time to fish a jig or a slow-rolled spinnerbait thoroughly rather than burning a crankbait past them.</p>
<p><strong>The short version:</strong> match lure to cover &mdash; jigs and creature baits in timber (Monroe, Patoka); frogs, buzzbaits, and wacky Senkos in weeds (Wawasee); swim jigs and skipping plastics under docks (Geist). Spring means spinnerbaits and lipless crankbaits on points pre-spawn, then wacky Senkos and jigs on beds. Summer means topwater at dawn and dusk, deep crankbaits and rigs midday. Fall means covering water with spinnerbaits and crankbaits where shad gather. Confirm bass size and bag limits in the current Indiana DNR Fishing Regulation Guide before keeping fish &mdash; lake-specific rules apply on some waters.</p>"""),
    dict(slug="article-spring-crappie-indiana.html",
         title="Spring crappie fishing in Indiana",
         date="December 1, 2026",
         blurb="The spawn pulls scattered crappie into shallow, reachable cover — and for a few weeks a year, the bank angler can keep up with the boat.",
         body="""<p>Spring is the easiest time of year to catch Indiana crappie, because the spawn does what no amount of searching can do the rest of the year: it pulls scattered, deep fish into shallow, reachable cover. Crappie follow water temperature, not the calendar. They stage on channel edges and brush in 8&ndash;15 feet when water is in the 50&ndash;55 degree range, move into brush and timber in 4&ndash;8 feet at 55&ndash;60 degrees, and spawn in shallow brush and timber in 2&ndash;4 feet when water reaches roughly 60&ndash;68 degrees. In central Indiana that typically means mid-April through mid-May, with southern reservoirs such as Patoka often turning on earlier &mdash; sometimes with the first significant warming trend in February or March &mdash; and northern natural lakes running later. Watch the water temperature, not just the date: a cold snap can push fish back out to staging depth for days.</p>
<p>Monroe Lake is the place most Indiana crappie anglers start, and for good reason. It is the state's largest inland lake, holds both black and white crappie, and its standing timber, brush piles, and creek arms give spawning fish exactly the cover they want. In spring, crappie push out of the main-lake channel into creek arms, staging around brush piles and timber in 6&ndash;12 feet before moving to 2&ndash;5 feet to spawn. Good spring areas include the standing timber in the upper Salt Creek arm, brush piles along creek channels in the Fairfax and Cutright areas, shallow stump fields in the backs of secondary creek arms, and around the Paynetown causeway pilings. Bank anglers do well at the Paynetown causeway in spring, and a long rod (10&ndash;12 feet) helps reach into timber without spooking fish.</p>
<p>Patoka Lake is the other southern reservoir that belongs on any spring shortlist, and it is often described as one of the best crappie lakes in the state in recent years. Both black and white crappie are large and abundant there, and the lake is loaded with shallow brush and wood &mdash; in spring, crappie stage in 10&ndash;25 feet just outside spawning bays, then move into 2&ndash;8 feet around vegetation, docks, brush, and wood to spawn. The upper end of the Patoka River arm warms quickly and is heavily fished for that reason; Lick Fork and Painter Creek, with their flooded brush and spawning coves, are the arms most often named. Brookville Lake also produces quality crappie, and the same pattern applies: brush piles, creek-channel edges, and standing timber, shallow in spring and deeper once the spawn ends.</p>
<p>In north-central Indiana, Salamonie and Mississinewa reservoirs are the classic spring crappie pairing, and Salamonie is the better documented of the two. The Indiana DNR's own Salamonie Lake fishing page says the reservoir &ldquo;offers excellent crappie fishing throughout the year,&rdquo; with boat anglers finding fish near fish attractors, off points, and in wooded inlets, and it names the bank-fishing spots explicitly: the marina cove, the SR 105 causeway, Majenica Creek bridge, CR 750 E, the Dora cul-de-sac, and CR 680 E. The DNR also warns that lake levels at Salamonie fluctuate widely in February, March, and April, water is frequently turbid then, and driftwood floats freely from late April through early June &mdash; check levels and ramp conditions before you go, and expect spring fishing there to be a moving target after rain.</p>
<p>The tackle for spring crappie is deliberately simple, and that is part of the appeal for a beginner. The most effective presentation across Indiana is a small jig &mdash; typically 1/32- to 1/16-ounce tube or marabou jigs in chartreuse, pink, or white &mdash; fished under a slip bobber set 3&ndash;6 feet deep around spawning cover, or tipped with a minnow. Live minnows under a slip bobber set at 4&ndash;8 feet, fished tight to timber, are equally proven on Monroe. Light tackle, with 4- to 8-pound line, is the usual choice; a longer rod helps when dipping a jig into brush from a boat or reaching over bankside cover. For boat anglers, spider-rigging &mdash; trolling multiple rods with jigs over brush, usually with long poles fanned over the bow &mdash; is described as extremely effective on Monroe and particularly effective on larger reservoirs such as Monroe and Patoka, where crappie relate to submerged structure. It is a boat technique: bank anglers should instead pick one good piece of accessible cover &mdash; a causeway, a dock, a brush pile near a recreation area &mdash; and fish it thoroughly rather than trying to cover the whole lake.</p>
<p>Bank versus boat is really a question of access to cover. A boat lets you reach brush piles, standing timber, and fish attractors away from shore, and lets you spider-rig or vertical-jig over them; that is why the biggest spring catches on Monroe and Patoka usually come from boats. But spring is also the one season when bank fishing can keep up, because the fish come to the bank. The Paynetown causeway on Monroe and the SR 105 causeway on Salamonie are named bank spots precisely because causeway pilings and riprap hold spawning crappie within casting range. Arrive early on weekends &mdash; both spots are popular &mdash; fish the shady side of the pilings, keep your jig or minnow in the 2&ndash;6 foot zone, and move a short distance along the causeway if one stretch is quiet rather than leaving altogether.</p>
<p>On limits, the statewide picture is consistent across sources citing the 2026&ndash;27 Indiana Fishing Regulation Guide: crappie (black and white combined) are 25 per day, with no statewide minimum size, and the season is year-round. That is the rule for Monroe, Patoka, and Brookville. There are exceptions on specific waters &mdash; a 9-inch minimum at Dogwood Lake and Hardy Lake, and a 30-per-day limit on the Ohio River main stem are the ones most often cited &mdash; so treat 25 as the starting point, not the final word. Confirm the current rule for the exact water you are fishing in the current DNR guide before you keep fish, and consider releasing the largest slabs: keeping only fish over about 8 inches is a widely repeated suggestion for keeping a crappie fishery healthy, not a regulation.</p>"""),
    dict(slug="article-fall-fishing-indiana.html",
         title="Fall fishing in Indiana: walleye, muskie, and bass",
         date="December 1, 2026",
         blurb="Cooling water, schooling baitfish, and empty ramps. Fall is when Indiana's walleye, muskie, and bass all feed hard at once.",
         body="""<p>Fall is the season Indiana anglers who fish all year tend to point to when someone asks when to go. The reasons are straightforward: water that was too warm and too crowded in summer cools into the 50s and 60s, baitfish school up, and walleye, muskie, and bass all feed heavily before winter. October is often described as peak fall fishing, with water temperatures around 55&ndash;68 degrees, bass putting on weight, crappie schooling, and walleye feeding aggressively. September is the transition &mdash; water falling from the high 70s, fish starting to move shallow &mdash; and by late October into November the pattern shifts again, with fish sliding deeper as the water cools toward turnover. It is also simply a more comfortable time to fish: fewer pleasure boats, cooler days, and fish that are active through more of the day rather than only at dawn and dusk.</p>
<p>Brookville Lake is the first stop for fall walleye, and the DNR's own surveys back up its reputation: Brookville is 5,260 acres, its walleye (along with muskie and striped bass) are maintained by stocking &mdash; more than 10.5 million walleye fry were stocked in 2024 alone &mdash; and DNR describes it as one of Indiana's premiere walleye fisheries, with fish over 10 pounds and 30 inches on record in its management reports. Fall is called the second-best walleye period after spring: as water drops through the 50s, walleye move shallower and follow baitfish schools along main-lake structure and into tributary arms. Casting blade baits, jigging spoons, and trolling crankbaits all produce; night fishing with jerkbaits over shallow flats can be outstanding in October. The bread-and-butter presentation remains a jig tipped with a minnow or half a nightcrawler &mdash; a 1/8- to 3/8-ounce jig head, matched to depth and current, dragged or swum slowly along the bottom. Blade baits such as the Heddon Sonar or Silver Buddy, vertically jigged with short, sharp snaps near the bottom in 20&ndash;35 feet, are specifically noted as devastatingly effective in cold water at Brookville and Monroe.</p>
<p>The Tippecanoe River system is the river counterpart to Brookville in fall. The Tippecanoe below Oakdale Dam &mdash; the tailwater below Lake Freeman near Monticello &mdash; supports a natural-reproducing walleye population, one of the few river-run populations in the state, and fall is described as one of the best seasons for Lake Freeman walleye, with fish following shad and minnows onto points, flats, and rocky shorelines. Early fall, look for them on deep weed edges and rocky points in 10&ndash;22 feet; in October, 15&ndash;22 feet; in late fall, 20&ndash;25 feet. Jigs, swimbaits, spoons, crankbaits, jerkbaits, and spinnerbaits are all historically productive there in fall, and dragging jigs, bottom bouncers, or worm harnesses around ledge drop-offs catches fish consistently. Below the dam itself, the classic tailwater approach is a 1/4- to 3/8-ounce jig tipped with a fathead minnow, drifted downstream at the pace of the current with a short vertical line, or cast to current breaks &mdash; eddies, wing dams, points, and bridge pilings &mdash; and retrieved with a lift-and-drop motion. The DNR's tailwater guidance for these rivers also recommends white or chartreuse lead-head jigs, and notes that walleye are most active on overcast days and in the first couple of hours after sunset and before sunrise. Stay well back from the dam, watch flows (they can rise fast below Oakdale), and fish the softer edges and deeper pools when the water is up and stained.</p>
<p>The Maumee River around Fort Wayne is a third fall walleye option, with a caveat about where you are standing. The Maumee forms in Fort Wayne where the St. Mary's and St. Joseph rivers meet, and the hottest spot named in DNR-linked reporting is below Hosey Dam on the Maumee, where DNR biologist Jed Pearson is quoted describing electrofishing catch rates far above what biologists consider successful, with anglers regularly taking 20&ndash;30 walleye in a short session. Access there is limited &mdash; steep riverbanks near the Anthony Boulevard bridge, or by boating upstream from the nearest public ramp about five miles down River Road &mdash; so treat it as a spot to plan carefully, not a casual bank stop. The Maumee's well-known fall walleye run continues downstream into Ohio, where most of the famous fall fishing (and the tackle shops reporting on it) is located; if you fish downstream of the state line you need an Ohio license, and the lower river's September&ndash;November pattern &mdash; lower, clearer water, jigs tipped with minnows as the standard, crankbaits working better in clear fall water than in murky spring water &mdash; is the Ohio pattern, not an Indiana one. In Indiana, keep the Maumee claim to the Fort Wayne/Hosey Dam stretch.</p>
<p>For muskie, fall is not just good &mdash; the DNR calls late fall prime time. In a DNR release headlined &ldquo;Late fall is prime time for muskie fishing,&rdquo; the agency says muskies feed aggressively to prepare for the cold months, that tracking studies show muskies expand their range more in fall than in any other season, and that its stocking program stocked 22,960 muskies across 10 bodies of water in the month before the release, including 6,051 in Brookville Lake, 5,665 in the Tippecanoe Lake chain, 4,250 in the Barbee Lake chain, and 3,096 in Webster Lake, the lake the stocking program gets its eggs from. The DNR's November fishing report says the same thing in plainer terms: &ldquo;Fall offers some of the year's best opportunities for trophy muskies in northern Indiana, in lakes such as Webster, Barbee Chain, Bruce, Tippy Chain,&rdquo; with fish increasingly active as baitfish consolidate, responding to trolling and casting, and with potential for fish over 40 inches on deeper edges, remaining green vegetation, and transitional structure. The DNR muskie page confirms the waters: 10 populations maintained by stocking, including Webster (774 acres, 44-inch minimum), the Barbee Lakes chain (850 acres), the Tippecanoe chain (1,133 acres), Bruce Lake, and Brookville (5,260 acres). The statewide muskie rule on that page is 1 fish per day, 36 inches minimum, with a 44-inch minimum at Backwater, Kiser, and Webster lakes &mdash; confirm in the current DNR guide before keeping any muskie, and most muskie anglers release them. The state record, for scale, is 42 pounds 8 ounces from James Lake in 2002, per the DNR page.</p>
<p>How to fish them in fall depends on the water temperature. While the water is still in the 60s and early 50s, cast large lures &mdash; big sinking plastic jerkbaits such as the Bull Dawg or Medusa, and topwater walk-the-dog baits such as a magnum Zara Spook &mdash; over deep-water drop-offs and along the edges of remaining weed beds, which still hold prey fish. Guides on Webster Lake report using heavy baitcasters with 90-pound braided line and wire leaders, and lures up to 10 ounces, and note that muskies will sometimes hit at boatside after a figure-eight. As the water cools to around 55 degrees, the deeper part of a lake like Webster turns over, the water fouls, and muskies head shallow to evade the turbid water &mdash; try 3&ndash;10 feet then. By late October, with water back to 48&ndash;50 degrees, fish move back out to open water, and many muskie hunters switch to live bait, such as suckers fished under a bobber or on a quick-strike rig. On Brookville, trolling crankbaits in the lake's many timbered coves is the approach DNR muskie reports note, and the lake has produced past state-record muskies topping 30 pounds and 47 inches.</p>
<p>Fall bass round out the picture, and the pattern is the simplest of the three: follow the shad. On Monroe and Patoka, bass move shallow and feed aggressively in September and October, and the best approach is to fish main-lake points, creek-channel intersections, and areas where shad concentrate with spinnerbaits, crankbaits, and jerkbaits, then slow down with a jig on a specific point or break once you find fish. Some of the biggest bass of the year are caught in October, as fish put on weight for winter. As water cools further into November, expect fish to slide deeper and bites to slow &mdash; a jig or a slow-rolled spinnerbait fished thoroughly will out-fish a fast reaction bait on most days. Dress for the weather, watch for falling water levels on the flood-control reservoirs, and remember that a good fall day can turn cold fast once the sun drops.</p>
<p><strong>The short version:</strong> cooling water (September 68&ndash;78&deg;F falling; October 55&ndash;68&deg;F) concentrates baitfish and triggers heavy feeding. Walleye: Brookville Lake (blade baits and jigging spoons in 20&ndash;35 feet; jig-and-minnow along structure; jerkbaits at night in October); Tippecanoe River below Oakdale Dam (1/4&ndash;3/8 oz jig tipped with a minnow, drifted or cast to current breaks); Maumee River at Fort Wayne below Hosey Dam (limited bank access &mdash; plan it, don't wing it). Muskie: Webster Lake, Barbee chain, Tippecanoe chain, Bruce Lake, and Brookville &mdash; all DNR-stocked. Large jerkbaits and topwater early in fall; shallow (3&ndash;10 feet) at turnover around 55&deg;F; live suckers in late fall. Limit is 1/day, 36 inches (44 inches at Webster/Backwater/Kiser) &mdash; confirm in the current DNR guide. Bass: spinnerbaits, crankbaits, and jerkbaits on points and shad concentrations; jigs when fish are holding on a specific break. Safety: stay back from dams, check flows below Oakdale and lake levels on the reservoirs, and confirm all limits in the current DNR guide.</p>"""),
    dict(slug="article-largemouth-bass-indiana.html",
         title="Largemouth bass in Indiana: where, when, and how to catch them",
         date="December 5, 2026",
         blurb="Indiana's most popular game fish, lake by lake and season by season — where the big ones live, what changes when the water turns cold, and the limits that apply.",
         body="""<p>Largemouth bass is the fish most Indiana anglers start with and the one most of them never stop chasing. It lives in nearly every lake and river in the state, it eats within casting range of the bank for half the year, and it is one of the few Indiana game fish with no closed season &mdash; the bite runs all twelve months. This is the deep dive: where the good bass water is, how the bite changes with the seasons, and what the rules actually say.</p>
<img class="spotimg" src="largemouth-bass.jpg" alt="A largemouth bass swimming underwater, olive green with a dark lateral stripe" /><p class="photocredit">Photo: Largemouth bass &mdash; Robert Pos, CC BY 2.0, via Wikimedia Commons.</p>
<p>Start with the water, because Indiana bass fishing splits into two kinds and the fish behave differently in each. The big southern reservoirs &mdash; Monroe Lake (10,750 acres, the state's largest inland lake), Patoka Lake (about 8,800 acres), and Brookville Lake (5,260 acres) &mdash; are steep, timber-filled, and full of points, creek channels, and standing wood. Bass there relate to cover you can see: a laydown on a point, flooded brush in a creek arm, a stump row along a channel swing. The northern natural lakes &mdash; Lake Wawasee (3,410 acres, Indiana's largest natural lake), Maxinkuckee (1,910 acres), and the smaller glacial lakes &mdash; are shallower, clearer, and weed-driven, with lily pads, milfoil, and docks doing the work timber does down south. In between sit the metro reservoirs: Geist Reservoir (1,890 acres), where docks are the summer structure that matters most, and Eagle Creek Reservoir (about 1,350 acres), where riprap along the dam and the 56th Street causeway fishes like a river bank. The lure that wins depends on which kind of water you are standing on &mdash; our <a href="article-best-bass-lures-indiana.html">bass lures guide</a> matches lure to cover lake by lake.</p>
<p>Spring is when bass are easiest to find, because the spawn pulls them shallow. When water climbs into the 50s, bass move from winter depth toward staging areas on secondary points and channel swings, and reaction baits earn their keep: spinnerbaits and lipless crankbaits worked slowly along the route into the coves. Once the water reaches the high 50s and low 60s, bass move onto beds in shallow cover, and the bite changes completely &mdash; a fish guarding a nest is not feeding, so slow down to a wacky-rigged Senko, a Texas-rigged creature bait, or a jig flipped tight into cover. Summer splits the day in two: dawn and dusk, bass push shallow to ambush bluegill and shad along weed edges, shorelines, and docks, and that is topwater time &mdash; buzzbaits, frogs, and walking baits. By midday most fish slide deeper or under shade, and deep-diving crankbaits, Carolina rigs, and football jigs around timber take over. Fall is the feeding season: bass follow shad onto main-lake points and windblown banks, and covering water with spinnerbaits and crankbaits beats picking apart one spot &mdash; some of the biggest bass of the year are caught in October, as fish put on weight for winter.</p>
<p>December is the month that confuses people, because the weather turns and the bass seem to vanish. They don't. A December 4 report from Cagles Mill Lake put the water at about 46&deg;F, and at that temperature bass are deep, grouped up, and slow &mdash; but still eating. Fish the warmest part of the afternoon, slow everything down, and fish where the bait is: main-lake points, channel edges, and the deep side of docks and riprap. Small jigs, drop-shot rigs, and blade baits fished vertically or dragged slowly along the bottom are the December tools; a fast reaction bait burned past them mostly gets ignored. The same logic holds through the rest of winter: the fish are not gone, they are grouped up in the deepest holes, and a patient presentation in the right ten feet of water beats a fast one in the wrong hundred.</p>
<p>The tackle is deliberately simple, and the site's gear guides cover it piece by piece: a medium-heavy spinning or baitcasting setup from the <a href="best-rod.html">best-rod</a> and <a href="best-reel.html">best-reel</a> pages, 12- to 15-pound fluorocarbon or 30-pound braid with a fluorocarbon leader, and a small box of the lures in the <a href="article-best-bass-lures-indiana.html">bass lures guide</a> &mdash; a couple of jigs, a squarebill crankbait, a spinnerbait, a topwater frog, and a pack of Senkos with wacky hooks. That box, fished in the right cover, catches bass on every lake on this site. Bank anglers should lean on spring above all: it is the one season the fish come to the bank, and the Paynetown causeway on Monroe and the riprap at Eagle Creek both put bass within casting range without a boat.</p>
<p>On limits, the statewide rule as printed in the 2026&ndash;27 Indiana Fishing Regulation Guide is 5 black bass per day &mdash; largemouth, smallmouth, and spotted bass combined &mdash; with a 14-inch minimum on lakes. On rivers and streams the same 5-fish bag applies, but as a slot: no bass from 12 to 15 inches may be kept, and no more than 2 over 15 inches. There are lake-specific exceptions, and the one that matters most is Patoka Lake, where largemouth have a 15-inch minimum instead of 14. Confirm the rule for the exact water you are fishing in the current DNR guide before you keep a fish &mdash; and consider releasing the biggest ones either way, since the large females are the fish that make the next generation.</p>
<p><strong>The short version:</strong> fish timber in the southern reservoirs (Monroe, Patoka, Brookville), weeds in the northern natural lakes (Wawasee, Maxinkuckee), and docks and riprap on the metro reservoirs (Geist, Eagle Creek). Spring means spinnerbaits and crankbaits pre-spawn, then wacky Senkos and jigs on beds. Summer means topwater at dawn and dusk, deep crankbaits and rigs midday. Fall means covering water where shad gather. December means slow, deep, and patient &mdash; small jigs and drop-shots on points and channel edges, fished in the warmest part of the day. Limit is 5 black bass a day, 14 inches on lakes (15 inches at Patoka), slot limit on rivers &mdash; confirm in the current DNR guide.</p>"""),
    dict(slug="article-crappie-indiana.html",
         title="Crappie in Indiana: where, when, and how to catch them",
         date="December 5, 2026",
         blurb="Indiana's most generous bag limit and its most social panfish — black and white crappie, lake by lake and season by season, from the spring spawn to ice fishing at Salamonie.",
         body="""<p>Indiana is home to two species of crappie &mdash; black crappie and white crappie &mdash; and the DNR manages them jointly: one 25-fish daily bag, black and white combined, no closed season, and no statewide minimum size. That 25-fish bag is one of the most generous in the country, and it is why crappie is the fish that fills an Indiana cooler. Both species live in nearly every lake, pond, and slow river in the state, and both eat within casting range of the bank for much of the year. Black crappie lean toward clearer water and weed cover; white crappie tolerate murkier water and open reservoirs &mdash; but on most Indiana lakes you will catch both, often from the same brush pile.</p>
<img class="spotimg" src="crappie.jpg" alt="A black crappie swimming, deep-bodied with dark mottled spots" /><p class="photocredit">Photo: Black crappie &mdash; U.S. Fish and Wildlife Service Mountain-Prairie Region, public domain, via Wikimedia Commons.</p>
<p>Start with the water, because Salamonie Lake is the best crappie water in the state and the DNR says so on its own Salamonie page: the reservoir offers excellent crappie fishing throughout the year. Mississinewa next door is the classic pairing, and the two reservoirs are fished as a pair for a reason. Monroe Lake, the state's largest inland lake, holds both species around standing timber, brush piles, and creek arms; Patoka Lake is often described as one of the best crappie lakes in the state in recent years, with large fish and abundant shallow brush. Brookville, Eagle Creek, Geist, and Wawasee all hold good crappie, and Hardy Lake belongs on the list too &mdash; with a 9-inch minimum there, unlike the rest of the state. In rivers, look for crappie in slow backwaters and creek mouths rather than in the main current; they are a still-water fish even when they live in a river.</p>
<p>Spring is the famous season, and it gets its own guide on this site &mdash; our <a href="article-spring-crappie-indiana.html">spring crappie guide</a> covers the spawn in full, when warming water pulls scattered fish into shallow brush and the bank angler can keep up with the boat. Summer sends crappie deeper and tighter to cover: brush piles, standing timber, and dock shade in 8 to 15 feet, fished vertically or with a slip bobber set just above the cover. Fall is the other peak the DNR names &mdash; crappie move shallower again as baitfish gather in coves and creek arms, and jigs and minnows around docks and brush catch them through October and November. December is the month that tests patience: a December 4 report from Cagles Mill Lake put the water at about 46&deg;F with crappie at 3 to 5 feet &mdash; still catchable, but deep and slow, not moved up shallow. The move into the shallows is a spring spawn thing, not a December thing. Winter ends at the ice: Salamonie's ice fishing runs late December to late February at the SR 105 causeway, the Dora&ndash;New Holland area, and the beach, with small jigs fished vertically and patiently through the hole.</p>
<p>The tackle is deliberately simple, and that is part of the appeal. A light spinning setup from the <a href="best-rod.html">best-rod</a> and <a href="best-reel.html">best-reel</a> pages, 4- to 6-pound line, and a small jig &mdash; typically 1/32- to 1/16-ounce tube or marabou jigs in chartreuse, pink, or white &mdash; fished under a slip bobber set just above the brush, or tipped with a live minnow. From a boat, spider-rigging several rods over a brush pile is the way to find scattered winter and summer fish; from the bank, lean on spring above all, and the rest of the year fish docks, causeways, riprap, and any brush within casting range. The <a href="tackle.html">tackle guide</a> covers the small jigs and bobbers in detail, and the <a href="species.html">species page</a> carries the site's crappie jig picks.</p>
<p>On limits, the statewide rule as printed in the 2026&ndash;27 Indiana Fishing Regulation Guide is 25 crappie per day &mdash; black and white combined &mdash; with no minimum size and no closed season. The possession limit is twice the daily bag, 50 fish. There are exceptions, and the ones that matter most are Dogwood Lake in Daviess County and Hardy Lake in Scott County, where a 9-inch minimum applies, and the Ohio River main stem, where the limit is 30 a day. A few small waters cap panfish combined at 15 a day. Confirm the rule for the exact water you are fishing in the current DNR guide before you keep a fish &mdash; and consider releasing the smallest ones either way, since the 8- to 10-inch fish are the ones that make the next generation.</p>
<p><strong>The short version:</strong> two species, one 25-fish bag, no closed season. Fish Salamonie and Mississinewa first, then Monroe, Patoka, Brookville, and Eagle Creek. Spring means shallow brush and slip bobbers; summer means vertical jigs over brush in 8 to 15 feet; fall means following baitfish into the coves; December means slow and deep at 3 to 5 feet in 46-degree water; winter means ice fishing at Salamonie. Limit is 25 crappie a day, no size limit statewide (9 inches at Dogwood and Hardy), 30 on the Ohio River &mdash; confirm in the current DNR guide.</p>"""),
    dict(slug="article-catfish-indiana.html",
         title="Catfish in Indiana: where, when, and how to catch them",
         date="December 5, 2026",
         blurb="Three species, one state full of catfish water — channel cats everywhere, flatheads in the big rivers at night, and blue cats in the Ohio River. Where to find them, what to feed them, and the limits that apply.",
         body="""<p>Indiana is home to three catfish species &mdash; channel, flathead, and blue &mdash; and the state is full of water that holds them. Channel catfish are the everyday fish: the most abundant and widely distributed catfish in Indiana, stocked in community ponds, reservoirs, and state park lakes, catchable from the bank on a simple bottom rig. Flatheads are the trophy: solitary predators that can top 50 pounds and feed almost exclusively at night on live bait. Blue catfish are the giants: the Indiana state record is 104 pounds, caught in the Ohio River in 1999, and blues are still expanding up the Ohio and the lower Wabash. One fish, three very different hunts &mdash; and the bait, the water, and the hour all change with the species.</p>
<img class="spotimg" src="catfish.jpg" alt="A channel catfish swimming underwater among weeds, grey-blue with long barbels" /><p class="photocredit">Photo: Channel catfish &mdash; Eric Engbretson, U.S. Fish and Wildlife Service, public domain, via Wikimedia Commons.</p>
<p>Start with the water, because the Ohio River is the number-one catfish water in the state &mdash; all three species, with the tailwaters below the Cannelton and Newburgh locks and dams the trophy stretches. Inland, the Wabash River from Lafayette to Vincennes is the big-river flathead water; the White River from Indianapolis downstream holds tremendous flatheads, with the Williams Dam stretch the trophy spot; and the St. Joseph River around South Bend, Mishawaka, and Elkhart is northern Indiana's catfish river. On lakes, Patoka holds channel and flathead catfish in deep structure, Monroe holds both around timber and creek channels, Brookville holds them along its rocky points and creek arms, and Eagle Creek is DNR-stocked with channel catfish and has some of the best bank access in the state. Turtle Creek Reservoir in Sullivan County is the special case: a warm-water power-plant lake with no daily bag limit on channel catfish. Morse Reservoir and Cecil M. Harden Lake (Raccoon) round out the list. Our <a href="wabash-river.html">Wabash</a>, <a href="white-river.html">White River</a>, and <a href="st-joseph-river.html">St. Joseph</a> guides cover the river access points; the <a href="monroe-lake.html">Monroe</a>, <a href="patoka-lake.html">Patoka</a>, and <a href="eagle-creek-reservoir.html">Eagle Creek</a> guides cover the lakes.</p>
<p>Spring is the easiest time to catch them. In April and May, when water runs 52 to 64 degrees, catfish move shallow and feed hard before the spawn, and a bank angler with cut bait can keep up with a boat. Summer is night fishing: flatheads especially feed after dark in 74- to 84-degree water, and the biggest fish of the year come on live bluegill fished in logjams after midnight. Fall follows the shad: as baitfish school up in 52- to 66-degree water, catfish feed heavily in creek mouths and along channel edges. December is the month that tests patience: the fish slow down and group up in the deepest holes, but they keep eating &mdash; cut bait is the December pick, with cut shad the usual first choice over chicken liver and shrimp for cold-water bank fishing. Fish the warmest part of the day, fish deep, and fish slow. Turtle Creek fishes well into winter because the power-plant discharge keeps its water warm, and bank fishing is the way in there in the cold months.</p>
<p>The bait changes with the species, and getting it right matters more than the rod. Channel cats are the least picky: chicken liver, nightcrawlers, cut shad, commercial stink bait, and hot dogs all catch them, and a simple slip-sinker rig fished on the bottom is the standard presentation. Flatheads want live bait and little else: a 3- to 5-inch live bluegill or creek chub on a circle hook, fished tight to a logjam or undercut bank at night, is the trophy presentation. Blues want fresh cut bait: cut skipjack herring and cut gizzard shad fished in deep channel holes and below dams. The tackle scales with the fish: a medium-heavy rod and a sturdy reel from the <a href="best-rod.html">best-rod</a> and <a href="best-reel.html">best-reel</a> pages, line from the <a href="best-fishing-line.html">best-fishing-line</a> page in the 20- to 30-pound class, circle hooks, and a slip-sinker rig. Bank anglers should lean on channel cats above all: they are the species that comes to the bank, at Eagle Creek's pier, Monroe's causeway riprap, and any riverbank with a deep hole below it.</p>
<p>On limits, the statewide rule as printed in the 2026&ndash;27 Indiana Fishing Regulation Guide splits catfish by water. In rivers and streams &mdash; and on the Ohio River main stem &mdash; channel, blue, and flathead catfish have no daily bag limit, with a 13-inch minimum size. In lakes and reservoirs the three species share a 10-fish combined daily bag, with no minimum size. Everywhere, the trophy cap applies: no more than one blue catfish of 35 inches or more, one flathead of 35 inches or more, and one channel catfish of 28 inches or more per day. The possession limit is twice the daily bag. One exception is worth knowing: Turtle Creek Reservoir has no daily bag limit on channel catfish. The season is year-round &mdash; there is no closed season on catfish in Indiana. Confirm the rule for the exact water you are fishing in the current DNR guide before you keep a fish &mdash; and consider releasing the biggest ones either way, since the large fish are the ones that make the next generation.</p>
<p><strong>The short version:</strong> three species, three hunts. Channel cats: everywhere, chicken liver and cut shad on a slip-sinker rig, bank-friendly. Flatheads: big rivers at night, live bluegill in logjams, Wabash and White River. Blues: Ohio River below the dams, fresh cut skipjack in deep holes, 104-pound state record. Spring means shallow and feeding (52&ndash;64&deg;F); summer means nights (74&ndash;84&deg;F); fall means following shad; December means cut bait, deep holes, and the warmest part of the day. Limits: unlimited on rivers with a 13-inch minimum, 10 a day combined on lakes, trophy cap of one fish each at 28 inches (channel) and 35 inches (blue, flathead) &mdash; confirm in the current DNR guide.</p>"""),
    dict(slug="article-smallmouth-bass-indiana.html",
         title="Smallmouth bass in Indiana: where, when, and how to catch them",
         date="December 6, 2026",
         blurb="Indiana's river bass — the hardest-fighting fish in the state, from the Tippecanoe's riffles to Brookville's rocky points. Where to find them, what to throw, and the limits that apply.",
         body="""<img class="spotimg" src="smallmouth-bass.jpg" alt="A smallmouth bass swimming underwater, bronze with dark vertical bars" /><p class="photocredit">Photo: Smallmouth bass &mdash; Eric Engbretson, U.S. Fish and Wildlife Service, public domain, via Wikimedia Commons.</p>
<p>Smallmouth bass are Indiana's river fish, and pound for pound the hardest-fighting freshwater fish in the state. Largemouth own the weeds and the timber; smallmouth own current and rock — the riffles, the seams below a gravel bar, the rocky points of a clear reservoir. They are also the fish behind the newest entry in the Indiana record book: the state record smallmouth weighed 8 pounds 3.6 ounces, caught by Rex Remington in Monroe Lake on March 3, 2024, breaking a record of 7 pounds 4 ounces that had stood since 1992 at Twin Lake in LaGrange County. A 2-pound river smallmouth on light tackle fights harder than a largemouth twice its size, which is why anglers who find them rarely go back to anything else.</p>
<p>Start with the rivers, because that is where Indiana's smallmouth fishing is best. The Tippecanoe River is the state's premier smallmouth river — clear, rocky, and wadable for long stretches, with public access at Tippecanoe River State Park and the towns along its course. The White River from Indianapolis downstream holds strong smallmouth in its riffles and ledges, the Wabash carries them from Lafayette to Vincennes, and the St. Joseph River around South Bend, Mishawaka, and Elkhart is northern Indiana's smallmouth river. Sugar Creek, the Blue River, and the Eel River round out the list — smaller water, wade-friendly, and full of fish in the 12- to 16-inch class. On lakes, Brookville Lake is Indiana's best smallmouth lake: deep, clear water and rocky shoreline that mimic a river, with fish regularly over 4 pounds on rocky points and steep banks. Monroe Lake is the record water, Patoka Lake holds them along its rocky points and creek arms, and the upper sections of Cagles Mill Lake (Lieber State Recreation Area) hold a solid population too. Our <a href="tippecanoe-river.html">Tippecanoe</a>, <a href="white-river.html">White River</a>, <a href="wabash-river.html">Wabash</a>, and <a href="st-joseph-river.html">St. Joseph</a> guides cover the river access points; the <a href="brookville-lake.html">Brookville</a>, <a href="monroe-lake.html">Monroe</a>, and <a href="patoka-lake.html">Patoka</a> guides cover the lakes.</p>
<p>Spring is the best time to catch them. In April and May, when the water runs in the mid-50s to mid-60s, smallmouth move shallow and feed hard before the spawn, and a wading angler can keep up with any boat. The spawn itself runs late spring, with males guarding nests on gravel in a foot or two of water — fish the edges, not the beds, and leave the guarding males alone. Summer means early and late: fish the current seams and the shade in the morning and evening, and work topwater over the riffles at first light. Fall follows the baitfish: as shad and minnows school up, smallmouth feed aggressively in creek mouths and along channel edges before winter. December is the month that tests patience: the fish slow down and group up in the deepest pools, but they keep eating — a tube jig or hair jig fished slow along the bottom, in the warmest part of the day, is the December pick. The Tippecanoe and the White River both stay fishable from the bank through the cold months, and a winter smallmouth in clear water is worth the cold hands.</p>
<p>The tackle is lighter than largemouth gear, and that is the point. A light to medium-light spinning rod from the <a href="best-rod.html">best-rod</a> page, a 2500-size reel from the <a href="best-reel.html">best-reel</a> page, and 6- to 8-pound line from the <a href="best-fishing-line.html">best-fishing-line</a> page is the standard river setup. The lures are small and natural: tube jigs in green pumpkin and smoke, Ned rigs, small crankbaits that dive 3 to 6 feet, spinnerbaits in white and chartreuse, and topwater poppers over the riffles on summer mornings. Live bait works too — hellgrammites, minnows, and crayfish are the river staples. Bank and wading anglers have the advantage here: wade the riffles, cast upstream, and work the lure down the seam where fast water meets slow. The <a href="tackle.html">tackle guide</a> covers the small jigs and crankbaits in detail, and the <a href="article-best-bass-lures-indiana.html">bass lures article</a> matches lure to cover by season.</p>
<p>On limits, the statewide rule as printed in the 2026&ndash;27 Indiana Fishing Regulation Guide treats smallmouth as black bass, combined with largemouth and spotted bass. In lakes and reservoirs the rule is 5 bass a day combined, with a 14-inch minimum size. In rivers and streams it is also 5 a day combined, but with a slot: no bass from 12 to 15 inches may be kept, and no more than two over 15 inches may be kept. Lake Michigan allows 3 a day at 14 inches, and the Ohio River main stem allows 6 a day at 12 inches. The possession limit is twice the daily bag. The season is year-round &mdash; there is no closed season on bass in Indiana. Special waters change the rule: Sugar Creek allows only one bass a day at 20 inches, Patoka Lake carries a 15-inch minimum, and rivers in the southern counties along the Ohio River use a 12-inch minimum instead of the slot, except on the Blue River, where the slot still applies. Confirm the rule for the exact water you are fishing in the current DNR guide before you keep a fish &mdash; and consider releasing the biggest ones either way, since the large fish are the ones that make the next generation.</p>
<p><strong>The short version:</strong> Indiana's river bass, hardest-fighting fish in the state. Fish the Tippecanoe first, then the White, Wabash, and St. Joseph rivers, and Brookville Lake for the lake fish — Monroe holds the 8-pound-3.6-ounce state record from 2024. Spring means shallow and feeding in the mid-50s to mid-60s; summer means early, late, and topwater over the riffles; fall means following baitfish; December means slow jigs in deep pools in the warmest part of the day. Tackle: light spinning rod, 6- to 8-pound line, tube jigs, Ned rigs, and small crankbaits. Limits: 5 black bass a day combined, 14 inches on lakes, the 12-to-15-inch slot on rivers &mdash; confirm in the current DNR guide.</p>"""),
    dict(slug="article-walleye-indiana.html",
         title="Walleye in Indiana: where, when, and how to catch them",
         date="December 7, 2026",
         blurb="Indiana's night fish — the low-light hunter behind the state's most storied record tie. Brookville Lake grows them, the Tippecanoe and Maumee rivers run them, and December is still a walleye month if you fish slow and deep.",
         body="""<img class="spotimg" src="walleye.jpg" alt="A walleye swimming, olive and gold with dark saddles" /><p class="photocredit">Photo: Walleye &mdash; Eric Engbretson, U.S. Fish and Wildlife Service, public domain, via Wikimedia Commons.</p>
<p>Walleye are the fish Indiana anglers talk about in low voices, usually after dark. They are the largest member of the perch family in North America, olive and gold with a black spot at the rear of the spiny dorsal fin and a white edge on the tail &mdash; and they are built for the hours most anglers have already gone home. Those glassy, reflective eyes gather what little light is left at dusk and dawn, which is why walleye feed hardest when the light is worst. The state record says everything about how good Indiana walleye water can be: it is a tie at 14 pounds 4 ounces, one fish from the Kankakee River in 1974 and one from the Tippecanoe River in 1977, and nothing has beaten either one in fifty years. Most of the walleye you will actually catch are 15 to 20 inches and one to three pounds &mdash; a 14-inch fish is two to three years old, a 16-incher three to four &mdash; but every cast carries the chance of the fish that ties the record.</p>
<p>Start at Brookville Lake, because Brookville is not just the best walleye lake in Indiana &mdash; it is where Indiana's walleye come from. Each spring the DNR collects about 30 million walleye eggs at Brookville, which become roughly 25 million fry, 410,000 fingerlings, and 30,000 advanced fingerlings stocked into lakes and rivers across the state. More than 10.5 million fry went out in 2024 alone. The lake's own fishery is the payoff: DNR calls Brookville one of the state's premiere walleye fisheries, with fish over 10 pounds and 30 inches on record in its management reports. Fish it the way the fish live there &mdash; drop-offs and channel edges, main-lake structure, and the tributary arms where baitfish gather. Our <a href="brookville-lake.html">Brookville Lake guide</a> covers the ramps, the shore access, and where to stay if you make a weekend of it.</p>
<p>The rivers are the other half of the story, and Indiana has two that matter. The Tippecanoe River below Oakdale Dam &mdash; the tailwater below Lake Freeman near Monticello &mdash; supports a natural-reproducing walleye population, one of the few river-run populations in the state, and the Norway Dam tailrace fishes the same way. The Maumee River below Hosey Dam in Fort Wayne is the famous one: DNR electrofishing there found almost one walleye per minute, and anglers regularly take 20 to 30 fish in a short session. The spring run peaks March to April, and the fall feed before ice-up is a second, less-crowded season. Access at Hosey is limited &mdash; steep banks near the Anthony Boulevard bridge, or by boat from a ramp about five miles down River Road &mdash; so plan it, don't wing it. The other lakes fill in the map: Monroe Lake is stocked annually (DNR tracked its walleye with radio tags in a 2008&ndash;09 study), Lake Maxinkuckee got 18,540 fingerlings in October 2026, Mississinewa's tailwater below the dam is strong for spring walleye and saugeye, Salamonie gets fingerlings every year, and Patoka is stocked too. Our <a href="tippecanoe-river.html">Tippecanoe</a>, <a href="maumee-river.html">Maumee</a>, <a href="wabash-river.html">Wabash</a>, and <a href="white-river.html">White River</a> guides cover the river access points; the <a href="monroe-lake.html">Monroe</a>, <a href="maxinkuckee-lake.html">Maxinkuckee</a>, and <a href="patoka-lake.html">Patoka</a> guides cover the lakes.</p>
<p>Spring is the season the walleye run gets the attention, and for good reason: fish move shallow to spawn in rocky areas and river riffles, and the March-to-April runs on the Maumee and the Tippecanoe are the most concentrated fishing of the year. Summer sends them deep and makes dawn and dusk the hours that matter &mdash; walleye are most active on overcast days and in the first couple of hours after sunset and before sunrise, and a summer midday is the worst time to chase them. Fall is the second-best season after spring: as water drops through the 50s, walleye move shallower and follow baitfish schools along main-lake structure and into tributary arms, and night fishing with jerkbaits over shallow flats can be outstanding in October. December is the month that tests patience, and it is still a walleye month: the fish are deep, grouped up, and slow, but they keep eating. Fish the warmest part of the afternoon, fish 20 to 35 feet, and fish slow &mdash; blade baits and jigging spoons worked vertically, and a jig tipped with a minnow dragged along the bottom. Our <a href="article-fall-fishing-indiana.html">fall fishing guide</a> covers the October walleye bite in full, and the <a href="article-winter-fishing-indiana.html">winter guide</a> covers where the fishing stays good once the water drops below 40 degrees.</p>
<p>The tackle is deliberately simple, and the jig-and-minnow is still the presentation everything else is measured against: a 1/8- to 3/8-ounce jig head matched to depth and current, tipped with a fathead minnow or half a nightcrawler, dragged or swum slowly along the bottom. Blade baits such as the Heddon Sonar or Silver Buddy, vertically jigged with short, sharp snaps near the bottom, are devastatingly effective in cold water. Trolling crankbaits covers water on the big reservoirs, and on the rivers the classic tailwater approach is a jig drifted downstream at the pace of the current, or cast to current breaks &mdash; eddies, wing dams, points, and bridge pilings &mdash; and retrieved with a lift-and-drop motion. Bottom bouncers and worm harnesses dragged around ledge drop-offs catch fish consistently too. The rod is a medium-light spinning setup from the <a href="best-rod.html">best-rod</a> page, a 2500-size reel from the <a href="best-reel.html">best-reel</a> page, and 6- to 10-pound line from the <a href="best-fishing-line.html">best-fishing-line</a> page; the <a href="tackle.html">tackle guide</a> covers the jigs and crankbaits, and the <a href="fish-finders.html">fish finder guide</a> is what finds the drop-offs and channel edges in the first place. Bank anglers should lean on the tailwaters below the dams and the causeways: that is where walleye come within casting range without a boat.</p>
<p>Two cousins share the water, and telling them apart matters because the bag limit counts them together. Sauger are the river fish &mdash; darker olive to brown, with dark saddles across the back and scattered dark bars on the spiny dorsal &mdash; common in the larger rivers, especially the Ohio and the Wabash, and the state record is 6 pounds 1 ounce from the Tippecanoe River. Saugeye are the hatchery cross: female walleye eggs from Brookville Lake crossed with male sauger milt from the Ohio River, about 1.1 million fry and 117,000 fingerlings stocked a year, and they survive and grow better than walleye in warm, turbid lakes where walleye stocking had poor results. The saugeye record is 8 pounds 8 ounces from Scottsburg Reservoir. All three &mdash; walleye, sauger, saugeye &mdash; count toward the same six-fish daily bag, so learn the difference before you fill a stringer: walleye are olive-gold with the black dorsal spot and white tail edge, sauger are darker with saddles, saugeye are in between with faint saddles and dark bars or spots. The <a href="species.html">species page</a> carries the site's walleye, sauger, and saugeye entries side by side.</p>
<p>On limits, the statewide rule as printed in the 2026&ndash;27 Indiana Fishing Regulation Guide is 6 walleye, sauger, and saugeye per day, in combination, with a year-round season. The walleye minimum is where it gets specific: 14 inches for waters south of State Road 26, and 16 inches for waters north of it. There are exceptions worth knowing before you keep a fish &mdash; Bass Lake and Wolf Lake drop back to 14 inches, Lake George is 15 inches, and Wall Lake is 16 inches with a two-fish daily bag. Sauger and saugeye have no statewide size limit, except at Huntingburg Lake, Glenn Flint Lake, and Sullivan Lake, and on the Ohio River, where the minimum is 14 inches. Confirm the rule for the exact water you are fishing in the current DNR guide before you keep a fish &mdash; and consider releasing the biggest ones either way, since the large females are the fish that make the next generation.</p>
<p><strong>The short version:</strong> Indiana's night fish, built for low light. Fish Brookville first &mdash; the state's premier walleye lake and the source of its stocking program &mdash; then the Tippecanoe below Oakdale Dam and the Maumee below Hosey Dam in Fort Wayne, with Monroe, Maxinkuckee, Mississinewa, Salamonie, and Patoka filling in the map. Spring means the March-to-April river runs; summer means dawn and dusk; fall means blade baits and jigging spoons in 20 to 35 feet and jerkbaits at night in October; December means slow, deep, and patient in the warmest part of the day. Tackle: medium-light spinning rod, 6- to 10-pound line, a jig tipped with a minnow, and blade baits when the water turns cold. Limit is 6 walleye, sauger, and saugeye a day combined, 14 inches south of SR 26 and 16 inches north &mdash; confirm in the current DNR guide. The record is a tie at 14 pounds 4 ounces, Kankakee 1974 and Tippecanoe 1977, and it has stood for fifty years.</p>"""),
    dict(slug="article-ice-fishing-indiana.html",
         title="Ice Fishing in Indiana: Lakes, First Ice & Safety",
         date="December 26, 2026",
         blurb="Indiana ice fishing: first-ice watch checked December 26, 2026 (not established yet), northern lakes that freeze first, panfish and pike, and DNR safety rules — 4 inches of clear ice minimum.",
         body="""<img class="spotimg" src="ice-fishing.jpg" alt="An angler kneeling on a frozen lake, reeling a fish up through a hole in the ice" width="1200" height="800" /><p class="photocredit">Photo: Ice fishing &mdash; Government of New Brunswick, public domain, via Wikimedia Commons.</p>
<p>Indiana is not Minnesota, but the northern third of the state fishes hard water every winter. When the glacial lakes of Kosciusko, Steuben, Noble, LaGrange, Elkhart, and Marshall counties freeze over — usually late December through February — thousands of anglers head out for bluegill, crappie, yellow perch, and northern pike through the ice. It is the cheapest fishing of the year: a short rod, a handful of tiny jigs, and a hole in the ice. It is also the only fishing where a mistake can kill you, so the safety rules come first in this guide, before the lakes and the lures.</p>
<h2>First-ice watch — checked December 26, 2026</h2>
<p><strong>First ice is not established yet.</strong> Checked again December 24, 2026: the DNR fishing report table's latest entries are still dated December 11, 2026, with no ice entry for any lake, so no Indiana lake should be treated as walkable yet. The northern glacial lakes were still open water in early December (Lake Wawasee was reported at about 42&deg;F), and the DNR does not publish a statewide "ice is safe" date — it never will. In a normal year the season starts in late December, and the small, shallow northern lakes and sheltered bays freeze first, weeks ahead of the big main-lake basins. That makes early January planning season, not fishing season: the lakes to watch first are <a href="wawasee-lake.html">Lake Wawasee</a> and Tippecanoe Lake in Kosciusko County, <a href="maxinkuckee-lake.html">Lake Maxinkuckee</a> near Culver, Lake James in Steuben County, and Sylvan Lake in Noble County. When the cold settles in, the <a href="winter-fishing-indiana-2026-27.html">winter fishing hub</a> and <a href="fishing-report-indiana.html">this week's fishing report</a> carry the dated conditions.</p>
<p><strong>Planning this weekend instead?</strong> With no walkable ice reported, the DNR's December 11 table points to open water: steelhead in the St. Joseph River below Twin Branch Dam (346 through the South Bend ladder so far in December) and the Lake Michigan tributaries, whitefish and lake trout from the piers, and Monroe Lake crappie and largemouth up shallow (DNR, December 6). The dated details are in <a href="fishing-report-indiana.html">this week's fishing report</a>, with the <a href="lake-michigan-pier-fishing-indiana.html">Lake Michigan pier guide</a> and <a href="monroe-lake.html">Monroe Lake guide</a> for access. That is a plan for Saturday — not a reason to test a skim of ice.</p>
<p><strong>The DNR rules, verified December 12, 2026</strong> from the Indiana DNR's <a href="https://www.in.gov/dnr/fish-and-wildlife/fishing/ice-fishing-safely/" target="_blank" rel="noopener">ice fishing safety page</a>: no ice is safe ice — when in doubt, don't go out. Drill your own test hole near shore; it should show at least 4 inches of clear ice, the kind that looks like what comes out of your freezer. Ice thickness varies within a few feet and rots after rain, so test as you go. Indiana law limits ice fishing holes to 12 inches across, and fishing shanties must have reflectors on each side so snowmobiles don't hit them at dusk. The DNR also recommends a life jacket for warmth and safety.</p>
<p><strong>Pre-season checklist</strong> — get this ready now so the first cold snap is a fishing day, not a shopping day: a hand auger or spud bar for cutting and testing, ice picks worn around your neck, a flotation coat or life jacket, insulated boots and layers for standing still in the wind, a short ice rod with 2- to 4-pound line, and a small box of tungsten jigs to tip with maggots or wax worms from the bait shop the morning you fish. The gear section below has the site's checked picks. Never go alone, and tell someone where you are and when you expect to be back.</p>
<h2>Ice gear quick picks</h2>
<p>The four checked picks from the gear section below, up top for planning season. Links are Amazon affiliate links — a purchase through one earns the site a small commission at no extra cost to you. Prices change, so each link checks the current price.</p>
<table><thead><tr><th>Pick</th><th>Gear</th><th>Price</th></tr></thead>
<tbody><tr><td>Start here</td><td>Gainfite Tungsten Ice Fishing Jigs Kit, 21-piece</td><td><a href="https://www.amazon.com/dp/B0FLDRZZH8?tag=hoosierdiamon-20" target="_blank" rel="noopener sponsored">Check price</a></td></tr><tr><td>Ready to fish</td><td>WIDDEN Ice Fishing Rod and Reel Combo, 27-inch</td><td><a href="https://www.amazon.com/dp/B0D9H4BKQP?tag=hoosierdiamon-20" target="_blank" rel="noopener sponsored">Check price</a></td></tr><tr><td>Cut the hole</td><td>StrikeMaster Mora 2-Piece Hand Auger, 8-inch</td><td><a href="https://www.amazon.com/dp/B00030AHCS?tag=hoosierdiamon-20" target="_blank" rel="noopener sponsored">Check price</a></td></tr><tr><td>Stay warm</td><td>KEMIMOTO Insulated Ice Fishing Shelter, 2&ndash;3 person</td><td><a href="https://www.amazon.com/dp/B0H4V27NQM?tag=hoosierdiamon-20" target="_blank" rel="noopener sponsored">Check price</a></td></tr></tbody></table>
<p><strong>Safety first, and it is not negotiable.</strong> The Indiana DNR's rule is four words long: no ice is safe ice. Never trust ice you have not measured yourself. Drill a test hole near shore before you walk out — it should show at least 4 inches of clear ice, the kind that looks like what comes out of your freezer. White, opaque, snow-covered ice is far weaker than clear ice at the same thickness, and late-season ice can be honeycombed and waterlogged even at 4 inches. Ice thickness changes within a few feet: one spot can be a foot thick while another a few steps away is an inch. Test as you go with a spud bar, every 50 feet or so, and turn back if water gushes up through a test hole. Never go alone, tell someone where you are and when you expect to be back, wear a life jacket or flotation coat, and carry ice picks around your neck — they are how you pull yourself out if you go through. Indiana law limits ice fishing holes to 12 inches across, and any shanty left out must have reflectors on every side so a snowmobile does not hit it at dusk. The DNR's thickness guide: 4 inches for ice fishing, 5 inches for a snowmobile, 8 inches for a car or light truck, 10 inches for a medium truck — and most Indiana anglers never drive on the ice at all. If you do not know the thickness, do not go. The full DNR guidance is at <a href="https://www.in.gov/dnr/fish-and-wildlife/fishing/ice-fishing-safely/">in.gov/dnr ice fishing safety</a>.</p>
<p>Start with the lakes that freeze, because that is what decides the season. The northern natural lakes are the ice-fishing lakes, and the DNR's own panfish list reads like the map: <strong>Lake Wawasee</strong> in Kosciusko County, Indiana's largest natural lake at 3,410 acres, is the headliner — excellent bluegill and crappie through the ice, with our <a href="wawasee-lake.html">Wawasee guide</a> covering the access. <strong>Lake Maxinkuckee</strong> near Culver, 1,910 acres, is the consistent crappie and bluegill lake — our <a href="maxinkuckee-lake.html">Maxinkuckee guide</a> covers it. <strong>Lake James</strong> in Steuben County (1,229 acres) is a top panfish lake with a growing northern pike population. <strong>Tippecanoe Lake</strong> in Kosciusko County, one of the state's deepest natural lakes at 840 acres, holds crappie and walleye under the ice. <strong>Sylvan Lake</strong> in Noble County (669 acres) is a DNR-picked bluegill lake, with fish to 9 inches. <strong>Clear Lake</strong> in Steuben County (800 acres) is a quality-over-quantity bluegill lake — DNR surveys average 8.5 inches, with fish to 10.5. <strong>Big Long Lake</strong> in LaGrange County (365 acres) has some of the best bluegill fishing in northeastern Indiana, averaging 8 inches with some over 10. <strong>Summit Lake</strong> in Henry County (800 acres) is one of the southernmost lakes in the state to get safe ice consistently, with bluegill, redear, crappie, and yellow perch plus stocked walleye. <strong>Skinner Lake</strong> near Albion (125 acres) is the crappie specialist — black and white crappie mostly 8 to 9 inches, some to 16. <strong>Hamilton Lake</strong> in Steuben County (802 acres) is a crappie lake with big pike mixed in. <strong>J.C. Murphey Lake</strong> at Willow Slough in Newton County is the limit lake to know: a 25-fish-per-day aggregate panfish limit (bluegill, crappie, sunfish) and a 2-fish daily limit on largemouth bass over 18 inches. Southern Indiana rarely freezes safe — if you live south of Indianapolis, the drive north is the trip.</p>
<p>The fish under the ice are the same fish as the rest of the year, and they behave differently in the cold. Bluegill and crappie are the bread and butter: they school up in winter, so when you find one you usually find twenty, and a good day is a bucket of hand-sized fish. Yellow perch travel in schools too, roaming the flats. Northern pike are the trophy — a tip-up with a live shiner under the ice is the classic pike setup, and the big ones cruise the weed edges. Walleye feed under the ice as well, mostly at dawn and dusk, and Tippecanoe Lake is the walleye lake on this list. Limits are the same as open water, so confirm them in the current DNR guide before you keep a fish: crappie are 25 a day with no size limit statewide, and walleye, sauger, and saugeye count together at 6 a day. Before first ice, rig a <a href="best-rod.html">beginner spinning combo</a> for open-water panfish and check the <a href="gear.html">full Indiana gear guide</a>. Our <a href="article-crappie-indiana.html">crappie guide</a> and <a href="article-walleye-indiana.html">walleye guide</a> cover both fish in full, and the <a href="species.html">species page</a> has the site's entries side by side.</p>
<p>The tackle is small and the presentation is slow. A short ice rod, 24 to 30 inches, with a small spinning reel and 2- to 4-pound line for panfish is the standard setup; go heavier — 6- to 10-pound — if pike or walleye are on the menu. The lures are tiny: 1/32- to 1/16-ounce jigs tipped with a maggot, a wax worm, or a minnow head, fished with small lifts and long pauses — most bites come on the fall or the pause, not the lift. Jigging spoons and blade baits are the walleye tools, worked vertically in 15 to 30 feet. Tip-ups with shiners handle the pike while you jig for panfish. A hand auger cuts the hole, a skimmer keeps it clear of slush, and a spud bar tests the ice in front of you as you walk out. A flasher or small sonar is the one piece of electronics that earns its keep: it shows your jig, the fish, and the depth, so you stop fishing empty water. Dress for standing still in the wind — insulated boots, layers, gloves you can fish in, hand warmers — and a pop-up shelter turns a cold day into a comfortable one. Our <a href="article-winter-fishing-indiana.html">winter fishing guide</a> covers the season around the ice, for the days the lakes have not frozen yet.</p>
<p>December is early ice, and early ice deserves respect. The first safe ice of the season is usually on the small, shallow northern lakes — the bays and coves freeze first, the main lake last. Fish the early ice close to shore, in 6 to 10 feet, where the panfish stage over the weeds. As winter deepens, the fish slide deeper and the whole lake opens up; mid-winter is when the deep basins and the drop-offs produce. Late February is when the ice starts to rot from below even while it still looks solid on top — that is when the DNR's rule matters most, because 4 inches of rotten ice is not 4 inches of ice. Check local bait shops and the DNR's ice safety page for current conditions before every trip, and never trust last week's ice.</p>
<p><strong>Gear for the ice.</strong> Everything the tackle section above describes is on Amazon, and the links below are the site's affiliate links — a purchase through one earns the site a small commission at no extra cost to you. Live bait is the exception: maggots, wax worms, and shiners come from a local bait shop, not Amazon — buy those the morning you fish. Prices change, so each link goes to the listing to check the current price.</p>
<ul>
<li><strong>Gainfite Tungsten Ice Fishing Jigs Kit, 21-piece</strong> — the jig box for panfish and walleye: tungsten teardrop jigs in 3.2 to 6 mm, glow-in-the-dark, with a two-sided waterproof box. Tip them with a maggot or a wax worm. <a href="https://www.amazon.com/dp/B0FLDRZZH8?tag=hoosierdiamon-20" rel="noopener sponsored">Check price on Amazon &rarr;</a></li>
<li><strong>WIDDEN Ice Fishing Rod and Reel Combo, 27-inch, medium-light</strong> — a ready-to-fish combo: 27-inch rod with a solid fiberglass tip, reel and line included, EVA and cork handle. The panfish-to-walleye size the article recommends. <a href="https://www.amazon.com/dp/B0D9H4BKQP?tag=hoosierdiamon-20" rel="noopener sponsored">Check price on Amazon &rarr;</a></li>
<li><strong>StrikeMaster Mora 2-Piece Hand Auger, 8-inch</strong> — the hand auger for cutting holes: two-piece so it breaks down for the sled, sharp Mora blades. Eight inches is the hole size for panfish and walleye. <a href="https://www.amazon.com/dp/B00030AHCS?tag=hoosierdiamon-20" rel="noopener sponsored">Check price on Amazon &rarr;</a></li>
<li><strong>KEMIMOTO Insulated Ice Fishing Shelter, 2&ndash;3 person</strong> — the pop-up shelter for cold days: insulated double-layer 300D Oxford fabric, 71 by 71 inches and 79 inches tall, with 8 stakes and 4 ropes. Pops open, packs into its carry bag. <a href="https://www.amazon.com/dp/B0H4V27NQM?tag=hoosierdiamon-20" rel="noopener sponsored">Check price on Amazon &rarr;</a></li>
</ul>
<p><strong>The short version:</strong> northern Indiana freezes late December through February, and the glacial lakes are the ice-fishing lakes — Wawasee, Maxinkuckee, Lake James, Tippecanoe Lake, Sylvan, Clear Lake, Big Long, Summit, Skinner, and Hamilton, with J.C. Murphey's special 25-fish panfish limit worth knowing. Safety comes first and it is not negotiable: no ice is safe ice, 4 inches of clear ice minimum, test as you walk out, never go alone, wear a flotation coat, carry ice picks. Fish tiny jigs tipped with maggots for bluegill and crappie, spoons and blade baits for walleye, tip-ups with shiners for pike. Limits match open water — crappie 25 a day, walleye 6 a day combined — confirm in the current DNR guide. December is early ice: fish the bays and coves close to shore, and check conditions before every trip.</p>"""),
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
# LAKES/RIVERS/STAYS/EATS data above). No new claims, no new prices, no new
# restaurants. Photos are the site's existing Wikimedia Commons images.
def monroe_lake_body():
    stays = stay_block("Monroe Lake", STAY_TOWNS["Monroe Lake"], STAYS["Monroe Lake"])
    eats = eat_block("Monroe Lake", EATS["Monroe Lake"])
    prose = """<img class="spotimg" src="monroe-lake-hero.jpg" width="1200" height="465" alt="Aerial view of Monroe Lake, Indiana's largest inland lake" /><p class="photocredit">Photo: Aerial of Monroe Lake, Oct 2019 &mdash; Doc Searls, CC BY 2.0, via Wikimedia Commons.</p>
<h2>At a glance</h2>
<p><strong>Where:</strong> Monroe &amp; Brown counties, about 10 miles southeast of Bloomington. <strong>Size:</strong> 10,750 acres, up to about 59 feet deep &mdash; Indiana's largest inland lake. <strong>Species:</strong> crappie (black &amp; white), largemouth, spotted and smallmouth bass, bluegill, channel &amp; flathead catfish, walleye and hybrid striped bass &mdash; the last two stocked every year.</p>
<h2>Boat ramps</h2>
<p>There are 9 public ramps around the lake. The named ones: Paynetown, Fairfax, Cutright and Allens Creek state recreation areas, Hardin Ridge (Hoosier National Forest), Pine Grove and Moore's Creek. Launch fees: $7 per vehicle at Paynetown and Fairfax, $5 at Hardin Ridge, the others free. There is no outboard restriction on Monroe, but the upper basin above the Salt Creek Causeway is idle-speed only, the shoreline areas and branches are idle, and only the main lower basin is open cruising speed.</p>
<h2>Shore fishing</h2>
<p>The Paynetown causeway is the spring crappie hotspot &mdash; when the crappie move shallow, the bank angler can keep up with the boat. The dam area is good for catfish and occasionally walleye. Crooked Creek Ramp and Cutright SRA round out the bank options.</p>
<h2>What bites when</h2>
<p><strong>Spring:</strong> crappie at the Paynetown causeway and in shallow brush; largemouth bass around the spawn. <strong>Summer:</strong> catfish on summer nights, bluegill around docks and weed edges, bass early and late in the day. <strong>Fall:</strong> bass feed hard as the water cools; walleye and hybrid striped bass are the deeper-water targets. <strong>Winter:</strong> crappie suspend deep over structure. Limits: 5 black bass a day combined, 14-inch minimum on lakes; crappie 25 a day, no size limit; catfish 10 a day combined on lakes. Always confirm the current limits in the DNR Fishing Regulation Guide before you fish.</p>
<h2>Boat vs bank</h2>
<p>Monroe is a big-water lake and a boat opens most of it &mdash; but the Paynetown causeway in spring is one of the few places in Indiana where the bank is genuinely as good as the boat. If you are coming without a boat, fish the causeway in spring, the dam area for catfish, and the SRA shorelines.</p>
<p>Choosing between Indiana's two biggest reservoirs? Our <a href="monroe-vs-patoka-lake.html">Monroe vs Patoka head-to-head</a> compares them side by side &mdash; ramps, fees, species, and which lake fits your trip.</p>
<p class="golinks">Gear for this water: <a href="best-rod.html">Best Rod</a> &middot; <a href="best-reel.html">Best Reel</a> &middot; <a href="tackle.html">Tackle Kit</a> &middot; <a href="best-fishing-line.html">Best Line</a> &middot; <a href="fish-finders.html">Fish Finders</a> &middot; <a href="waders.html">Waders</a> &middot; <a href="best-tackle-box.html">Best Tackle Box</a></p>
""" + eats + stays + """
<p class="meta">Source: <a href="https://www.in.gov/dnr/fish-and-wildlife/files/fmp/fw-MonroeLake_Monroe_ST_2022.pdf" target="_blank" rel="noopener">Indiana DNR Monroe Lake fish survey (2022)</a>. Back to <a href="lakes.html">all Indiana lakes</a> &middot; <a href="species.html">fish species &amp; limits</a> &middot; <a href="fishing-tournaments-indiana.html">2027 tournaments calendar</a>.</p>"""
    return prose_page("Where to fish", "Monroe Lake fishing guide",
                      "Indiana's largest inland lake &mdash; 10,750 acres of crappie, bass, catfish, walleye and hybrid stripers southeast of Bloomington, with 9 ramps and the state's best spring bank fishing at the Paynetown causeway.",
                      prose)

def patoka_lake_body():
    stays = stay_block("Patoka Lake", STAY_TOWNS["Patoka Lake"], STAYS["Patoka Lake"])
    eats = eat_block("Patoka Lake", EATS["Patoka Lake"])
    prose = """<img class="spotimg" src="patoka-lake.jpg" width="1200" height="800" alt="Patoka Lake, Indiana's second-largest reservoir" /><p class="photocredit">Photo: Patoka Lake &mdash; Sarah Ewart, CC BY-SA 3.0, via Wikimedia Commons.</p>
<h2>At a glance</h2>
<p><strong>Where:</strong> Crawford, Dubois &amp; Orange counties, near French Lick and Jasper. <strong>Size:</strong> 8,800 acres &mdash; Indiana's second-largest reservoir. <strong>Species:</strong> largemouth &amp; spotted bass, crappie, bluegill, channel &amp; flathead catfish; walleye, hybrid striped bass and striped bass stocked every year; the occasional muskie.</p>
<h2>Boat ramps</h2>
<p>There are 10 concrete ramps plus 1 unimproved ramp. The named ones: Newton-Stewart (the main ramp, with a marina), Walls, Lick Fork, South Lick Fork, Jackson Creek and Fisherman Camp. Launch fee: $7 per vehicle at Newton-Stewart. A state lake permit is required here &mdash; $25 a year for a motorized boat, $5 for non-motorized. There is no outboard restriction.</p>
<h2>Shore fishing</h2>
<p>Shore access is limited &mdash; the DNR records one shore site, and bank access is at the state recreation areas. The marina area fishes well for crappie in spring. Patoka is mostly a boat lake; come with a boat if you can, and fish the SRA banks if you can't.</p>
<h2>What bites when</h2>
<p><strong>Spring:</strong> crappie in shallow cover and around the marina; largemouth bass around the spawn. <strong>Summer:</strong> catfish on summer nights, bluegill around cover, bass early and late. <strong>Fall:</strong> bass feed hard; walleye and hybrid stripers are the deeper targets. The lake-specific rule that matters here: <strong>15-inch minimum on largemouth bass</strong> &mdash; tighter than the statewide 14-inch lake minimum. Crappie 25 a day, no size limit; catfish 10 a day combined on lakes. Always confirm the current limits in the DNR Fishing Regulation Guide before you fish.</p>
<h2>Boat vs bank</h2>
<p>Bring a boat. Patoka's 8,800 acres and limited bank access mean the boat angler fishes the whole lake and the bank angler fishes the SRA edges. A kayak or small jon boat with a trolling motor is enough for the coves and creek arms.</p>
<p>Choosing between Indiana's two biggest reservoirs? Our <a href="monroe-vs-patoka-lake.html">Monroe vs Patoka head-to-head</a> compares them side by side &mdash; ramps, fees, species, and which lake fits your trip.</p>
<p class="golinks">Gear for this water: <a href="best-rod.html">Best Rod</a> &middot; <a href="best-reel.html">Best Reel</a> &middot; <a href="tackle.html">Tackle Kit</a> &middot; <a href="best-fishing-line.html">Best Line</a> &middot; <a href="fish-finders.html">Fish Finders</a> &middot; <a href="best-tackle-box.html">Best Tackle Box</a></p>
""" + eats + stays + """
<p class="meta">Source: <a href="https://www.in.gov/dnr/fish-and-wildlife/files/fmp/fw-Patoka_Lake_2019-Dubois-2024-ST-OSR-Angler-1.pdf" target="_blank" rel="noopener">Indiana DNR Patoka Lake fish survey</a>. Back to <a href="lakes.html">all Indiana lakes</a> &middot; <a href="species.html">fish species &amp; limits</a> &middot; <a href="fishing-tournaments-indiana.html">2027 tournaments calendar</a>.</p>"""
    return prose_page("Where to fish", "Patoka Lake fishing guide",
                      "Indiana's second-largest reservoir &mdash; 8,800 acres near French Lick, with bass, crappie, catfish, stocked walleye and hybrid stripers, and a lake-specific 15-inch minimum on largemouth bass.",
                      prose)

def monroe_vs_patoka_body():
    prose = """<img class="spotimg" src="monroe-lake-hero.jpg" width="1200" height="465" alt="Aerial view of Monroe Lake, Indiana's largest inland lake" /><p class="photocredit">Photo: Aerial of Monroe Lake, Oct 2019 &mdash; Doc Searls, CC BY 2.0, via Wikimedia Commons.</p>
<p>Every southern Indiana angler has stood in the driveway on a Saturday morning and made the same choice. Bloomington and French Lick are about 55 miles apart &mdash; roughly an hour and a quarter by road &mdash; and between them sit the two biggest reservoirs in the state. Monroe Lake is the largest inland lake in Indiana. Patoka Lake is the second-largest reservoir. Both are Army Corps lakes with DNR-run recreation, both are stocked with walleye and hybrid striped bass, and both will humble you if you fish them wrong. The difference is in the details: one is built for variety and bank access, the other for quality bass and crappie from a boat.</p>
<p><strong>The short verdict:</strong> Monroe if you want variety &mdash; three bass species, the state-record smallmouth, and bank fishing that actually works. Patoka if you want quality largemouth under its 15-inch rule and crappie from a boat. Neither is the wrong answer; they reward different trips.</p>
<h2>Head to head</h2>
<table class="costs">
<thead><tr><th></th><th>Monroe Lake</th><th>Patoka Lake</th></tr></thead>
<tbody>
<tr><td><strong>Size</strong></td><td>10,750 acres &mdash; Indiana's largest inland lake</td><td>8,800 acres &mdash; Indiana's second-largest reservoir</td></tr>
<tr><td><strong>Where</strong></td><td>Monroe &amp; Brown counties, about 10 miles southeast of Bloomington</td><td>Crawford, Dubois &amp; Orange counties, near French Lick and Jasper</td></tr>
<tr><td><strong>Max depth</strong></td><td>59 feet</td><td>52 feet</td></tr>
<tr><td><strong>Species</strong></td><td>Crappie (black &amp; white), largemouth, spotted &amp; smallmouth bass, bluegill, channel &amp; flathead catfish; walleye &amp; hybrid striped bass stocked annually</td><td>Largemouth &amp; spotted bass, crappie, bluegill, channel &amp; flathead catfish; walleye &amp; hybrid striped bass stocked annually, striped bass stocked too; occasional muskie</td></tr>
<tr><td><strong>Boat ramps</strong></td><td>9 launch ramps (DNR)</td><td>10 concrete ramps + 1 unimproved (DNR)</td></tr>
<tr><td><strong>Fees</strong></td><td>$7/vehicle at Paynetown &amp; Fairfax, $5 at Hardin Ridge, other ramps free; DNR lake permit $25 motorized / $5 non-motorized</td><td>$7/vehicle at Newton-Stewart; DNR lake permit $25 motorized / $5 non-motorized</td></tr>
<tr><td><strong>Shore fishing</strong></td><td>Paynetown causeway (spring crappie hotspot), dam area, fishing piers, SRA banks</td><td>Limited &mdash; SRA banks and the marina area in spring; mostly a boat lake</td></tr>
<tr><td><strong>Bass rule</strong></td><td>Statewide: 5/day combined, 14-inch minimum</td><td>15-inch largemouth minimum (lake-specific), 5/day combined</td></tr>
<tr><td><strong>Record fish</strong></td><td>State-record smallmouth bass, 8 lb 3.6 oz (2024)</td><td>&mdash;</td></tr>
<tr><td><strong>Best months</strong></td><td>Spring crappie at the causeway; fall bass, walleye &amp; hybrids</td><td>Spring crappie &amp; bass spawn; fall bass feed</td></tr>
<tr><td><strong>Bait &amp; tackle</strong></td><td>The Fishin' Shedd, SR 446 at the Paynetown entrance</td><td>Patoka Lake Marina (Birdseye); Jeff's Bait &amp; Guns (Jasper)</td></tr>
</tbody>
</table>
<h2>Which lake for which angler</h2>
<p><strong>Families: Monroe.</strong> The Paynetown causeway gives bank anglers a real shot at spring crappie, there are fishing piers and two swimming beaches, and Bloomington is minutes away for food and beds. Patoka's shore access is limited, so a family without a boat runs out of places to stand. Start with the <a href="monroe-lake.html">Monroe Lake guide</a>.</p>
<p><strong>Bass anglers: Patoka for largemouth quality, Monroe for variety.</strong> Patoka's 15-inch minimum is a quality rule &mdash; it protects largemouth to a bigger size than the statewide 14-inch lake minimum, and the DNR lists largemouth among Patoka's best fishing. Monroe counters with three bass species and the state-record smallmouth, 8 lb 3.6 oz, caught there in March 2024. One big largemouth: <a href="patoka-lake.html">Patoka</a>. Whatever's biting: <a href="monroe-lake.html">Monroe</a>.</p>
<p><strong>Crappie anglers: Patoka from a boat, Monroe from the bank.</strong> Both lakes hold black and white crappie. Patoka's flooded brush and creek arms are built for boat crappie in spring, staging outside the spawning bays before they move shallow. Monroe's Paynetown causeway is the rare bank spot that fishes as well as a boat when crappie move shallow in spring.</p>
<p><strong>Kayaks: Monroe.</strong> Everything east of the SR 446 causeway is idle-speed by rule (312 IAC 5-10-8), which makes the whole upper basin quiet water for paddling. Patoka's creek arms fish well from a kayak too, but the main lake is open water with full-size boat traffic and no outboard restriction.</p>
<img class="spotimg" src="patoka-lake.jpg" width="1200" height="800" alt="Patoka Lake, Indiana — calm water with a heron standing in the shallows" /><p class="photocredit">Photo: Patoka Lake, Indiana &mdash; Sarah Ewart, CC BY-SA 3.0, via Wikimedia Commons.</p>
<h2>The honest drawbacks</h2>
<p><strong>Monroe's catch:</strong> it's big water. 10,750 acres is a lot of lake to learn, wind builds waves on the main basin, summer weekends are busy, and the idle-speed east end is a long slow run if you launch at the dam side.</p>
<p><strong>Patoka's catch:</strong> shore access is limited &mdash; without a boat you're fishing the SRA edges while the best water sits offshore. And the 15-inch rule that grows quality bass also means releasing fish that would be keepers almost anywhere else in Indiana.</p>
<p class="meta">Staying overnight? Optional places to stay are near the bottom of the <a href="monroe-lake.html#stays">Monroe guide</a> and <a href="patoka-lake.html#stays">Patoka guide</a>, after the fishing content.</p>
<p class="golinks">Dig deeper: <a href="monroe-lake.html">Monroe Lake guide</a> &middot; <a href="patoka-lake.html">Patoka Lake guide</a> &middot; <a href="lakes.html">All 12 Indiana lakes</a> &middot; <a href="best-fishing-lakes-indiana.html">Best lakes, ranked</a> &middot; <a href="fishing-report-indiana.html">This week's fishing report</a> &middot; <a href="fishing-tournaments-indiana.html">2027 tournaments calendar</a></p>
<p class="meta">Sources: <a href="https://www.in.gov/dnr/fish-and-wildlife/files/fmp/fw-MonroeLake_Monroe_ST_2022.pdf" target="_blank" rel="noopener">Indiana DNR Monroe Lake fish survey (2022)</a>; Indiana DNR Monroe Lake and Patoka Lake property pages; Indiana DNR Patoka Lake crappie supplemental; 312 IAC 5-10-8 (Monroe idle-speed zones); Indiana DNR record fish list. Checked December 11, 2026. Confirm fees and limits in the current DNR Fishing Regulation Guide before you fish.</p>"""
    return prose_page("Where to fish", "Monroe Lake vs Patoka Lake: which Indiana lake should you fish?",
                      "Indiana's two biggest reservoirs, head to head &mdash; Monroe Lake (10,750 acres) vs Patoka Lake (8,800 acres): ramps, fees, species, shore access, and which one fits your Saturday.",
                      prose)

def brookville_lake_body():
    stays = stay_block("Brookville Lake", STAY_TOWNS["Brookville Lake"], STAYS["Brookville Lake"])
    eats = eat_block("Brookville Lake", EATS["Brookville Lake"])
    prose = """<img class="spotimg" src="brookville-lake-dam.jpg" alt="Brookville Lake Dam from the east overlook" /><p class="photocredit">Photo: Brookville Lake Dam from the east overlook &mdash; Wilson44691, public domain, via Wikimedia Commons.</p>
<h2>At a glance</h2>
<p><strong>Where:</strong> Franklin &amp; Union counties, near Brookville. <strong>Size:</strong> 5,260 acres, up to 82 feet deep. <strong>Species:</strong> walleye (the premier fishery here), white bass, largemouth &amp; smallmouth bass, channel catfish, white crappie; muskie and striped bass stocked every year &mdash; muskie since 1974, with past state records over 30 lb.</p>
<h2>Boat ramps</h2>
<p>Around 10 public ramps, including the Mounds and Quakertown state recreation areas and Garr Hill. (The DNR survey counts 10; the property page says 9 &mdash; plan on around 10.) Dunlapsville Road near Quakertown SRA is closed for INDOT work through the 2026 season, so check the route before you haul a boat that way. There is no outboard restriction.</p>
<h2>Shore fishing</h2>
<p>Shore fishing at the state recreation areas, and the tailwater below the dam is a noted trout fishery &mdash; rainbow trout and trophy brown trout. The brown trout rule as reported in the current guide: 18-inch minimum, at most 1 brown in the 5-fish trout bag &mdash; verify it in the current DNR guide before you fish the tailwater.</p>
<h2>What bites when</h2>
<p><strong>Spring:</strong> walleye April&ndash;May, the best window of the year; white bass runs; crappie in shallow cover. <strong>Summer:</strong> catfish at night, bass early and late, white bass schooling on shad. <strong>Fall:</strong> the trophy window &mdash; muskie feed hardest in fall, walleye feed again September&ndash;October, and bass feed up before winter. Walleye limit: 6 a day combined walleye/sauger/saugeye, 14-inch minimum south of SR 26. Muskie: 1 a day, 36-inch minimum. Always confirm the current limits in the DNR Fishing Regulation Guide before you fish.</p>
<h2>Boat vs bank</h2>
<p>A boat is the way to fish the walleye water &mdash; the fish hold on drop-offs and structure a cast can't reach. The bank angler's best play is the SRA shorelines in spring and the dam tailwater for trout, which is a wading and bank fishery.</p>
<p class="golinks">Gear for this water: <a href="best-rod.html">Best Rod</a> &middot; <a href="best-reel.html">Best Reel</a> &middot; <a href="tackle.html">Tackle Kit</a> &middot; <a href="best-fishing-line.html">Best Line</a> &middot; <a href="fish-finders.html">Fish Finders</a> &middot; <a href="waders.html">Waders</a> &middot; <a href="best-tackle-box.html">Best Tackle Box</a></p>
""" + eats + stays + """
<p class="meta">Source: <a href="https://www.in.gov/dnr/fish-and-wildlife/files/fmp/fw-Brookville_Lake_2022-Franklin-ST-2024-OSR-Angler-25.pdf" target="_blank" rel="noopener">Indiana DNR Brookville Lake fish survey</a>. Back to <a href="lakes.html">all Indiana lakes</a> &middot; <a href="species.html">fish species &amp; limits</a> &middot; <a href="fishing-tournaments-indiana.html">2027 tournaments calendar</a>.</p>"""
    return prose_page("Where to fish", "Brookville Lake fishing guide",
                      "Indiana's premier walleye lake &mdash; 5,260 acres near Brookville, with stocked muskie since 1974, white bass, and a trout fishery in the tailwater below the dam.",
                      prose)

def wawasee_lake_body():
    stays = stay_block("Lake Wawasee", STAY_TOWNS["Lake Wawasee"], STAYS["Lake Wawasee"])
    eats = eat_block("Lake Wawasee", EATS["Lake Wawasee"])
    prose = """<img class="spotimg" src="lake-wawasee.jpg" alt="Lake Wawasee public access area, southern tip" /><p class="photocredit">Photo: Lake Wawasee public access area, southern tip &mdash; Chris Light, CC BY-SA 4.0, via Wikimedia Commons.</p>
<h2>At a glance</h2>
<p><strong>Where:</strong> Kosciusko County, near Syracuse and North Webster. <strong>Size:</strong> 3,410 acres, up to 70 feet deep &mdash; Indiana's largest natural lake. <strong>Species:</strong> largemouth bass, northern pike, bluegill, redear sunfish and yellow perch are the DNR's best-fishing picks; black crappie and smallmouth bass are in the survey sample too. Walleye and muskie were not in the 2022 survey sample, so don't count on them here.</p>
<h2>Boat ramps</h2>
<p>One DNR public access ramp &mdash; 9822 N Turkey Creek Rd, Syracuse &mdash; and no launch fee. No special restrictions, no outboard restriction, and no state lake permit required. The DNR's June 2022 survey found a thermocline at 25 feet and aquatic plants growing down to 21 feet &mdash; chara, starry stonewort and coontail dominate &mdash; so much of the lake fishes like a weed flat with a deep basin in the middle.</p>
<h2>Shore fishing</h2>
<p>Shore fishing is limited &mdash; most of Wawasee's shoreline is private homes and docks. The public access site is the bank angler's main option. This is a boat lake first: a boat, kayak or canoe opens the weed edges, bays and docks that hold the fish.</p>
<h2>What bites when</h2>
<p><strong>Spring:</strong> northern pike in the shallow bays, largemouth bass pre-spawn and on beds around the weed edges, bluegill on beds late in the season. The 2022 bass survey found plenty of bass around 14 inches, with bigger fish present in good numbers. <strong>Summer:</strong> the classic Wawasee pattern &mdash; frogs and buzzbaits over weed mats on July mornings, a wacky-rigged Senko along the weedlines when the topwater bite fades; bluegill around docks and weed edges, pike sliding deeper as the water warms. <strong>Fall:</strong> bass and pike feed hard as the water cools; fish the weed edges and points. <strong>Winter:</strong> bluegill and yellow perch under the ice when the lake freezes &mdash; check local ice reports before you go out. Limits: 5 black bass a day combined, 14-inch minimum on lakes; northern pike 3 a day, 24-inch minimum, at most one 30 inches or longer; crappie 25 a day, no size limit; bluegill no statewide bag limit. Always confirm the current limits in the DNR Fishing Regulation Guide before you fish.</p>
<h2>Boat vs bank</h2>
<p>Bring a boat if you can &mdash; Wawasee's fish live on weed edges, in bays and around docks a cast from shore can't reach. Without one, fish the public access site thoroughly and pick the weed edge closest to it. A kayak or canoe is enough to work the shallow bays where the pike and bass live in spring.</p>
<p class="golinks">Gear for this water: <a href="best-rod.html">Best Rod</a> &middot; <a href="best-reel.html">Best Reel</a> &middot; <a href="tackle.html">Tackle Kit</a> &middot; <a href="best-fishing-line.html">Best Line</a> &middot; <a href="fish-finders.html">Fish Finders</a> &middot; <a href="waders.html">Waders</a> &middot; <a href="best-tackle-box.html">Best Tackle Box</a></p>
""" + eats + stays + """
<p class="meta">Source: <a href="https://www.in.gov/dnr/fish-and-wildlife/files/fmp/fw-LakeWawasee_Kosciusko_ST_2022.pdf" target="_blank" rel="noopener">Indiana DNR Lake Wawasee fish survey (2022)</a>. Back to <a href="lakes.html">all Indiana lakes</a> &middot; <a href="species.html">fish species &amp; limits</a> &middot; <a href="fishing-tournaments-indiana.html">2027 tournaments calendar</a>.</p>"""
    return prose_page("Where to fish", "Lake Wawasee fishing guide",
                      "Indiana's largest natural lake &mdash; 3,410 acres near Syracuse, with largemouth bass, northern pike, bluegill, redear and yellow perch, one free public ramp, and weed-flat fishing all summer.",
                      prose)

def wabash_river_body():
    stays = stay_block("the Wabash River", "Wabash", [
        ("Charley Creek Inn", "Historic inn in Wabash",
         "Charley Creek Inn, Wabash", None,
         "Historic inn in downtown Wabash, on the river."),
        ("Hampton Inn Wabash", "Hotel in Wabash",
         "Hampton Inn Wabash, Wabash", None,
         "Hotel in Wabash, on the upper river near the smallmouth riffles."),
        ("Holiday Inn Express Wabash", "Hotel in Wabash",
         "Holiday Inn Express Wabash, Wabash", None,
         "Hotel in Wabash."),
    ])
    prose = """<img class="spotimg" src="wabash-river.jpg" alt="Wabash River in Indiana" /><p class="photocredit">Photo: Wabash River, Indiana &mdash; Ken Lund, CC BY-SA 2.0, via Wikimedia Commons.</p>
<h2>At a glance</h2>
<p><strong>Where:</strong> Lafayette to Terre Haute and beyond &mdash; Indiana's big catfish river. <strong>Species:</strong> channel &amp; flathead catfish, smallmouth bass, white bass, walleye, sauger and freshwater drum.</p>
<h2>Access points</h2>
<p><strong>Davis Ferry Park, Lafayette</strong> &mdash; the most popular bank spot on the river. A deep hole below the I-65 bridge holds trophy flatheads. <strong>Granville Bridge ramp, West Lafayette</strong> &mdash; the main boat launch on the upper river. <strong>Fairbanks Park, downtown Terre Haute</strong> &mdash; ramp and riverfront trail. <strong>Prophetstown State Park</strong> &mdash; at the Tippecanoe confluence. <strong>Wabash River Conservation Area</strong> (Parke, Vermillion and Vigo counties) &mdash; river access and parking lots; electric motors only on that property. <strong>Roush Lake, Huntington</strong> &mdash; an impounded reach of the river.</p>
<h2>What bites when</h2>
<p><strong>Spring:</strong> walleye and sauger, the river's best spring game. <strong>Summer:</strong> night fishing for trophy flatheads &mdash; the Wabash is where Indiana's biggest flatheads live, and summer nights are when they feed. <strong>Fall:</strong> smallmouth in the rocky riffles of the upper river, Lafayette to Wabash. Limits on rivers: catfish have no daily limit with a 13-inch minimum, and the trophy rule applies &mdash; at most 1 flathead 35 inches or longer, 1 blue 35 or longer, 1 channel 28 or longer. Always confirm the current limits in the DNR Fishing Regulation Guide before you fish.</p>
<h2>Boat vs bank</h2>
<p>The Wabash is a big river and a boat opens most of it, but Davis Ferry Park is the exception that proves the rule &mdash; a deep hole a cast from the bank, holding fish a boat angler would work hard to find. The upper river's rocky riffles hold smallmouth; the lower river is catfish water. Check river levels before you go &mdash; the Wabash rises and falls fast after rain.</p>
<p class="golinks">Gear for this water: <a href="best-rod.html">Best Rod</a> &middot; <a href="best-reel.html">Best Reel</a> &middot; <a href="tackle.html">Tackle Kit</a> &middot; <a href="best-fishing-line.html">Best Line</a> &middot; <a href="best-tackle-box.html">Best Tackle Box</a></p>
""" + stays + """
<p class="meta">Source: <a href="https://secure.in.gov/dnr/fish-and-wildlife/properties/wabash-river-conservation-area" target="_blank" rel="noopener">Indiana DNR Wabash River Conservation Area</a>. Back to <a href="rivers.html">all Indiana rivers &amp; creeks</a> &middot; <a href="species.html">fish species &amp; limits</a>.</p>"""
    return prose_page("Where to fish", "Wabash River fishing guide",
                      "Indiana's big catfish river &mdash; trophy flatheads at Davis Ferry Park, spring walleye and sauger, and smallmouth in the rocky riffles of the upper river.",
                      prose)

def tippecanoe_river_body():
    eats = eat_line(EATS["Tippecanoe River"])
    stays = stay_block("the Tippecanoe River", "Lafayette", [
        ("Drury Inn & Suites Lafayette", "Hotel in Lafayette",
         "Drury Inn & Suites Lafayette, Lafayette", None,
         "Top-rated hotel in Lafayette, near the lower river at Delphi and Battle Ground."),
        ("Monticello Inn", "Hotel in Monticello",
         "Monticello Inn, Monticello", None,
         "Hotel in Monticello, near the Oakdale Dam tailwater."),
    ])
    prose = """<img class="spotimg" src="tippecanoe-river.jpg" alt="Tippecanoe River through Norway, Indiana" /><p class="photocredit">Photo: Tippecanoe River through Norway, Indiana &mdash; Chris Light, CC BY-SA 4.0, via Wikimedia Commons.</p>
<h2>At a glance</h2>
<p><strong>Where:</strong> Winamac to Lafayette, about 182 miles &mdash; Indiana's premier smallmouth river. <strong>Species:</strong> smallmouth bass, walleye, white bass, channel catfish and rock bass. The Oakdale and Norway dams create Lake Freeman and Lake Shafer.</p>
<h2>Access points</h2>
<p><strong>Tippecanoe River State Park, Winamac</strong> &mdash; the classic upstream access. <strong>Oakdale Dam tailwater, below Monticello</strong> &mdash; the best smallmouth and walleye water on the river. <strong>Norway Dam tailrace</strong> &mdash; walleye water. <strong>Battle Ground</strong>, <strong>Prophetstown State Park</strong> (at the Wabash confluence), <strong>Heron Bay</strong> and the <strong>Delphi</strong> area round out the public access.</p>
<h2>What bites when</h2>
<p><strong>September and October are peak smallmouth</strong> &mdash; the best two months on Indiana's best smallmouth river. <strong>Spring:</strong> walleye at the dams. <strong>Summer:</strong> smallmouth in the riffles and runs, white bass, channel catfish. Smallmouth limit: 5 black bass a day combined, and on rivers the 12&ndash;15 inch slot is protected &mdash; no 12&ndash;15 inch fish kept, at most 2 over 15 inches. Always confirm the current limits in the DNR Fishing Regulation Guide before you fish.</p>
<h2>Watch the water</h2>
<p>Water levels below the Oakdale and Norway dams can change rapidly with releases &mdash; check the flows before you wade, and get out of the tailwater if the water starts rising. The river is mostly a wading and small-boat river; the dams are the danger, not the current.</p>
<p class="golinks">Gear for this water: <a href="best-rod.html">Best Rod</a> &middot; <a href="best-reel.html">Best Reel</a> &middot; <a href="tackle.html">Tackle Kit</a> &middot; <a href="best-fishing-line.html">Best Line</a> &middot; <a href="waders.html">Waders</a> &middot; <a href="best-tackle-box.html">Best Tackle Box</a></p>
""" + eats + stays + """
<p class="meta">Source: Indiana DNR and river guides &mdash; see <a href="rivers.html">Indiana rivers &amp; creeks</a>. Back to <a href="rivers.html">all Indiana rivers &amp; creeks</a> &middot; <a href="species.html">fish species &amp; limits</a>.</p>"""
    return prose_page("Where to fish", "Tippecanoe River fishing guide",
                      "Indiana's premier smallmouth river &mdash; 182 miles from Winamac to Lafayette, with the best smallmouth and walleye water in the Oakdale Dam tailwater and a September&ndash;October peak.",
                      prose)

def maxinkuckee_lake_body():
    stays = stay_block("Lake Maxinkuckee", STAY_TOWNS["Lake Maxinkuckee"], STAYS["Lake Maxinkuckee"])
    prose = """<img class="spotimg" src="lake-maxinkuckee.jpg" alt="Lake Maxinkuckee public access site" /><p class="photocredit">Photo: Lake Maxinkuckee public access site &mdash; Chris Light, CC BY-SA 4.0, via Wikimedia Commons.</p>
<h2>At a glance</h2>
<p><strong>Where:</strong> Marshall County, near Culver &mdash; the town sits on the northwest shore, Culver Academies on the northeast shore. <strong>Size:</strong> 1,910 acres, up to 86 feet deep &mdash; Indiana's second-largest natural lake (Wawasee is the largest). <strong>Species:</strong> walleye, largemouth &amp; smallmouth bass, bluegill, crappie, yellow perch and rock bass. A clear-water lake &mdash; the DNR's 2020 survey measured 12 feet of August water clarity &mdash; so fish it in low light.</p>
<h2>Boat ramps</h2>
<p>One DNR public access ramp &mdash; the Tri-County Fish &amp; Wildlife Area ramp on the southwest shore: concrete, with a fishing pier, courtesy dock and restrooms, and no launch fee. Parking is limited to the roadside area, so arrive early on summer weekends. No state lake permit is required here &mdash; Maxinkuckee is a natural lake, not a state-managed reservoir.</p>
<h2>Shore fishing</h2>
<p>The fishing pier at the ramp is the bank angler's main spot, and Culver Park on the north shore gives more bank access. Most of the rest of the shoreline is private homes and the academy grounds, so the pier and the park are the places to fish without a boat.</p>
<h2>What bites when</h2>
<p><strong>Spring:</strong> walleye move shallow to spawn &mdash; the DNR's April 2019 trap-net survey caught 405 walleyes, up from 110 in 2012, with most fish 14&ndash;16 inches and 46 percent of legal length; smallmouth and largemouth bass around the spawn, and rock bass &mdash; the 2019 survey found &ldquo;a ton of stud rock bass over 12 inches.&rdquo; <strong>Summer:</strong> clear water and bright sun push fish deep or into the weeds &mdash; fish early and late, on light line. Bluegill and yellow perch around the weed edges. <strong>Fall:</strong> the walleye stocking goes in &mdash; 18,540 fingerlings in 2026, averaging 6.2 inches, per the DNR stocking dashboard &mdash; and bass and walleye feed up as the water cools. <strong>Winter:</strong> ice fishing happens here in cold winters &mdash; never walk on ice you haven't checked, and check local ice reports first. Limits: walleye 6 a day combined walleye/sauger/saugeye, 16-inch minimum north of SR 26 (Marshall County is north of it); black bass 5 a day combined, 14-inch minimum on lakes; crappie 25 a day, no size limit. Always confirm the current limits in the DNR Fishing Regulation Guide before you fish.</p>
<h2>Boat vs bank</h2>
<p>A boat opens the deep, clear middle of the lake where the walleye live most of the year &mdash; but the pier and Culver Park keep the bank angler in the game, especially in spring when the walleye come shallow. A kayak or canoe is enough to work the weed edges and shallow bays.</p>
<p class="golinks">Gear for this water: <a href="best-rod.html">Best Rod</a> &middot; <a href="best-reel.html">Best Reel</a> &middot; <a href="tackle.html">Tackle Kit</a> &middot; <a href="best-fishing-line.html">Best Line</a> &middot; <a href="fish-finders.html">Fish Finders</a> &middot; <a href="waders.html">Waders</a> &middot; <a href="best-tackle-box.html">Best Tackle Box</a></p>
""" + stays + """
<p class="meta">Sources: <a href="https://lakemax.org/wp-content/uploads/2020/06/2007-Indiana-DNR-Fish-Management-Report.pdf" target="_blank" rel="noopener">Indiana DNR Lake Maxinkuckee Fish Management Report (2007)</a> &middot; DNR fish stocking dashboard, 2026 walleye stocking. Back to <a href="lakes.html">all Indiana lakes</a> &middot; <a href="species.html">fish species &amp; limits</a>.</p>"""
    return prose_page("Where to fish", "Lake Maxinkuckee fishing guide",
                      "Indiana's second-largest natural lake &mdash; 1,910 acres near Culver, up to 86 feet deep, with a growing walleye fishery, smallmouth and largemouth bass, and one free public ramp.",
                      prose)

def geist_reservoir_body():
    stays = stay_block("Geist Reservoir", STAY_TOWNS["Geist Reservoir"], STAYS["Geist Reservoir"])
    eats = eat_block("Geist Reservoir", EATS["Geist Reservoir"])
    prose = """<img class="spotimg" src="geist-reservoir.jpg" alt="Aerial view of Geist Reservoir and Fishers, Indiana" /><p class="photocredit">Photo: Aerial of Geist Reservoir and Fishers &mdash; Carol M. Highsmith, public domain, via Wikimedia Commons.</p>
<h2>At a glance</h2>
<p><strong>Where:</strong> Hamilton, Marion &amp; Hancock counties, on the northeast side of Indianapolis at Fishers. <strong>Size:</strong> 1,890 acres, up to about 38 feet deep &mdash; a water-supply reservoir on Fall Creek, owned by Citizens Energy Group. <strong>Species:</strong> largemouth bass (the draw here), crappie, bluegill, redear, channel catfish (20-pound-plus fish are caught regularly), white bass; smallmouth bass, walleye and flathead catfish turn up too. Bass tournaments run almost every summer weekend.</p>
<h2>Boat ramps</h2>
<p><strong>Geist Marina</strong> (11695 Fall Creek Rd, Indianapolis) &mdash; the full-service marina and the main motorized launch, with pontoon rentals, fuel and slips; the marina does not publish a launch price, so none is listed here. <strong>Fall Creek Rd ramp</strong>, at the north end &mdash; a public ramp with parking, giving access to the upper lake and the Mud Creek arm, prime crappie and white bass water. <strong>Geist Waterfront Park</strong> (10811 Olio Rd, Fishers) &mdash; the only public parcel on the lake, 70 acres, opened in 2023; its launch is non-motorized only (kayaks, canoes, paddle boards), open dawn to dusk. Beach-season parking is free for Fishers residents; non-residents pay $25 per vehicle during peak hours (1&ndash;6 p.m. Saturdays and Sundays, plus Memorial Day, Independence Day and Labor Day in 2026).</p>
<h2>Shore fishing</h2>
<p>The 96th Street causeway riprap is the best bank spot on the lake, and the dam area fishes well too. The Fall Creek Trail at the dam (public parking near 10053 Fall Creek Rd) gives bank access along the wellfield. Most of the rest of the shoreline is private homes and docks.</p>
<h2>What bites when</h2>
<p><strong>Spring:</strong> crappie around the bridges and brush piles; largemouth bass pre-spawn and on beds. <strong>Summer:</strong> the dock pattern &mdash; Geist has hundreds of private docks, the number-one bass habitat on the lake. Skip a weightless Senko or a small jig as far back under the darkest part of a dock as you can. Fish early: Geist is one of the busiest recreational boating lakes in Indiana, and the no-wake zones near the causeways, bridges and dam are the calm water. <strong>Fall:</strong> bass feed up as the water cools; crappie school on the brush. Limits: Geist is not on the state's special bass-lake list, so the statewide lake rule applies &mdash; 5 black bass a day combined, 14-inch minimum; crappie 25 a day, no size limit; catfish 10 a day combined on lakes. Always confirm the current limits in the DNR Fishing Regulation Guide before you fish.</p>
<h2>Boat vs bank</h2>
<p>A boat &mdash; or a kayak launched at Waterfront Park &mdash; opens the docks, coves and points where Geist's bass live. Without one, fish the 96th Street causeway and the dam area, and pick the calm water early in the day before the pleasure boats get going.</p>
<p><strong>Motor rules:</strong> open horsepower, with idle-speed (no-wake) zones per 312 IAC 5-9-2: east of the Olio Rd causeway, south of the Fall Creek Rd bridge, Devil's Elbow, the Indianapolis Sailing Club harbor, Cocktail Cove, and within 300 feet of the dam spillway.</p>
<p class="golinks">Gear for this water: <a href="best-rod.html">Best Rod</a> &middot; <a href="best-reel.html">Best Reel</a> &middot; <a href="tackle.html">Tackle Kit</a> &middot; <a href="best-fishing-line.html">Best Line</a> &middot; <a href="fish-finders.html">Fish Finders</a> &middot; <a href="waders.html">Waders</a> &middot; <a href="best-tackle-box.html">Best Tackle Box</a></p>
""" + eats + stays + """
<p class="meta">Sources: <a href="https://www.in.gov/nrc/files/Item_8_NRC_July_2024.pdf" target="_blank" rel="noopener">Indiana Natural Resources Commission, July 2024 (312 IAC motor rules)</a> &middot; <a href="https://www.indianafishing.guide/guides/geist-reservoir-fishing-guide/" target="_blank" rel="noopener">Geist Reservoir fishing guide</a>. Back to <a href="lakes.html">all Indiana lakes</a> &middot; <a href="species.html">fish species &amp; limits</a>.</p>"""
    return prose_page("Where to fish", "Geist Reservoir fishing guide",
                      "Indianapolis's metro bass lake &mdash; 1,890 acres at Fishers, with dock bass, tournament weekends, crappie around the bridges, and catfish over 20 pounds.",
                      prose)

def morse_reservoir_body():
    eats = eat_block("Morse Reservoir", EATS["Morse Reservoir"])
    prose = """<img class="spotimg" src="morse-reservoir.jpg" alt="Boats on Morse Reservoir near Cicero, Indiana" /><p class="photocredit">Photo: Morse Reservoir near Cicero &mdash; Stickman42, CC BY-SA 4.0, via Wikimedia Commons.</p>
<h2>At a glance</h2>
<p><strong>Where:</strong> Hamilton County, near Cicero and Noblesville, about 20 miles north of Indianapolis. <strong>Size:</strong> 1,500 acres with about 35 miles of shoreline &mdash; a Citizens Energy water-supply reservoir. <strong>Species:</strong> largemouth and smallmouth bass, crappie, bluegill, channel and flathead catfish, hybrid stripers, walleye and white bass. It is the big multi-species option on the north side of Indianapolis: more kinds of fish than Geist, with a real bank-fishing spot at the dam.</p>
<h2>Boat ramps</h2>
<p>Launch at <strong>Morse Lake Marina</strong> (3-lane concrete ramp, fee), <strong>Red Bridge Park</strong>, or <strong>Carrigan Rd</strong>. <strong>Morse Park &amp; Beach</strong> is carry-in only &mdash; kayaks and canoes, free &mdash; and doubles as the main shore-fishing access. The marina does not publish its launch fee here, so none is listed; check at the ramp before you back down.</p>
<h2>Shore fishing</h2>
<p>Fish <strong>Morse Park &amp; Beach near the dam</strong> &mdash; that is the bank spot on Morse. Most of the rest of the shoreline is private homes and docks, so bank anglers should start at the park rather than walking the shore looking for a gap.</p>
<h2>Motor rules</h2>
<p>Open horsepower, with idle-speed zones north of 236th St, at Carrigan Rd and Little Chicago Rd, in the upper arms, and within 300 feet of the spillway. Those idle zones are also the calm water to fish early, before the pleasure boats get going on a summer weekend.</p>
<h2>Boat vs bank</h2>
<p>A boat opens the coves, docks and upper arms where the bass and crappie live, and the open water where hybrid stripers and white bass school. Without one, the dam-area bank at Morse Park &amp; Beach is a genuine option &mdash; catfish and panfish water you can reach with a bucket and a folding chair. Always confirm size and bag limits in the current Indiana DNR Fishing Regulation Guide before you fish.</p>
<p class="golinks">Gear for this water: <a href="best-rod.html">Best Rod</a> &middot; <a href="best-reel.html">Best Reel</a> &middot; <a href="tackle.html">Tackle Kit</a> &middot; <a href="best-fishing-line.html">Best Line</a> &middot; <a href="fish-finders.html">Fish Finders</a></p>
""" + eats + """
<p class="meta">Sources: <a href="https://www.indianafishing.guide/lakes/morse-reservoir/" target="_blank" rel="noopener">Morse Reservoir lake details</a>. Back to <a href="lakes.html">all Indiana lakes</a> &middot; <a href="species.html">fish species &amp; limits</a>.</p>"""
    return prose_page("Where to fish", "Morse Reservoir fishing guide",
                      "A big multi-species reservoir 20 miles north of Indianapolis &mdash; 1,500 acres near Cicero and Noblesville, bass, crappie, catfish and hybrid stripers, with bank fishing at Morse Park &amp; Beach by the dam.",
                      prose)

def eagle_creek_reservoir_body():
    stays = stay_block("Eagle Creek Reservoir", STAY_TOWNS["Eagle Creek Reservoir"], STAYS["Eagle Creek Reservoir"])
    eats = eat_block("Eagle Creek Reservoir", EATS["Eagle Creek Reservoir"])
    prose = """<img class="spotimg" src="eagle-creek-reservoir.jpg" alt="Aerial view of Eagle Creek Reservoir, Indianapolis" /><p class="photocredit">Photo: Aerial of Eagle Creek Reservoir &mdash; ComplexRational, CC BY-SA 4.0, via Wikimedia Commons.</p>
<h2>At a glance</h2>
<p><strong>Where:</strong> Marion County, Indianapolis &mdash; the reservoir inside Eagle Creek Park, one of the largest city-owned parks in the country. <strong>Size:</strong> 1,350 acres, up to 45 feet deep, about four miles long. <strong>Species:</strong> white crappie (the draw here), channel catfish and largemouth bass are the DNR survey's best fishing; bluegill, white bass and stocked walleye round it out. Muskie were stocked starting in 2013, but poor success suspended further muskie stockings, per the DNR's 2019 survey. The lake's fish community is dominated by gizzard shad, bluegill and white crappie, and the thermocline sits around 20 feet.</p>
<h2>Boat ramps</h2>
<p><strong>42nd Street boat ramp</strong> (on Dandy Trail, south of the 56th Street gatehouse) &mdash; the trailer launch for the reservoir, with a $5 daily launch fee or a $20 annual pass. <strong>Motor limit: 10 horsepower</strong> &mdash; boats must be 8 to 26 feet, and big boats run on a trolling motor or a small kicker. That limit is what keeps the lake quiet: no ski boats, just sailboats, rowing shells and anglers. <strong>Car-top launch:</strong> kayaks and canoes can launch from the old boat ramp at the back of the Earth Discovery Center parking lot &mdash; portage down the ramp, no vehicles &mdash; with a $3 car-top boat launch fee at the gate in addition to the park's vehicle entry fee. The <strong>Marina Bait House</strong> sells live bait, artificial lures and tackle, and rents boats.</p>
<h2>Shore fishing</h2>
<p>The fishing pier is the bank angler's main spot, and there is extensive bank access all through Eagle Creek Park &mdash; riprap banks, downed trees and docks to work. <strong>Lilly Lake</strong>, inside the park, allows bank fishing and is stocked with largemouth bass, carp, channel catfish and crappie, with bluegill and other panfish the most common catch. The Waterfowl (Bird) Sanctuary allows minor fishing along the bank from the parking lot, with largemouth bass, bluegill, crappie, carp and catfish.</p>
<h2>What bites when</h2>
<p><strong>Spring:</strong> the white crappie spawn &mdash; Eagle Creek is one of the best white crappie lakes in the state, with most fish in the 10&ndash;12 inch range &mdash; and largemouth bass pre-spawn and on beds. The DNR stocked 81,104 walleye fingerlings here in 2019; walleye are stocked when surplus fish are available. <strong>Summer:</strong> bass on the docks, riprap and downed timber &mdash; a Texas-rigged weightless worm with a bump retrieve, and hard jerkbaits at the points. Fish early: the lake is four miles long and often windswept, and a 10-horsepower limit makes covering water slow. <strong>Fall:</strong> crappie school on the brush and bass feed up as the water cools. Limits: black bass 5 a day combined, 14-inch minimum on lakes; crappie 25 a day, no size limit; channel catfish 10 a day combined on lakes; walleye 6 a day combined walleye/sauger/saugeye, 14-inch minimum south of SR 26 (Marion County is south of it). Always confirm the current limits in the DNR Fishing Regulation Guide before you fish.</p>
<h2>Boat vs bank</h2>
<p>A boat opens the points, coves and docks &mdash; but the 10-horsepower limit means a bass boat fishes on its trolling motor, and the trip up the lake is slow. The bank angler is not giving up much here: the pier, the riprap and the miles of park shoreline put crappie, catfish and bass within casting range, and a kayak launched at the Earth Discovery Center covers the shallow arms a trailer boat can't reach quickly.</p>
<p class="golinks">Gear for this water: <a href="best-rod.html">Best Rod</a> &middot; <a href="best-reel.html">Best Reel</a> &middot; <a href="tackle.html">Tackle Kit</a> &middot; <a href="best-fishing-line.html">Best Line</a> &middot; <a href="fish-finders.html">Fish Finders</a> &middot; <a href="waders.html">Waders</a> &middot; <a href="best-tackle-box.html">Best Tackle Box</a></p>
""" + eats + stays + """
<h2>Plan your trip</h2>
<p>Before you go: check the <a href="https://www.in.gov/dnr/fish-and-wildlife/fishing/indiana-fishing-reports" target="_blank" rel="noopener">Indiana DNR fishing reports</a> for the latest conditions, look up the lake on the <a href="https://www.in.gov/dnr/fish-and-wildlife/fishing/lake-depth-maps" target="_blank" rel="noopener">DNR depth-map archive</a>, and confirm size and bag limits in the current <a href="https://www.in.gov/dnr/fish-and-wildlife/fishing" target="_blank" rel="noopener">DNR fishing guide</a>. Licenses ($23 resident annual, $60 nonresident) are sold at <a href="https://gooutdoorsin.com/" target="_blank" rel="noopener">gooutdoorsin.com</a>, and stocking history is in the <a href="https://www.in.gov/dnr/fish-and-wildlife/fishing/indiana-fish-stocking" target="_blank" rel="noopener">DNR stocking database</a>.</p>
<p class="meta">Checked Dec 3, 2026. DNR links were live on that date; reports and stocking change through the season.</p>
<p class="meta">Sources: <a href="https://www.in.gov/dnr/fish-and-wildlife/files/fmp/fw-Eagle_Creek_Reservoir_2019-Marion-2025-OSR-Angler-3.pdf" target="_blank" rel="noopener">Indiana DNR Eagle Creek Reservoir 2019 Status &amp; Trends Survey</a> &middot; <a href="https://eaglecreekpark.org/fishing/" target="_blank" rel="noopener">Eagle Creek Park &mdash; Fishing</a>. Back to <a href="lakes.html">all Indiana lakes</a> &middot; <a href="species.html">fish species &amp; limits</a>.</p>"""
    return prose_page("Where to fish", "Eagle Creek Reservoir fishing guide",
                      "Indianapolis's quiet crappie lake &mdash; 1,350 acres in Eagle Creek Park, with a 10-horsepower limit, a fishing pier, white crappie to 12 inches, and channel catfish and bass.",
                      prose)

def white_river_body():
    eats = eat_block("White River", EATS["White River, West Fork"])
    stays = stay_block("the White River", "Indianapolis", [
        ("Clarion Inn & Suites Northwest", "Hotel in Indianapolis",
         "Clarion Inn Northwest, Indianapolis", "https://vrbo.com/affiliate/TOFNCCQ",
         "Hotel on the northwest side, near the West Fork at Eagle Creek."),
        ("Fairfield by Marriott Inn & Suites Indianapolis Fishers", "Hotel in Fishers",
         "Fairfield Inn Fishers, Fishers", "https://vrbo.com/affiliate/0MkkVcw",
         "Hotel in Fishers, near the West Fork at Noblesville."),
        ("Hampton Inn & Suites Indianapolis-Fishers", "Hotel in Fishers",
         "Hampton Inn Fishers, Fishers", None,
         "Hotel in Fishers, minutes from the West Fork."),
    ])
    prose = """<img class="spotimg" src="white-river.jpg" alt="White River West Fork in Indianapolis" /><p class="photocredit">Photo: White River West Fork in Indianapolis &mdash; IndyTaylor, CC BY-SA 4.0, via Wikimedia Commons.</p>
<h2>At a glance</h2>
<p><strong>Where:</strong> the West Fork runs Muncie, Anderson, Noblesville, Indianapolis, Martinsville and Spencer; the East Fork runs Columbus, Brownstown, Bedford and Shoals; the two meet near Shoals and flow on as the White River. <strong>Length:</strong> 362 miles of river in all. <strong>Species:</strong> smallmouth bass (the main draw), channel &amp; flathead catfish, white bass, rock bass, walleye in the tailwaters and freshwater drum; the East Fork adds spotted bass, longnose gar and sauger.</p>
<h2>Access points &mdash; West Fork</h2>
<p><strong>Potter's Bridge Park canoe launch, Noblesville</strong> (19401 Allisonville Rd) and <strong>Riverwood Canoe Landing</strong> (20814 Riverwood Ave); the <strong>SR 19 boat ramp</strong> south of Forest Park; <strong>Hazel Landing Park, Carmel</strong> (10601 Hazel Dell Pkwy); <strong>Broad Ripple Park boat ramp</strong> (1550 Broad Ripple Ave) and the <strong>Indianapolis Art Center canoe launch</strong> (820 E 67th St); <strong>Ravenswood Overlook</strong>; the <strong>Riverside Park boat ramp</strong>; <strong>White River State Park</strong> shoreline downtown; <strong>Southwestway Park</strong>; <strong>Martinsville to Spencer</strong> &mdash; the prime smallmouth water, with access at Gosport; the <strong>Spencer Public Fishing Site</strong> (SR 43/46, with a launch ramp); and ramps at <strong>Burnett Landing, Elnora, Henderson Bridge, Spencer and Worthington</strong>.</p>
<h2>Access points &mdash; East Fork</h2>
<p><strong>Columbus</strong>, where the Driftwood and Flatrock rivers meet to form the East Fork; <strong>Brownstown</strong> and <strong>Medora</strong>; the <strong>Bedford riverfront</strong>; the <strong>Williams Dam Public Fishing Area</strong> southwest of Bedford in Lawrence County &mdash; 37 acres with a fishing platform and two boat ramps, free public access, and one of the best stretches in the whole White River system; and <strong>Shoals</strong>, where the forks meet.</p>
<h2>What bites when</h2>
<p><strong>Spring:</strong> smallmouth as the water warms; white bass spawning runs; walleye in the tailwaters. <strong>Summer:</strong> smallmouth on crayfish patterns and topwater, and summer nights for flatheads &mdash; on the lower East Fork, 20-pound-plus flatheads are routine and 40-pound-plus fish are caught every season. The West Fork is typically wadeable June to October. <strong>Fall:</strong> the smallmouth feed-up, and Williams Dam is at its best. <strong>Winter:</strong> smallmouth in their wintering pools, fished slowly; walleye and sauger below the dams. Limits on rivers: black bass 5 a day combined, with the 12&ndash;15 inch slot protected &mdash; no 12&ndash;15 inch fish kept, at most 2 over 15 inches; catfish have no daily limit on rivers, with a 13-inch minimum and the trophy rule (at most 1 flathead 35 inches or longer, 1 blue 35 or longer, 1 channel 28 or longer). Always confirm the current limits in the DNR Fishing Regulation Guide before you fish.</p>
<h2>Watch the water</h2>
<p>The White River rises and falls fast after rain &mdash; check flows before you wade, and get out if the water starts coming up. Fish consumption advisories are in effect for parts of the Marion County stretch &mdash; check the current DNR advisory before keeping fish there.</p>
<h2>Boat vs bank</h2>
<p>The West Fork through Indianapolis is Indiana's most accessible smallmouth river &mdash; bank access at nearly every bridge crossing and miles of greenway, so you can catch smallmouth on a lunch break. A kayak or canoe opens the Martinsville&ndash;Spencer float, and a boat opens the lower East Fork, which is big catfish water.</p>
<p class="golinks">Gear for this water: <a href="best-rod.html">Best Rod</a> &middot; <a href="best-reel.html">Best Reel</a> &middot; <a href="tackle.html">Tackle Kit</a> &middot; <a href="best-fishing-line.html">Best Line</a> &middot; <a href="waders.html">Waders</a> &middot; <a href="best-tackle-box.html">Best Tackle Box</a></p>
""" + eats + stays + """
<p class="meta">Sources: <a href="https://www.indianafishing.guide/lakes/white-river/" target="_blank" rel="noopener">White River fishing guide</a> &middot; <a href="https://events.in.gov/event/dnr_williams_dam_campground_to_close" target="_blank" rel="noopener">Indiana DNR Williams Dam Public Fishing Area</a>. Back to <a href="rivers.html">all Indiana rivers &amp; creeks</a> &middot; <a href="species.html">fish species &amp; limits</a>.</p>"""
    return prose_page("Where to fish", "White River fishing guide",
                      "Indiana's central river &mdash; 362 miles of smallmouth water through Indianapolis, with the Williams Dam stretch on the East Fork and trophy flatheads on summer nights.",
                      prose)

def st_joseph_river_body():
    eats = eat_block("St. Joseph River", EATS["St. Joseph River"])
    prose = """<img class="spotimg" src="st-joseph-river.jpg" alt="St. Joseph River at Mishawaka, Indiana" /><p class="photocredit">Photo: St. Joseph River at Mishawaka, with the river flowing from Osceola &mdash; Tysto, public domain, via Wikimedia Commons.</p>
<h2>At a glance</h2>
<p><strong>Where:</strong> the St. Joseph River through South Bend and Mishawaka, St. Joseph County &mdash; a Lake Michigan tributary and Indiana's steelhead river. <strong>Species:</strong> steelhead, Chinook &amp; coho salmon, smallmouth bass (the main warm-water draw), walleye, northern pike, muskie, channel catfish, rock bass and white bass. Fish ladders open the lower 63 miles to migrating fish, and the DNR counts fish on camera at the South Bend fish ladder.</p>
<h2>Access points</h2>
<p><strong>East Race Waterway, downtown South Bend</strong> &mdash; a man-made whitewater channel paralleling the river through downtown, and one of the most concentrated salmon and steelhead fisheries in Indiana in fall and spring. Public sidewalks run along the whole channel; fish from the rocks. The dam at the south end concentrates fish &mdash; show up at first light during the October&ndash;November Chinook run. <strong>Twin Branch Dam, Mishawaka</strong> &mdash; the upstream barrier for migrating salmon and steelhead, so fish stack up below it. Bank access from the Mishawaka Riverwalk and the Central Park Boat Launch; parking is free at Central Park. <strong>Riverside Trail (Mishawaka/Granger)</strong> &mdash; walking access to runs and pools for smallmouth, walleye, channel catfish, rock bass and white bass. <strong>Riverside Park, Mishawaka</strong> &mdash; direct river access with bank fishing that is reliable for smallmouth year-round. <strong>St. Patrick's County Park</strong> &mdash; public shoreline north of South Bend on the upper reach. <strong>Leeper Park, South Bend</strong> &mdash; a popular bank-fishing spot. <strong>Central Park (South Bend) boat launch</strong> &mdash; put in for the roughly 9.5-mile float to the Northwest South Bend take-out.</p>
<h2>What bites when</h2>
<p><strong>Fall:</strong> Chinook salmon late September&ndash;November, coho October&ndash;December; steelhead push in from October with peaks in November and again March&ndash;April. <strong>Winter &amp; spring:</strong> steelhead nearly year-round &mdash; Skamania summer-run steelhead July 1&ndash;March 31 and Michigan-strain winter-run October 15&ndash;April 15. <strong>Summer:</strong> smallmouth May&ndash;September on streamers, poppers and crawdad imitations; walleye below Twin Branch Dam year-round, white bass schools in summer, pike and muskie on big streamers. Limits that matter here: trout &amp; salmon aggregate 5 a day, at most 3 lake trout, 14-inch minimum, and a trout/salmon stamp ($11) is required. Walleye: 6 a day combined walleye/sauger/saugeye, 16-inch minimum north of SR 26. Black bass: 5 a day combined, with the 12&ndash;15 inch slot protected on rivers. Always confirm the current limits in the DNR Fishing Regulation Guide before you fish.</p>
<h2>Rules &amp; the state line</h2>
<p>The St. Joseph crosses Indiana and Michigan &mdash; Indiana stops at the state line near Niles, MI, and a Michigan license does not cover Indiana water. An Indiana license is required for any Indiana water if you are 18 or older. In the special-regulation tributary stretches: single hook or single artificial lure only; no spears, gigs, gaffs, bowfishing or snag hooks; fish must be hooked in the mouth. Most tributaries run through private property &mdash; get the landowner's permission before you fish from a private bank. Some bridges and riverwalk areas are posted against fishing; follow the signage.</p>
<h2>Boat vs bank</h2>
<p>This is a big, dam-regulated river and mostly a boat river &mdash; mid-river wading is generally unsafe because of the depth and flow, so wade only the shoreline margins and shallow inside bends. The bank angler's best water is the East Race, the parks and the Riverwalk, all within a short walk of parking. Heavy rain pushes the river out of shape fast &mdash; wait for flows to settle before you go, and check the USGS gauge at South Bend.</p>
<p class="golinks">Gear for this water: <a href="best-rod.html">Best Rod</a> &middot; <a href="best-reel.html">Best Reel</a> &middot; <a href="tackle.html">Tackle Kit</a> &middot; <a href="best-fishing-line.html">Best Line</a> &middot; <a href="waders.html">Waders</a> &middot; <a href="best-tackle-box.html">Best Tackle Box</a></p>
""" + eats + """
<p class="meta">Sources: <a href="https://www.indianafishing.guide/guides/best-fishing-spots-near-south-bend/" target="_blank" rel="noopener">Best fishing spots near South Bend</a> &middot; <a href="https://www.castandtie.com/rivers/st-joseph-river-indiana/" target="_blank" rel="noopener">St. Joseph River fly fishing guide</a>. Back to <a href="rivers.html">all Indiana rivers &amp; creeks</a> &middot; <a href="species.html">fish species &amp; limits</a>.</p>"""
    return prose_page("Where to fish", "St. Joseph River fishing guide",
                      "Indiana's Lake Michigan steelhead river &mdash; salmon and steelhead runs through downtown South Bend and Mishawaka, plus one of the state's best smallmouth fisheries the rest of the year.",
                      prose)

def maumee_river_body():
    eats = eat_block("Maumee River", EATS["Maumee River"])
    prose = """<h2>At a glance</h2>
<p><strong>Where:</strong> the Maumee River from downtown Fort Wayne &mdash; where the St. Joseph and St. Marys meet &mdash; northeast about 24 miles to the Ohio line, on its way to Lake Erie. <strong>Species:</strong> walleye (the draw), sauger, smallmouth bass, channel and flathead catfish, white bass and freshwater drum. The river is shallow and wadeable in summer, and the spring walleye run is the best in Indiana.</p>
<h2>Access points</h2>
<p><strong>Hosey Dam (Maumee River Dam), below Anthony Blvd</strong> &mdash; the hottest walleye spot in the state. DNR electrofishing below the dam found almost one walleye per minute, and DNR biologist Jed Pearson is quoted describing catch rates far above what biologists consider successful, with anglers regularly taking 20&ndash;30 walleye in a short session. Bank access is limited &mdash; steep banks near the Anthony Boulevard bridge &mdash; so plan it, don't wing it. <strong>North River Road parks</strong> &mdash; several free park lots along North River Road east of Fort Wayne, with bank access and the Maumee Pathway running alongside the river. <strong>Boat ramp, about 5 miles down River Road</strong> &mdash; the nearest public ramp; launch here and motor upstream toward the dam. <strong>New Haven</strong> &mdash; access on the east end of the Indiana stretch, near the Ohio line.</p>
<h2>What bites when</h2>
<p><strong>Spring (March&ndash;April):</strong> the walleye run peaks as fish move upriver from Ohio to the dam &mdash; jig-and-twister combos in bright colors, blade baits in cold water. This is the run the river is known for; expect company at Hosey Dam on a March weekend. <strong>Summer:</strong> the river runs low and clear and is wadeable in stretches &mdash; smallmouth on soft plastics on jigheads, white bass on spinnerbaits, channel cats on summer nights. <strong>Fall (September&ndash;October):</strong> the fall walleye feed is a second, less-crowded season below the dam, with jigs tipped with minnows the standard. Limits that matter here: walleye 6 a day combined walleye/sauger/saugeye, 16-inch minimum north of SR 26. Black bass: 5 a day combined, with the 12&ndash;15 inch slot protected on rivers. Always confirm the current limits in the DNR Fishing Regulation Guide before you fish.</p>
<h2>Rules &amp; the state line</h2>
<p>The Maumee crosses into Ohio at New Haven &mdash; an Indiana license does not cover Ohio water, and Ohio requires a license at 16 and older, so if you fish downstream of the state line you need an Ohio license. An Indiana license is required for any Indiana water if you are 18 or older. The well-known fall walleye fishing downstream is mostly Ohio water; in Indiana, keep to the Fort Wayne/Hosey Dam stretch. Watch flows after rain &mdash; the river rises fast and the dam tailwater is no place to wade when it's up.</p>
<h2>Boat vs bank</h2>
<p>Most Maumee fishing in Indiana is bank fishing &mdash; the parks along North River Road, the Pathway, and the dam. The boat option is the ramp about five miles down River Road, motoring upstream. Wading is a summer game: the river is shallow enough in places to wade when flows are low, but the dam tailwater and the steep-bank stretches are not wading water. Bring waders for the bank &mdash; the banks are muddy after rain and the best casting spots are rarely the dry ones.</p>
<p class="golinks">Gear for this water: <a href="best-rod.html">Best Rod</a> &middot; <a href="best-reel.html">Best Reel</a> &middot; <a href="tackle.html">Tackle Kit</a> &middot; <a href="best-fishing-line.html">Best Line</a> &middot; <a href="waders.html">Waders</a> &middot; <a href="best-tackle-box.html">Best Tackle Box</a></p>
""" + eats + """
<p class="meta">Sources: <a href="https://www.indianafishing.guide/guides/best-fishing-spots-near-fort-wayne/" target="_blank" rel="noopener">Best fishing spots near Fort Wayne</a> &middot; <a href="https://www.visitfortwayne.com/blog/stories/post/fishing-fort-waynes-rivers/" target="_blank" rel="noopener">Guide to fishing in Fort Wayne</a>. Back to <a href="rivers.html">all Indiana rivers &amp; creeks</a> &middot; <a href="species.html">fish species &amp; limits</a>.</p>"""
    return prose_page("Where to fish", "Maumee River fishing guide",
                      "Indiana's best spring walleye run &mdash; the Maumee from Fort Wayne to the Ohio line, with Hosey Dam below Anthony Blvd, sauger, smallmouth and white bass on the 24-mile Indiana stretch.",
                      prose)

RENTALS_FAQ = [
    ("Do I need a fishing license if I fish from a rental kayak?",
     "Yes. Indiana requires a fishing license at 18 or older on any water, rental boat included. Resident annual $23, nonresident $60, 1-day $10/$15. See the first-trip page for the full list."),
    ("Do the liveries provide life jackets and paddles?",
     "Yes — the river liveries on this page include paddles and life jackets with every rental, and the lake rentals include safety gear too. Bring your own rod, tackle and license."),
    ("Can I fish from a rental canoe or kayak?",
     "Yes, on most trips. Ray's Canoes & Kayaks on the Tippecanoe and Pathfinder Outfitters around Bloomington both run fishing-friendly trips, and Pathfinder rents fishing kayaks. Ask the outfitter before you book — a few tube floats do not allow fishing."),
]

def canoe_kayak_rentals_body():
    prose = """<h2>Two kinds of rental</h2>
<p><strong>River liveries</strong> run shuttle trips: you check in at the livery, they drive you (and the boat) upriver, and you paddle back to your car. That is the easy way to fish a river you have never floated — no second car, no shuttle to arrange. <strong>Lake rentals</strong> are by the hour at a marina or park: paddle out, fish the weed edges and docks, and come back to the same dock. Both kinds include paddles and life jackets; you bring the rod, the tackle and the license.</p>
<p>Most of these outfits run roughly April through October and close or cut hours in winter, so a December visit means planning for spring. Rates change season to season — the outfitter's own site is the price, not this page. And river trips depend on water levels: a livery will close the river when it is too high, so check conditions before you drive.</p>
<h2>River liveries &mdash; shuttle trips</h2>
<div class="staycard"><h4>Morgan's Canoe Livery &mdash; Brookville</h4><p>Whitewater River. Canoes, single and double kayaks, rafts and tubes. The 7-mile canoe and kayak trip runs about three to five hours; reservations are required and weekends book up. Campground and cabins on site.</p><p><a href="https://www.morganscanoe.com/" target="_blank" rel="noopener">morganscanoe.com &rarr;</a></p></div>
<div class="staycard"><h4>Cave Country Canoes &mdash; Milltown</h4><p>Blue River. Canoes, sit-in and sit-on-top single kayaks, tandem kayaks. Half-day trip is 7 miles (about three to five hours); full-day is 14 miles. A bus shuttles you to the put-in and the trip ends back at the livery; paddles and life vests included. Mostly Class I water — the easiest rapids — so it is a good first river float. Campground on site.</p><p><a href="https://www.cavecountrycanoes.com/" target="_blank" rel="noopener">cavecountrycanoes.com &rarr;</a></p></div>
<div class="staycard"><h4>White River Canoe Company &mdash; Noblesville</h4><p>West Fork White River. Canoes, single and tandem kayaks, tubes. Shuttle upriver, paddle back to the livery. The popular Rusty Oar trip is 6 miles, about two to three hours; a longer 10-mile Campground trip and a full-day Lafayette Trace trip run too.</p><p><a href="https://whiterivercanoe.com/" target="_blank" rel="noopener">whiterivercanoe.com &rarr;</a></p></div>
<div class="staycard"><h4>Canoe Country &mdash; Daleville</h4><p>West Fork White River. Canoes, kayaks (including tandem) and tubes, with a shuttle upstream and the trip ending back at the outfitter. Routes from 2 miles to 10+ miles, or rent for the day. Primitive camping available by arrangement.</p><p><a href="http://www.canoeindiana.com/" target="_blank" rel="noopener">canoeindiana.com &rarr;</a></p></div>
<div class="staycard"><h4>Wildcat Canoe and Kayak Too &mdash; Lafayette</h4><p>Wildcat Creek (North Fork). Kayaks $25 and canoes $50 for a 2-hour trip, departures at 10am, noon, 2pm and 4pm, April through October; transportation, paddles and life jackets included. They will also shuttle your own boat upstream for $15.</p><p><a href="https://www.wildcatcanoeandkayaktoo.com/" target="_blank" rel="noopener">wildcatcanoeandkayaktoo.com &rarr;</a></p></div>
<div class="staycard"><h4>Ray's Canoes &amp; Kayaks &mdash; Delphi</h4><p>Tippecanoe River. One-person kayaks and 2–4 person canoes. Short trip is 4.8 miles (two to three hours); long trip is 10.5 miles (five to six hours), with a bus shuttle upriver. Fishing is allowed from canoes and kayaks (not from tubes), and they will transport your own boat.</p><p><a href="https://www.raysriver.com/" target="_blank" rel="noopener">raysriver.com &rarr;</a></p></div>
<div class="staycard"><h4>Fort Wayne Outfitters &amp; Bike Depot &mdash; Fort Wayne</h4><p>St. Marys, St. Joseph and Maumee rivers. Kayaks, canoes and paddleboards, with 2-hour, half-day and full-day rentals, May through October. Downtown shop at 1004 Cass St by Promenade Park, plus a second location on Cedar Creek at Leo-Cedarville.</p><p><a href="https://fwoutfitters.com/" target="_blank" rel="noopener">fwoutfitters.com &rarr;</a></p></div>
<div class="staycard"><h4>Pathfinder Outfitters &mdash; Bloomington</h4><p>Lake Monroe and the Salt Creek backwaters, Patoka Lake, White River and more. Guided and self-guided kayak trips on sit-on-top kayaks, including fishing kayaks; half-day trips from $60 for a solo kayak. They also run shuttles for paddlers with their own kayaks and canoes. This is a guided-trip outfit, not a walk-up rental — trips meet at public launches, so call ahead.</p><p><a href="https://www.pathfinderoutfitters.com/" target="_blank" rel="noopener">pathfinderoutfitters.com &rarr;</a></p></div>
<h2>Lake rentals &mdash; by the hour</h2>
<div class="staycard"><h4>Eagle Creek Outfitters &mdash; Indianapolis</h4><p>Eagle Creek Reservoir. Single, double and pedal kayaks, canoes, stand-up paddleboards and paddle boats, rented by the hour at the Marina inside Eagle Creek Park, April through October. Guided sunset paddles run Tuesday evenings June through September; all safety gear provided.</p><p><a href="https://wheelfunrentals.com/in/indianapolis/eagle-creek-outfitters/rentals" target="_blank" rel="noopener">Eagle Creek Outfitters rentals &rarr;</a></p></div>
<div class="staycard"><h4>Wheel Fun Rentals, Geist Waterfront Park &mdash; Fishers</h4><p>Geist Reservoir. Kayaks and stand-up paddleboards by the hour at 10811 Olio Rd, open daily in season. Life jackets provided.</p><p><a href="https://wheelfunrentals.com/in/fishers/geist-waterfront-park/" target="_blank" rel="noopener">Geist Waterfront Park rentals &rarr;</a></p></div>
<div class="staycard"><h4>Hoosier Hills Marina &mdash; Celestine</h4><p>Patoka Lake. Kayaks and paddleboards alongside pontoons, fishing boats and jet skis, on the west end of the lake. The marina store carries bait and tackle.</p><p><a href="https://hoosierhillsmarina.com/" target="_blank" rel="noopener">hoosierhillsmarina.com &rarr;</a></p></div>
<div class="staycard"><h4>Culver Marina &mdash; Culver</h4><p>Lake Maxinkuckee. Fishing boats, kayaks and paddleboards, plus pontoons, at 3000 E Shore Dr on the east shore.</p><p><a href="https://www.culvermarina.com/rentals" target="_blank" rel="noopener">culvermarina.com/rentals &rarr;</a></p></div>
<h2>Want a bigger boat? Rent one on SAILO</h2>
<p>Everything above is a paddle boat. If you want a motor — a pontoon, a fishing boat, or a bigger boat for a group day on the water — <a href="https://www.awin1.com/cread.php?awinmid=92667&awinaffid=3172017&ued=https%3A%2F%2Fwww.sailo.com%2Fboat-rentals%2FIndiana" target="_blank" rel="noopener sponsored">SAILO rents boats across Indiana &rarr;</a>. It is a marketplace of owner-listed boats, booked by the trip, so the boats, prices, and lakes on offer change with the season — check the listing for the lake you want before you book. The link is a tracked affiliate link through Awin: a completed rental through it earns the site a small commission at no extra cost to you.</p>
<h2>Thinking about buying instead?</h2>
<p>Renting first is the cheap way to learn what size boat you actually use. If you are past that and shopping used, <a href="https://www.awin1.com/cread.php?awinmid=124170&awinaffid=3172017" target="_blank" rel="noopener sponsored">Boat Trader lists boats for sale &rarr;</a> — filter by Indiana and by the lake you fish most, then inspect in person and check the title before money changes hands. The link is a tracked affiliate link through Awin (Boats Group): a qualifying purchase or lead through it earns the site a small commission at no extra cost to you.</p>
<p>Staying overnight near the water? <a href="https://www.awin1.com/cread.php?awinmid=22326&awinaffid=3172017" target="_blank" rel="noopener sponsored">Campspot books RV parks and campgrounds &rarr;</a> — search by the lake or river you are fishing and check the site details before you reserve. That is a tracked affiliate link through Awin (Campspot, approved December 2026): a completed booking through it earns the site a small commission at no extra cost to you.</p>
<h2>Before you book</h2>
<p><strong>Season:</strong> most liveries and lake rentals run April through October. In winter they are closed — plan the trip, don't drive out. <strong>Water levels:</strong> river liveries close when the river is too high; call or check the outfitter's site the morning of. <strong>License:</strong> you still need one at 18+, even from a rental boat — see <a href="first-trip.html">your first trip</a> for prices. <strong>Fishing from the boat:</strong> fine on the canoe and kayak trips listed here, but ask first — some tube floats don't allow it. <strong>What to bring:</strong> rod, tackle, license, sunscreen, water, and a dry bag for the phone. The outfitter supplies the boat, paddle and life jacket.</p>
<h2>Frequently asked questions</h2>
<h3>Do I need a fishing license if I fish from a rental kayak?</h3>
<p>Yes. Indiana requires a fishing license at 18 or older on any water, rental boat included. Resident annual $23, nonresident $60, 1-day $10/$15. See the first-trip page for the full list.</p>
<h3>Do the liveries provide life jackets and paddles?</h3>
<p>Yes — the river liveries on this page include paddles and life jackets with every rental, and the lake rentals include safety gear too. Bring your own rod, tackle and license.</p>
<h3>Can I fish from a rental canoe or kayak?</h3>
<p>Yes, on most trips. Ray's Canoes &amp; Kayaks on the Tippecanoe and Pathfinder Outfitters around Bloomington both run fishing-friendly trips, and Pathfinder rents fishing kayaks. Ask the outfitter before you book — a few tube floats do not allow fishing.</p>
<p class="golinks">Plan the trip: <a href="rivers.html">Indiana rivers &amp; creeks</a> &middot; <a href="lakes.html">Indiana fishing lakes</a> &middot; <a href="species.html">Fish species &amp; limits</a> &middot; <a href="first-trip.html">First trip &mdash; license &amp; kit</a> &middot; <a href="gear.html">Gear guides</a></p>
<p class="meta">Sources: each outfitter's own website, checked December 4, 2026. The SAILO link is a tracked affiliate link through Awin (approved December 8, 2026); the outfitter links are plain links. Back to <a href="rivers.html">all Indiana rivers &amp; creeks</a> &middot; <a href="lakes.html">all Indiana lakes</a>.</p>"""
    return prose_page("Where to fish", "Canoe & kayak rentals in Indiana",
                      "Float a river or paddle a lake without owning a boat — twelve verified Indiana canoe and kayak rentals, from Whitewater River liveries to hourly lake rentals, with shuttle service where it exists.",
                      prose)

def tournaments_body():
    prose = """<img class="spotimg" src="tournament-weighin.jpg" alt="Anglers at a tournament weigh-in, holding a bag of fish over a livewell tank under a tent, with a bass boat behind them" /><p class="photocredit">Photo: Tournament weigh-in &mdash; U.S. Army, public domain, via Wikimedia Commons.</p>
<p>Indiana runs bass tournaments from March into October, from the MLF Phoenix Bass Fishing League's Indiana Division down to Tuesday-night club series on small lakes. This page is the calendar for the big circuits — the ones with published 2027 schedules — with the lake and launch for each event. Dozens of club events run alongside these; the circuits below are the starting point, not the whole map.</p>
<p><strong>Want the ranking, not just the dates?</strong> Our <a href="article-biggest-fishing-tournaments-indiana-2027.html">biggest Indiana fishing tournaments of 2027</a> ranks the seven largest events by money, field and reach &mdash; MLF BFL, King Kat catfish, Hoosier Open, Slab Masters, kayak and muskie &mdash; with verified entry fees.</p>
<p><strong>Dates move.</strong> Weather, water levels, and ramp closures shift tournaments, so confirm every date with the organizer before you travel. This calendar is re-checked monthly in the site's routine — last checked December 7, 2026.</p>
<h2>2027 calendar</h2>
<table>
<tr><th>Date</th><th>Event</th><th>Water</th><th>Lake guide</th></tr>
<tr><td>Apr 4, 2027</td><td>Hoosier Open, South Division</td><td>Patoka Lake</td><td><a href="patoka-lake.html">Patoka guide &rarr;</a></td></tr>
<tr><td>Apr 11, 2027</td><td>Hoosier Open, East Division</td><td>Brookville Lake</td><td><a href="brookville-lake.html">Brookville guide &rarr;</a></td></tr>
<tr><td>Apr 17&ndash;18, 2027</td><td>IBF Zone 1 Regional Championship</td><td>Lake James</td><td>&mdash;</td></tr>
<tr><td>Apr 24, 2027</td><td>MLF Phoenix BFL Indiana #1</td><td>Lake Monroe, Cutright Ramp</td><td><a href="monroe-lake.html">Monroe guide &rarr;</a></td></tr>
<tr><td>May 8, 2027</td><td>IBF Zone 1 Open</td><td>Lake Wawasee, DNR Ramp</td><td><a href="wawasee-lake.html">Wawasee guide &rarr;</a></td></tr>
<tr><td>May 15, 2027</td><td>MLF Phoenix BFL Indiana #2</td><td>Patoka Lake</td><td><a href="patoka-lake.html">Patoka guide &rarr;</a></td></tr>
<tr><td>May 22, 2027</td><td>Hoosier Open, East Division</td><td>Brookville Lake</td><td><a href="brookville-lake.html">Brookville guide &rarr;</a></td></tr>
<tr><td>May 23, 2027</td><td>Hoosier Open, South Division</td><td>Lake Monroe</td><td><a href="monroe-lake.html">Monroe guide &rarr;</a></td></tr>
<tr><td>Jun 5, 2027</td><td>Hoosier Open, East Division</td><td>Tanners Creek, Ohio River</td><td>&mdash;</td></tr>
<tr><td>Jun 13, 2027</td><td>Hoosier Open, South Division</td><td>Rocky Point, Ohio River</td><td>&mdash;</td></tr>
<tr><td>Jun 19, 2027</td><td>MLF Phoenix BFL Indiana #3</td><td>Lake Monroe, Cutright Ramp</td><td><a href="monroe-lake.html">Monroe guide &rarr;</a></td></tr>
<tr><td>Jul 10, 2027</td><td>MLF Phoenix BFL Indiana #4</td><td>Ohio River, Rocky Point Marina, Cannelton</td><td>&mdash;</td></tr>
<tr><td>Jul 11, 2027</td><td>Hoosier Open, East Division</td><td>Tanners Creek, Ohio River</td><td>&mdash;</td></tr>
<tr><td>Jul 18, 2027</td><td>Hoosier Open, South Division</td><td>Lake Monroe</td><td><a href="monroe-lake.html">Monroe guide &rarr;</a></td></tr>
<tr><td>Aug 21, 2027</td><td>MLF Phoenix BFL Indiana #5</td><td>Ohio River, Lawrenceburg Ramp</td><td>&mdash;</td></tr>
<tr><td>Oct 2, 2027</td><td>IBF Tournament of Champions</td><td>Location to be announced</td><td>&mdash;</td></tr>
</table>
<h2>Weeknight series: Fishers of Men, Dogwood Lake</h2>
<p>The Fishers of Men Weeknight Series runs Tuesday evenings at Dogwood Lake (Glendale Fish &amp; Wildlife Area) — brief meeting at 6:00, fish until 9:00. The 2027 dates: April 6, April 20, May 4, May 18, June 1, June 15, June 29, July 13, July 27, and August 10. A full field of 25 boats pays out to the top five teams plus big bass.</p>
<h2>How tournaments work in Indiana</h2>
<p>Most bass tournaments here are five-fish limits, catch-and-release, with the fish weighed live and returned to the water. Entry fees and rules are the circuit's own — check the organizer's site before you enter, and bring an Indiana fishing license: you need one at 18 or older even to fish a tournament. The big circuits have their own pages: MLF's Phoenix BFL Indiana Division schedule, the Hoosier Open series on Facebook, the Indiana Bass Federation at indianabass.com, and Fishers of Men at fomntt.com. Club trails — Michiana, Anglers Choice, Casting Couples, Potato Creek Bass Club and the rest — run dozens of dates on the northern lakes; the DNR's tournament listings and the clubs' own pages are where those live.</p>
<h2>Fishing the tournament lakes</h2>
<p>Four of the lakes on this calendar have full guides on this site, with ramps and species: <a href="monroe-lake.html">Monroe Lake</a>, <a href="patoka-lake.html">Patoka Lake</a>, <a href="brookville-lake.html">Brookville Lake</a>, and <a href="wawasee-lake.html">Lake Wawasee</a>. <a href="maxinkuckee-lake.html">Lake Maxinkuckee</a> hosts club events through the season too. The <a href="article-largemouth-bass-indiana.html">largemouth guide</a> and <a href="article-smallmouth-bass-indiana.html">smallmouth guide</a> cover the fish these tournaments chase.</p>
<p class="meta">Staying overnight for an event? Optional places to stay are near the bottom of each lake guide, after the fishing content and with affiliate disclosure before any booking links.</p>
<p class="golinks">Plan the trip: <a href="lakes.html">Indiana fishing lakes</a> &middot; <a href="rivers.html">Indiana rivers &amp; creeks</a> &middot; <a href="species.html">Fish species &amp; limits</a> &middot; <a href="first-trip.html">First trip &mdash; license &amp; kit</a> &middot; <a href="gear.html">Gear guides</a></p>
<p class="meta">Sources: MLF's published 2027 Phoenix BFL Indiana schedule; Hoosier Open Tournaments Facebook post, November 2026; Indiana Bass Federation Zone 1 minutes, October 31, 2026; Fishers of Men Dogwood Lake division schedule. Checked December 7, 2026; Hoosier Open Brookville date corrected to April 11, 2027 against the official schedule at hoosieropen.com/schedule, checked December 28, 2026. Dates move — confirm with the organizer before you travel.</p>"""
    return prose_page("Where to fish", "Indiana fishing tournaments: 2027 calendar",
                      "Indiana's 2027 bass tournament calendar — MLF Phoenix BFL, Hoosier Open, Indiana Bass Federation and the Fishers of Men weeknight series — with the lake and launch for each event.",
                      prose)

def free_fishing_days_body():
    prose = """<img class="spotimg" src="family-fishing.jpg" alt="Adults and children fishing from a wooden pier over a pond, one adult lifting a net with a fish in it" /><p class="photocredit">Photo: Adults and children fishing at a pond &mdash; public domain, via Wikimedia Commons.</p>
<p>Four days a year, Indiana residents can fish any public water in the state without a fishing license or a trout/salmon stamp. It is the DNR's open door: the cheapest way to try fishing, take your family out, or introduce a friend to the sport. Everything else still applies — seasons, bag limits, size limits, all of it — so treat it like any other day on the water except the license.</p>
<h2>2027 dates — not announced yet</h2>
<p><strong>The DNR has not announced the 2027 Free Fishing Days yet.</strong> This page updates the day the DNR posts them — check back here, or watch the DNR's own <a href="https://www.in.gov/dnr/fish-and-wildlife/fishing/free-fishing-days/" target="_blank" rel="noopener">Free Fishing Days page</a>. The pattern in recent years has been four days: one in May, two in June, one in September.</p>
<h2>2026 dates (past, for reference)</h2>
<p>For planning purposes, the 2026 dates were: <strong>Saturday, May 10; Saturday–Sunday, June 6–7; and Saturday, September 26.</strong> Those dates are over — do not use them for 2027.</p>
<h2>Who qualifies</h2>
<p><strong>Indiana residents.</strong> The DNR defines a resident as someone who has kept a true, fixed, permanent home in Indiana for at least 60 consecutive days and does not claim fishing residency in another state — an Indiana driver's license or state ID is the simplest proof if a conservation officer asks. <strong>Anglers 17 and under never need a license</strong>, free day or not. <strong>Non-residents do not qualify</strong> — visiting anglers 18 and older still need a license on free days (annual nonresident $60, with shorter options available).</p>
<h2>Where to go</h2>
<p>Any public water in Indiana: state-owned reservoirs, state parks with lake or river access, and fish and wildlife areas. The DNR stocks fish in urban locations such as city parks across the state, so there is usually a spot close by. Good first-time waters with guides on this site: <a href="monroe-lake.html">Monroe Lake</a>, <a href="patoka-lake.html">Patoka Lake</a>, <a href="brookville-lake.html">Brookville Lake</a>, <a href="wawasee-lake.html">Lake Wawasee</a>, <a href="maxinkuckee-lake.html">Lake Maxinkuckee</a>, and <a href="eagle-creek-reservoir.html">Eagle Creek Reservoir</a>. The DNR Calendar lists properties hosting free-fishing events on the day. Our <a href="first-trip.html">first-trip page</a> covers license prices, what to bring, and the rules that matter on day one.</p>
<h2>What to bring — and what if you own no gear</h2>
<p>A rod and reel, a little tackle, sunscreen, water, and something to sit on. If you own no gear at all, the DNR's Fishing Tackle Loaner Program lends rods, reels, and basic tackle for the day at no cost through participating park offices and nature centers — ask at the property office. For a first-timer, the setup that catches the most fish on these waters is the simplest one: a small hook and a bobber with a worm or a cricket, fished a couple of feet deep near the bank. Bluegill bite it all day, and a bluegill on a bobber is how most Indiana anglers started.</p>
<h2>The rules that still apply</h2>
<p>Only the license is waived. Bag limits, size minimums, legal methods, and seasonal rules all apply exactly as they would on any other day — including the trout/salmon stamp waiver, which only covers the stamp, not the trout rules themselves. Fishing without a required license on any other day is a Class C misdemeanor in Indiana. If you like the free day, an annual resident license is $23 and runs April 1 through March 31, at GoOutdoorsIN.com.</p>
<p class="golinks">Plan the trip: <a href="lakes.html">Indiana fishing lakes</a> &middot; <a href="first-trip.html">First trip &mdash; license &amp; kit</a> &middot; <a href="species.html">Fish species &amp; limits</a> &middot; <a href="gear.html">Gear guides</a> &middot; <a href="trout-stocking-indiana.html">Trout stocking</a></p>
<p class="meta">Sources: Indiana DNR Free Fishing Days page; DNR Free Fishing Days reminder, May 2026. Checked December 7, 2026 — 2027 dates not yet posted by the DNR. This page updates the day they appear.</p>"""
    return prose_page("Where to fish", "Indiana Free Fishing Days",
                      "Four days a year, Indiana residents can fish any public water without a license or trout stamp. The 2026 dates are past — the 2027 dates are not announced yet, and this page updates the day the DNR posts them.",
                      prose)

def trout_stocking_body():
    prose = """<img class="spotimg" src="rainbow-trout.jpg" alt="A rainbow trout swimming underwater, spotted body with a pink stripe down its side" /><p class="photocredit">Photo: Rainbow trout &mdash; Eric Engbretson, U.S. Fish and Wildlife Service, public domain, via Wikimedia Commons.</p>
<div class="callout"><strong>Winter decision, checked January 1, 2027:</strong> January 1&ndash;April 14, trout streams are catch-and-release only. Inland lakes and ponds stay open to keep trout year-round &mdash; the October fall fish below are the winter fishery. See the <a href="winter-fishing-indiana-2026-27.html">winter fishing hub</a> and <a href="fishing-report-indiana.html">this week's fishing report</a> before you go.</div>
<p><strong>Stocking info checked December 28, 2026</strong> against the DNR 2026 Inland Trout Stocking Plan (updated March 20, 2026). The DNR publishes a new plan each spring — this page updates when it changes, and the update is named in the site's daily report.</p>
<p>The DNR stocks about 52,000 trout a year across 37 bodies of water in 22 Indiana counties — rainbow trout in the spring and fall, brown trout in May. The fish come from the Curtis Creek Trout Rearing Station near Howe in LaGrange County and average about 11 inches in the spring, 13 to 15 inches in the fall events. Most of it is put-and-take fishing: the trout go in, anglers catch them within days or weeks, and the next stocking refills the water. It is the most accessible trout fishing in the state — no mountain stream required, just a park pond or a small creek, and a trout that bites on a worm under a bobber.</p>
<div class="callout"><strong>What to bring to a stocked lake</strong>Ultralight rod, 5&frac12; to 6&frac12; feet, with 2- to 4-pound line. Small hooks, a bobber and split shot. PowerBait dough (chartreuse is the classic) or a worm. A small inline spinner for covering water when the fish spread out. License and trout/salmon stamp if you are 18 or older — or fish a <a href="free-fishing-days-indiana.html">Free Fishing Day</a>. A stringer or creel: stocked trout are meant to be kept, limit 5 a day. For stocked-lake trout, compare a <a href="best-rod.html">light spinning rod for stocked trout</a> and the <a href="gear.html">full Indiana gear guide</a>; exact bait products are in the <a href="#gear">gear list below</a>.<a class="buybtn" href="https://www.amazon.com/dp/B08DDF63TH?tag=hoosierdiamon-20" target="_blank" rel="noopener sponsored">Berkley Cherrywood HD light rod (5 ft 6 in) &mdash; $24.52 on Amazon &rarr;</a><span class="meta">Price as noted on our best-rod guide; tracked affiliate link &mdash; a purchase earns the site a small commission at no extra cost to you.</span></div>
<h2>When they go in</h2>
<p><strong>Lakes, early spring (mid-March to mid-April):</strong> lake stockings happen as the ice goes out, and there is no closed season for trout on inland lakes — you can fish a stocked lake the day the fish go in. <strong>Streams, spring:</strong> stocked in the weeks before trout season opens on inland streams, which was Saturday, April 25, 2026. <strong>Brown trout, mid-May.</strong> <strong>Fall stockings, mid-to-late October:</strong> park ponds and urban creeks, timed to the cooling water, with family fishing events at some of them.</p>
<h2>Lake stockings — early spring 2026</h2>
<table>
<tr><th>County</th><th>Lake</th><th>Fish</th></tr>
<tr><td>Greene</td><td>Airline Pit</td><td>1,000 rainbow</td></tr>
<tr><td>Greene</td><td>Midland Lake</td><td>1,000 rainbow</td></tr>
<tr><td>Kosciusko</td><td>Wyland Lake</td><td>350 rainbow</td></tr>
<tr><td>LaGrange</td><td>Martin Lake</td><td>800 rainbow</td></tr>
<tr><td>LaGrange</td><td>Oliver Lake</td><td>4,200 rainbow, 3,245 brown</td></tr>
<tr><td>LaGrange</td><td>Rainbow Pit</td><td>350 rainbow</td></tr>
<tr><td>Lake</td><td>Fancher Lake</td><td>650 rainbow</td></tr>
<tr><td>Lawrence</td><td>Spring Mill Lake</td><td>750 rainbow</td></tr>
<tr><td>Marion</td><td>Delaware Lake</td><td>600 rainbow</td></tr>
<tr><td>Noble</td><td>Sand Lake</td><td>350 rainbow</td></tr>
<tr><td>Steuben</td><td>Green Lake</td><td>200 rainbow</td></tr>
<tr><td>Steuben</td><td>Lake Gage</td><td>2,000 rainbow</td></tr>
<tr><td>St. Joseph</td><td>Pinhook Park</td><td>400 rainbow</td></tr>
</table>
<p>Lake totals: 14,150 rainbow trout, 3,245 brown trout. All numbers are the DNR's targets — the actual count varies with production and access.</p>
<h2>Stream stockings — spring 2026</h2>
<table>
<tr><th>County</th><th>Stream</th><th>Fish</th></tr>
<tr><td>Allen</td><td>Cedar Creek</td><td>300 brown</td></tr>
<tr><td>Allen</td><td>Spy Run, Franke Park</td><td>400 rainbow</td></tr>
<tr><td>Elkhart</td><td>Cobus Creek</td><td>250 rainbow, 750 brown</td></tr>
<tr><td>Elkhart</td><td>Little Elkhart River</td><td>3,000 rainbow, 3,750 brown</td></tr>
<tr><td>Elkhart</td><td>Rowe-Eden Ditch</td><td>150 rainbow</td></tr>
<tr><td>LaGrange</td><td>Pigeon River</td><td>6,000 rainbow</td></tr>
<tr><td>Franklin</td><td>Brookville Tailwater</td><td>1,500 rainbow</td></tr>
</table>
<p>Stream totals: 20,150 rainbow and 8,700 brown in the northern streams; 3,375 rainbow in the southern streams. The Pigeon River is the single biggest stream stocking in the state at 6,000 rainbows, and the Little Elkhart is the brown trout water at 3,750.</p>
<h2>Fall stockings — October 2026</h2>
<p>The fall program put <strong>8,855 trout (2,155 rainbow, 6,700 brown)</strong> into 18 community waters in mid-to-late October. Counts below are October 2026 targets from the DNR plan updated March 20, 2026; northeast actuals were Shoaff 315, Spy Run 215, and Memorial Park 225 (DNR, October 19, 2026), fish 13 to 15 inches. These are October numbers, two months fished &mdash; not a current fish count, and there is no fresh December stocking.</p>
<h3>North</h3>
<table>
<tr><th>County</th><th>Water</th><th>October target</th></tr>
<tr><td>Allen</td><td>Shoaff Park Pond, Fort Wayne</td><td>300 rainbow (actual 315)</td></tr>
<tr><td>Allen</td><td>Spy Run Creek, Franke Park</td><td>200 rainbow (actual 215)</td></tr>
<tr><td>Huntington</td><td>Memorial Park Pond</td><td>200 rainbow (actual 225)</td></tr>
<tr><td>Lake</td><td>Fancher Lake</td><td>250 brown</td></tr>
<tr><td>LaPorte</td><td>Little Kankakee River</td><td>250 brown</td></tr>
<tr><td>Marshall</td><td>Lawrence Lake</td><td>1,380 brown</td></tr>
<tr><td>Marshall</td><td>Myers Lake</td><td>1,920 brown</td></tr>
<tr><td>Noble</td><td>Sand Lake</td><td>400 brown</td></tr>
<tr><td>Porter</td><td>Harbor Lake</td><td>250 brown</td></tr>
<tr><td>St. Joseph</td><td>Pinhook Lake, South Bend</td><td>200 rainbow, 200 brown</td></tr>
<tr><td>St. Joseph</td><td>Potato Creek</td><td>150 brown</td></tr>
</table>
<h3>Central</h3>
<table>
<tr><th>County</th><th>Water</th><th>October target</th></tr>
<tr><td>Boone</td><td>Boones Pond</td><td>550 brown</td></tr>
<tr><td>Fayette</td><td>Smalley's Pond</td><td>500 brown</td></tr>
<tr><td>Tippecanoe</td><td>Fairfield Pit NE</td><td>350 brown</td></tr>
</table>
<h3>South</h3>
<table>
<tr><th>County</th><th>Water</th><th>October target</th></tr>
<tr><td>Clark</td><td>Oak Lake, Clark State Forest</td><td>405 rainbow</td></tr>
<tr><td>Franklin</td><td>Brookville Tailwater</td><td>1,000 brown</td></tr>
<tr><td>Jefferson</td><td>Johnson Lake, Madison</td><td>300 rainbow</td></tr>
<tr><td>Vanderburgh</td><td>Garvin Park Lake, Evansville</td><td>550 rainbow</td></tr>
</table>
<h2>The rules</h2>
<p>The bag limit for trout in inland waters — everything except Lake Michigan and its tributaries — is <strong>5 per day, no more than 1 brown trout, 7-inch minimum on streams</strong>. Streams: keep through December 31, catch-and-release January 1&ndash;April 14. Inland lakes: year-round. Anglers 18 and older need a valid Indiana fishing license <strong>and</strong> a trout/salmon stamp, which you can buy at GoOutdoorsIN.com or in the GoOutdoorsIN app. The stamp is waived on <a href="free-fishing-days-indiana.html">Free Fishing Days</a> for Indiana residents. There is no closed season on inland lakes; streams open on the last Saturday in April.</p>
<h2>How to catch a stocked trout</h2>
<p>Stocked trout are not wild trout — they were raised on pellets, they hug the bank and the release point, and they bite in the first week after stocking better than any other week of the year. The setup that works: an ultralight rod, 5&frac12; to 6&frac12; feet, with 2- to 4-pound line. A small hook with PowerBait dough or a worm under a bobber, fished a couple of feet deep, is the classic — the dough floats the bait off the bottom where the trout cruise. A small inline spinner like a Mepps Aglia, cast and retrieved slow, covers water when the fish are spread out. Fish mornings and evenings, fish close to where the truck backed up to the water, and keep the first few — stocked trout are meant to be eaten, and the daily limit is five.</p>
<h2 id="gear">Gear for stocked trout</h2>
<p>The gear below is what the section above describes — all Amazon links, and the site earns a small commission if you buy through them. Prices change, so each link goes to the listing to check the current price.</p>
<ul>
<li><strong>Berkley PowerBait Trout Dough Bait, 4-pack</strong> — the stocked-trout bait: moldable dough in chartreuse, rainbow, fluorescent orange, and yellow. Roll a ball onto a small hook and fish it under a bobber. <a href="https://www.amazon.com/dp/B07XYRFM7L?tag=hoosierdiamon-20" rel="noopener sponsored">Check price on Amazon &rarr;</a></li>
<li><strong>Mepps Aglia trout spinner</strong> — the small inline spinner for covering water: cast it out, reel it back slow, and let the blade flash. The trout spinner in the site's own species bait lists. <a href="https://www.amazon.com/dp/B0000AUWQT?tag=hoosierdiamon-20" rel="noopener sponsored">Check price on Amazon &rarr;</a></li>
<li><strong>PLUSINNO 137-piece lure kit</strong> — the tackle box for a stocked-trout trip: small jigs and spoons sized for panfish and trout, in one kit. <a href="https://www.amazon.com/dp/B0CT25MCP5?tag=hoosierdiamon-20" rel="noopener sponsored">Check price on Amazon &rarr;</a></li>
</ul>
<p class="golinks">Plan the trip: <a href="lakes.html">Indiana fishing lakes</a> &middot; <a href="rivers.html">Indiana rivers &amp; creeks</a> &middot; <a href="species.html">Fish species &amp; limits</a> &middot; <a href="free-fishing-days-indiana.html">Free Fishing Days</a> &middot; <a href="first-trip.html">First trip &mdash; license &amp; kit</a> &middot; <a href="fishing-report-indiana.html">This week's fishing report</a></p>
<p class="meta">Sources: Indiana DNR 2026 Inland Trout Stocking Plan (updated March 20, 2026); DNR trout stocking news releases, April and October 2026. Checked December 28, 2026. The DNR's stocking plan is checked in this site's daily routine and this page updates whenever it changes.</p>"""
    return prose_page("Where to fish", "Indiana trout this winter: streams catch-and-release, lakes stay open",
                      "The DNR stocks about 52,000 trout a year across 37 waters in 22 counties — rainbow trout in spring and fall, browns in May. Where they go, when they go in, and how to catch them.",
                      prose)

def winter_hub_body():
    prose = """<img class="spotimg" src="winter-hub-hero.jpg" alt="An angler kneeling on a frozen lake, reeling a fish up through a hole in the ice" /><p class="photocredit">Photo: Ice fishing &mdash; Government of New Brunswick, public domain, via Wikimedia Commons.</p>
<p><strong>Checked January 1, 2027.</strong> Trout streams are now catch-and-release through April 14, and inland lakes stay open to keep trout. First ice was still not established in the DNR table last checked December 26, and the DNR's latest fishing-report entries were dated December 11. Indiana winter fishing is three fisheries at once: steelhead running in the Lake Michigan tributaries right now, first ice coming to the northern lakes, and sauger stacked below the Ohio River dams all winter. This page ties them together &mdash; what the DNR is actually reporting, the safety rules, the two deadlines that land this month, and the gear that is new for 2026&ndash;27. Every fact below is dated and sourced; where the DNR is silent, the page says so instead of inventing a bite.</p>
<h2>Steelhead are in &mdash; right now</h2>
<p>The DNR's December 11, 2026 report has steelhead moving in the St. Joseph River below Twin Branch Dam &mdash; 346 counted through the South Bend Fish Ladder so far in December, with water in the low-to-mid 40s. Large smallmouth are also using the ladder toward overwintering areas; Ned rigs, football jigs, and blade baits in deeper, slower holes. In the Lake Michigan tributaries &mdash; Trail Creek, the Little Calumet River, Salt Creek, and Deep River &mdash; a few fresh winter-runs are showing up, though not many fish yet; try skein or small spawn bags. One warning from the DNR: fall fingerling coho were stocked in Trail Creek and East Branch Little Calumet, and Skamania on Salt Creek &mdash; if you are catching a lot of smolts, move on and handle them with care; they are the future of the fishery. Off the Lake Michigan piers, a few lake trout and whitefish are being caught &mdash; small chunks of skein or single eggs on the bottom for whitefish; blade baits, swimbaits, and spoons for the lake trout. The December pier fishery &mdash; Michigan City and Portage access, hours, and the whitefish setup &mdash; is on the <a href="lake-michigan-pier-fishing-indiana.html">Lake Michigan pier fishing guide</a>. For tributary days, start with <a href="waders.html">waders for winter steelhead</a> and a smooth-drag <a href="best-reel.html">reel for spawn bags and spoons</a>. The full DNR table, with every water it covers, is on <a href="fishing-report-indiana.html">this week's Indiana fishing report</a>.</p>
<h2>First ice in the north &mdash; coming, not here yet</h2>
<p>Northern Indiana's glacial lakes lock up in most years in late December &mdash; panfish and early-ice pike on foot once they do. As of early December they were still open water: Lake Wawasee was reported at about 42&deg;F. No Indiana lake is safe to walk on today, and the DNR does not declare a statewide "ice is safe" date &mdash; it never will. The DNR's rules, from its <a href="https://www.in.gov/dnr/fish-and-wildlife/fishing/ice-fishing-safely/" target="_blank" rel="noopener">ice fishing safety page</a>: no ice is safe ice; drill your own test hole near shore and look for at least 4 inches of clear ice; holes are limited to 12 inches across; shanties must have reflectors on every side. The DNR's own caveat applies to every ice report you read, including ours: with changing weather and the delay between reports reaching the DNR and reaching this page, ice reports may be unreliable. When the ice does come, <a href="article-ice-fishing-indiana.html">the ice fishing guide</a> has the lakes that freeze, the panfish and pike under the ice, and the full safety rules &mdash; and Salamonie Lake fishes on the ice from late December into late February.</p>
<h2>Sauger below the Ohio River dams &mdash; all winter</h2>
<p>The most underfished winter water in Indiana is the Ohio River itself. Sauger stack below the Markland, McAlpine (Louisville), Cannelton, and Newburgh dams from October through March: vertical jigging with 1/4&ndash;3/8 oz jigs, blade baits, hair jigs in white, chartreuse, or pink, or minnows. The state record is 6 lb 1 oz, from the Tippecanoe River in 1983; sauger spawn at 40&ndash;50&deg;F, typically February to March in southern Indiana. Limit: 6 walleye, sauger, and saugeye a day combined &mdash; confirm the current size rules in the DNR Fishing Regulation Guide before you keep a fish.</p>
<h2>January open-water lake options</h2>
<p>Planning a January drive instead of waiting on ice? The open-water winter options are <a href="monroe-lake.html">Monroe Lake</a> and <a href="patoka-lake.html">Patoka Lake</a> for deep, slow January bass and crappie, and <a href="maxinkuckee-lake.html">Lake Maxinkuckee</a> near Culver if you are watching the north for first ice — check conditions before you go, and never walk out on a report alone. Each lake guide leads with ramps and shore access; optional places to stay are near the bottom.</p>
<h2>Two deadlines land this month</h2>
<p><strong>Trout streams are catch-and-release now.</strong> From January 1 through April 14, inland trout streams are catch-and-release only, and selected streams close April 15 until 6 a.m. on the last Saturday in April for stocking. Inland lakes: trout may be taken year-round. <strong>Every 2026 annual Indiana fishing license expires March 31, 2027</strong> &mdash; buy the 2027 license before your first spring trip, not after. License prices and where to buy are on the <a href="first-trip.html">first trip page</a>; the stocking plan and where the trout went are on the <a href="trout-stocking-indiana.html">trout stocking page</a>.</p>
<h2>January bass: deep, slow, grouped</h2>
<p>The winter pattern every January guide repeats: suspending jerkbaits with 10&ndash;30 second pauses, drop shots, football jigs, and blade baits on deep structure, channel edges, bluffs, and sun-warmed rock. Fish late morning to mid-afternoon, expect few bites but bigger-than-average fish. The number-one mistake is fishing too fast. Monroe, Patoka, and Brookville are the lakes to try it on &mdash; the lake guides have the structure and the access.</p>
<h2>What's new for 2026&ndash;27</h2>
<p>The ice gear cycle landed in November, and it is genuinely new: the ION Alpha Pro auger (14.8 lbs, up to 2,400 inches per charge), Clam's rebuilt shelter lineup, the Eskimo FatFish 450i pop-up, Northland Tackle's first hub houses, and Vexilar's Vision X10 live-imaging sonar built for ice. On tackle, the 2026&ndash;27 lists are tungsten, glow, and noisy: Northland Thumper Spoon, Rapala Rippin' Blade, VMC Tungsten Gym Jig. The verified Amazon gear list &mdash; with prices checked on the listings &mdash; is on <a href="article-ice-fishing-indiana.html">the ice fishing guide</a>. New products are named here as news, not as recommendations &mdash; the site's own picks, with checked prices, live on that page.</p>
<h2>2027 is already on the calendar</h2>
<p>The 2027 tournament dates are public: the Bassmaster Classic runs March 19&ndash;21 at Lake Hartwell, South Carolina ($300,000 first prize); the Elite Series opens February 11&ndash;14 at Lake Okeechobee; MLF Bass Pro Tour Stage 1 is January 14&ndash;17 on the St. Johns River. The full Indiana calendar &mdash; MLF Phoenix BFL, Hoosier Open, Indiana Bass Federation, Fishers of Men &mdash; is on the <a href="fishing-tournaments-indiana.html">2027 tournaments page</a>.</p>
<h2>What we don't know yet</h2>
<p>No Indiana lake has been declared safe for ice fishing &mdash; the DNR does not publish first-ice dates, and neither do we. The DNR's latest table entries are December 11, 2026 (rechecked December 21), and winter updates come less often; several entries on the weekly report are weeks old. Ice reports in particular may be unreliable &mdash; the DNR says so itself. Silent does not mean slow; it means nobody has reported.</p>
<p class="golinks">Plan the trip: <a href="fishing-report-indiana.html">This week's fishing report</a> &middot; <a href="article-ice-fishing-indiana.html">Ice fishing guide</a> &middot; <a href="trout-stocking-indiana.html">Trout stocking</a> &middot; <a href="fishing-tournaments-indiana.html">2027 tournaments</a> &middot; <a href="seasonal-species-calendar.html">Fishing seasons, month by month</a> &middot; <a href="first-trip.html">First trip &mdash; license &amp; kit</a> &middot; <a href="st-joseph-river.html">St. Joseph River</a> &middot; <a href="monroe-lake.html">Monroe Lake</a> &middot; <a href="patoka-lake.html">Patoka Lake</a></p>
<p class="meta">Sources: Indiana DNR Indiana Fishing Reports table, fetched December 10, 2026, rechecked December 21–26, 2026 (latest entries dated December 11, 2026); Indiana DNR Ice Fishing Safety page; Indiana DNR 2026&ndash;27 Fishing Regulation Guide (inland trout dates, license expiry); indianafishing.guide sauger guide; bestdaystofish.com Indiana winter report (November 2026&ndash;February 2027); Outdoor News 2026&ndash;27 ice buyer's guide, November 18, 2026; Sportsman's Guide "New Ice Fishing Gear 2026," November 30, 2026; Bassmaster and MLF 2027 schedule announcements. Checked December 26, 2026.</p>"""
    return prose_page("Winter fishing", "Indiana winter fishing 2026–27: steelhead, first ice & sauger",
                      "Steelhead are running in the Lake Michigan tributaries, first ice is coming to the northern lakes, and sauger are stacked below the Ohio River dams — plus trout streams catch-and-release through April 14, the 2026–27 ice gear, and the 2027 tournament dates. Checked January 1, 2027.",
                      prose)

def lake_michigan_pier_body():
    prose = """<img class="spotimg" src="lake-michigan-pier-hero.jpg" alt="The Michigan City East Pierhead lighthouse and pier on Lake Michigan in winter, waves breaking against the concrete" width="1200" height="836" /><p class="photocredit">Photo: Michigan City East Pierhead Light in winter &mdash; Chris Light, CC BY-SA 4.0, via Wikimedia Commons.</p>
<p><strong>Checked December 12, 2026.</strong> December is when Indiana's Lake Michigan piers earn their keep: lake whitefish move in close for their December-through-March peak, lake trout cruise the breakwalls, and every rain pushes a few chrome steelhead within casting range. The DNR's December 11, 2026 report has all three happening right now &mdash; a few lake trout and whitefish coming off the piers, and fresh steelhead around after the recent rains. No boat, no ice required: this is shore fishing with a Great Lakes payoff, and it is the best December option in the state that does not depend on a lake freezing.</p>
<h2>What's biting off the piers right now</h2>
<p><strong>Whitefish</strong> are the December target. The DNR (December 11, 2026) reports a few being caught from the piers on small chunks of skein or single eggs fished on the bottom. That is the whole technique: a bottom rig, a small piece of skein or a single egg, patience, and a light touch on the hookset &mdash; whitefish mouths are soft and the bite is a whisper. The season runs December through March, so a slow first trip is not the end of the window.</p>
<p><strong>Lake trout</strong> are the casting fish. The DNR (December 11, 2026) has them coming on blade baits, swimbaits, and spoons from the piers, and boat anglers are catching them near the breakwalls at Michigan City, the Port of Indiana, Hammond, and East Chicago. From shore, work the pier edges and the rock where the breakwall meets open water.</p>
<p><strong>Steelhead and the odd brown trout</strong> show up after rain. The DNR (December 11, 2026) reports a few chrome steelhead around the piers with the recent rains, taking casting spoons in orange, gold, silver, blue, or green. The same rain pushed a good run of winter-run steelhead into Trail Creek, the Little Calumet, Salt Creek, and Deep River &mdash; skein or small spawn bags, or spinners worked slowly through deeper runs and holes. One DNR warning: fall fingerling coho and steelhead were recently stocked in Trail Creek, Salt Creek, and East Branch Little Calumet. If you are catching a lot of smolts, move &mdash; they are the future of the fishery.</p>
<p>For scale on the run: 346 steelhead went through the South Bend Fish Ladder on the St. Joseph River so far in December (DNR, December 11, 2026), with water temperatures in the low-to-mid 40s. The <a href="st-joseph-river.html">St. Joseph River guide</a> covers that fishery; the <a href="winter-fishing-indiana-2026-27.html">winter fishing hub</a> ties the whole season together.</p>
<h2>Where to fish: Michigan City</h2>
<p><strong>Washington Park pier, Michigan City</strong> is the classic Indiana pier &mdash; the concrete pier runs out to the East Pierhead Light (1904, Indiana's only working lighthouse) at the harbor entrance, with deep water off both sides. The park is open Sunday&ndash;Thursday 5 a.m.&ndash;10 p.m. and Friday&ndash;Saturday 5 a.m.&ndash;midnight (Michigan City Parks Department). Parking fees may still apply after Labor Day depending on staffing and weather; the city's 2026 main-lot rate is $5/hour Monday&ndash;Thursday and $7/hour Friday&ndash;Sunday, so bring a card and check the gate rather than assuming winter parking is free. The pier is exposed: on a windy day waves wash over the concrete and it turns slick fast. If the lake is throwing spray over the pier, fish the harbor side or come back tomorrow &mdash; no whitefish is worth a swim in 40-degree water.</p>
<h2>Where to fish: Portage</h2>
<p><strong>Portage Lakefront and Riverwalk</strong> (100 Riverwalk Drive, Portage) is the other December pier: a wheelchair-accessible fishing pier and a restored 900-foot breakwater at the mouth of Burns Waterway, inside Indiana Dunes National Park. The National Park Service lists hours of 6 a.m.&ndash;11 p.m. daily, with the area open at all times to people actively fishing &mdash; so a pre-dawn whitefish start is explicitly allowed here. An Indiana Dunes entrance pass is needed to park. Note the current alert: a portion of the Riverwalk Trail along Burns Waterway is closed for erosion damage, but pier access remains open on either side of the closure (NPS, checked December 2026).</p>
<h2>Featured guide</h2>
<div class="staycard"><h4>Fish Master Charters — Portage</h4><p>Capt. Victor Vandivier runs Fish Master Charters out of Portage on Indiana's Lake Michigan shore, boat slipped at Marina Shores Marina. Salmon, steelhead, or lake trout — call 317-945-3293 or visit <a href="https://fishmasterguide.net" target="_blank" rel="noopener">fishmasterguide.net</a>.</p></div>
<h2>Rules that matter</h2>
<p>You need an Indiana fishing license, and Lake Michigan trout and salmon fishing requires the trout/salmon stamp &mdash; confirm the current price and the aggregate trout-and-salmon limits in the DNR Fishing Regulation Guide before you keep a fish; the <a href="species.html">species page</a> has the limits summary. Whitefish have their own season and limit rules in the guide &mdash; check them, because they are not the same as the trout rules. Dress for standing still in a lake wind: insulated boots, layers, gloves you can tie knots in, and a headlamp for the walk out. Cleats or studded soles earn their place on icy concrete.</p>
<h2>Caught one off the pier?</h2>
<p>This week's Catch of the Week is open. Post your catch photo with the lake or river, the species, and your setup in the comments on the <a href="https://facebook.com/61596753075732/posts/pfbid0yLMs6ZJrFrcECrjzTZrDoPX2gieN1wq5Zn191pktkiSymgqwyEF8Th29fRJpCM74l/" target="_blank" rel="noopener">Catch of the Week launch post</a> &mdash; one catch gets featured Friday, December 18, with a link back to the water it came from. A December whitefish off the Michigan City pier would be hard to beat.</p>
<p class="golinks">Plan the trip: <a href="fishing-report-indiana.html">This week's fishing report</a> &middot; <a href="winter-fishing-indiana-2026-27.html">Winter fishing 2026&ndash;27</a> &middot; <a href="article-ice-fishing-indiana.html">Ice fishing &amp; first-ice watch</a> &middot; <a href="st-joseph-river.html">St. Joseph River</a> &middot; <a href="species.html">Fish species &amp; limits</a> &middot; <a href="first-trip.html">First trip &mdash; license &amp; kit</a></p>
<p class="meta">Sources: Indiana DNR Indiana Fishing Reports table, entries dated December 11, 2026 (Lake Michigan shore, Lake Michigan tributaries, St. Joseph River), fetched December 12, 2026; Michigan City Parks Department Washington Park and parking pages; National Park Service, Portage Lakefront and Riverwalk (hours, fishing access, trail closure). Checked December 12, 2026.</p>"""
    return prose_page("Lake Michigan", "Lake Michigan pier fishing in Indiana: whitefish, lake trout & steelhead",
                      "December is pier season on Indiana's Lake Michigan shore: whitefish on skein and single eggs, lake trout on blade baits and spoons, chrome steelhead after rain — Michigan City and Portage access, hours, and rules. Checked December 12, 2026.",
                      prose)


def fishing_report_body():
    prose = """<img class="spotimg" src="fishing-report-hero.jpg" alt="An angler in waders fly fishing a river in autumn, standing in shallow water at the river's edge" /><p class="photocredit">Photo: Angler on the Firehole River &mdash; Mike Cline, public domain, via Wikimedia Commons.</p>
<p><strong>Report checked December 28, 2026.</strong> Every entry below is dated and sourced: the fishing reports come from the Indiana DNR's own Fishing Reports table (latest update December 11), and the river flows are USGS gauge readings taken the morning of December 28. No fresh DNR report this week &mdash; the table was re-read December 28 and its latest update is still December 11. The DNR collects reports as time permits and updates less often in winter, so several entries below are weeks old — they are the latest word, not today's conditions. Where the DNR has nothing new on a water, this page says so instead of inventing a bite. This page refreshes weekly in the site's routine.</p>
<p><strong>Your next step this weekend:</strong> steelhead anglers, start with the <a href="st-joseph-river.html">St. Joseph River guide</a> or the <a href="lake-michigan-pier-fishing-indiana.html">Lake Michigan pier guide</a> (whitefish and lake trout, DNR Dec 11); crappie anglers, the <a href="monroe-lake.html">Monroe Lake guide</a> covers the shallow baitfish pattern the DNR reported Dec 6; waiting on ice, the <a href="article-ice-fishing-indiana.html">first-ice watch</a> says plainly that first ice is not established yet. Trout anglers: streams are catch-and-release through April 14, lakes stay open — the <a href="trout-stocking-indiana.html">trout page</a> has all 18 fall-stocked waters. River or pier this weekend? Steelhead in the tributaries want spawn bags and spinners worked slowly through deeper runs (DNR Dec 11); the Michigan City and Portage piers are the whitefish and lake trout bet, skein or single eggs on the bottom for whitefish, blade baits and spoons for lake trout (DNR Dec 11).</p>
<h2>This week's DNR reports</h2>
<table>
<tr><th>Water</th><th>What the DNR is reporting</th><th>DNR date</th></tr>
<tr><td>St. Joseph River (below Twin Branch Dam)</td><td>With some rain, steelhead movement picked up — 346 steelhead through the South Bend Fish Ladder so far in December, water in the low-to-mid 40s. Think spawn bags, jigs and waxworms, spinners worked slowly, or plugs like Hot 'N Tots or Mag Lips.</td><td>Dec 11, 2026</td></tr>
<tr><td>Lake Michigan (boat)</td><td>Lake trout continue to be caught — cast or troll near breakwalls at Port of Indiana, Hammond, Michigan City, and East Chicago, or the Indiana Shoals structure by the Gong; blade baits, jigging spoons, or jig-and-plastic combos. Smallmouth on the fall feedbag as temps cool. Perch fishing has picked up. Keep fish caught deeper than 40 feet — barotrauma kills many released from deep water. The Michigan City buoy is recovered for the season.</td><td>Dec 11, 2026</td></tr>
<tr><td>Lake Michigan (shore)</td><td>A few lake trout and whitefish from the piers — small chunks of skein or single eggs on the bottom for whitefish; blade baits, swimbaits, and spoons for the lake trout. With recent rains, a few chrome steelhead are around, and the odd brown trout; casting spoons in orange, gold, silver, blue, or green.</td><td>Dec 11, 2026</td></tr>
<tr><td>Lake Michigan tributaries (Trail Creek, Little Calumet River, Salt Creek)</td><td>With recent rains, a good push of winter-run steelhead came in — decent numbers in all the streams, including Deep River. Try skein or small spawn bags, or spinners worked slowly through deeper runs and holes. Fall fingerling coho and steelhead were recently stocked in Trail Creek, Salt Creek, and East Branch Little Calumet — if you are catching a lot of smolts, move on and handle them with care; they are the future of the fishery.</td><td>Dec 11, 2026</td></tr>
<tr><td>Lake Monroe</td><td>Water temps are down and courtesy docks are pulled or being pulled. The latest Corps temperature and dissolved-oxygen profile showed good oxygen to the bottom. Largemouth bass and crappie anglers continue to do very well in the cooler water; baitfish are schooling shallow, so look for gamefish up shallow near structure. Wear a life vest in a boat — hypothermia is a real risk now.</td><td>Dec 6, 2026</td></tr>
<tr><td>Northern Indiana musky lakes (Webster, Barbee Chain, Bruce, Tippy Chain)</td><td>Fall offers some of the year's best trophy musky chances — baitfish consolidating, water temperatures stabilizing, fish over 40 inches possible. Deeper edges, remaining green vegetation, transitional structure, large baits.</td><td>Dec 11, 2026</td></tr>
<tr><td>Shadyside Lake</td><td>Hybrid striped bass survey: higher abundance in the north basin, largest over 30 inches and 13 pounds. Chicken livers or baits that mimic shad; quality channel catfish also seen.</td><td>Oct 7, 2026</td></tr>
<tr><td>Clare Lake (Huntington)</td><td>Anglers reporting hybrid striped bass on live bait on the bottom.</td><td>Nov 12, 2026</td></tr>
<tr><td>West Lakes Chain</td><td>Decent numbers of largemouth and smallmouth bass.</td><td>Nov 13, 2026</td></tr>
<tr><td>Roush Reservoir</td><td>Crappie fishing good, with success targeting woody structures.</td><td>Nov 13, 2026</td></tr>
<tr><td>Sylvan Lake</td><td>Consistent largemouth, bluegill, and crappie; largemouth holding around remaining weed edges and docks; bluegill steady on deeper weedlines.</td><td>Nov 18, 2026</td></tr>
</table>
<h2>River flows — USGS gauges, December 28, 2026</h2>
<p>Instantaneous USGS readings from the morning of December 28 (8:30–8:45 AM Eastern). Flow is in cubic feet per second (cfs). Gage height is relative to each gauge's own datum, so it is not comparable across rivers. Water temperature is shown only where the gauge reports a current reading.</p>
<table>
<tr><th>River (gauge)</th><th>Flow</th><th>Gage height</th><th>Water temp</th><th>Time</th></tr>
<tr><td>St. Joseph River at Elkhart</td><td>3,300 cfs</td><td>19.60 ft</td><td>&mdash;</td><td>8:30 AM</td></tr>
<tr><td>Trail Creek at Michigan City</td><td>61.6 cfs</td><td>2.26 ft</td><td>38.5&deg;F</td><td>8:30 AM</td></tr>
<tr><td>Little Calumet River at Porter</td><td>80.1 cfs</td><td>3.89 ft</td><td>&mdash;</td><td>8:45 AM</td></tr>
<tr><td>Wabash River at Lafayette</td><td>8,640 cfs</td><td>6.80 ft</td><td>&mdash;</td><td>8:30 AM</td></tr>
<tr><td>White River at Indianapolis</td><td>2,700 cfs</td><td>5.16 ft</td><td>42.6&deg;F</td><td>8:45 AM</td></tr>
<tr><td>Tippecanoe River near Delphi</td><td>1,810 cfs</td><td>3.59 ft</td><td>&mdash;</td><td>8:45 AM</td></tr>
<tr><td>Maumee River at New Haven</td><td>3,000 cfs</td><td>8.07 ft</td><td>&mdash;</td><td>8:30 AM</td></tr>
<tr><td>Eel River near Logansport</td><td>1,130 cfs</td><td>4.59 ft</td><td>&mdash;</td><td>8:45 AM</td></tr>
<tr><td>Mississinewa River at Marion</td><td>517 cfs</td><td>2.06 ft</td><td>&mdash;</td><td>8:45 AM</td></tr>
<tr><td>Patoka River at Winslow</td><td>1,830 cfs</td><td>19.08 ft</td><td>&mdash;</td><td>8:30 AM</td></tr>
<tr><td>Cedar Creek near Cedarville</td><td>335 cfs</td><td>2.42 ft</td><td>&mdash;</td><td>8:30 AM</td></tr>
</table>
<h2>What we don't know this week</h2>
<p>The DNR table covers 11 waters. It has <strong>no fresh report</strong> this week for Brookville Lake, Lake Wawasee, Lake Maxinkuckee, Geist Reservoir, Eagle Creek Reservoir, Salamonie Lake, Mississinewa Lake, Hardy Lake, Lake Lemon, the Wabash, White, Tippecanoe, Maumee, and Eel rivers, or the stocked-trout waters — silent does not mean slow, it means the DNR has not reported on them. Several entries above are weeks old (Shadyside October 7, the November lake entries) — treat them as the latest word, not today's conditions. No current reading was available from the Salt Creek gauge. And with changing weather and the delay between reports reaching the DNR and reaching this page, ice reports in particular may be unreliable — the DNR says so itself.</p>
<h2>How this report is built</h2>
<p>Two sources, both public: the Indiana DNR's <a href="https://www.in.gov/dnr/fish-and-wildlife/fishing/indiana-fishing-reports" target="_blank" rel="noopener">Indiana Fishing Reports</a> table, and the USGS National Water Information System's instantaneous gauge values. The DNR's own caveat applies — staff collect reports as time permits, winter updates come less often, and a report is a snapshot, not a promise. This page refreshes weekly: the DNR table is re-read, the gauges are re-pulled, the checked date moves, and anything the DNR has not updated stays dated as it was. Nothing here is invented, and a week with no new DNR report will say so plainly.</p>
<p class="golinks">Plan the trip: <a href="lakes.html">Indiana fishing lakes</a> &middot; <a href="rivers.html">Indiana rivers &amp; creeks</a> &middot; <a href="species.html">Fish species &amp; limits</a> &middot; <a href="trout-stocking-indiana.html">Trout stocking</a> &middot; <a href="fishing-tournaments-indiana.html">2027 tournaments</a> &middot; <a href="winter-fishing-indiana-2026-27.html">Indiana winter fishing 2026&ndash;27</a> &middot; <a href="article-ice-fishing-indiana.html">Ice fishing &amp; first-ice watch</a> &middot; <a href="first-trip.html">First trip &mdash; license &amp; kit</a></p>
<p class="meta">Sources: Indiana DNR Indiana Fishing Reports page, latest update December 11, 2026, checked December 28, 2026; USGS National Water Information System instantaneous values, December 28, 2026, morning readings. Refreshes weekly.</p>"""
    return prose_page("Where to fish", "Indiana fishing report: what's biting this week",
                      "What the DNR is reporting on Indiana waters this week — steelhead trickling into the St. Joseph, crappie very good on Monroe, muskies on the northern lakes — plus USGS river flows. Checked December 28, 2026.",
                      prose)

def seasonal_calendar_body():
    prose = """<h2>When to fish what, in Indiana</h2>
<p>One page for the whole year &mdash; the runs, spawns and peaks that decide a trip. Seasons shift with the weather: a warm March pulls the crappie spawn early, a cold spring delays it. Limits below are the 2026&ndash;27 guide as reported by sources citing DNR &mdash; <strong>always confirm the current limits in the official DNR Fishing Regulation Guide before you fish.</strong> For what is actually biting right now, see <a href="fishing-report-indiana.html">this week's Indiana fishing report</a>.</p>
<table class="costs">
<thead><tr><th>Month</th><th>What's biting</th><th>Where</th></tr></thead>
<tbody>
<tr><td><strong>January</strong></td><td>Ice fishing for crappie; winter-run steelhead; inland trout streams are catch-and-release only (Jan 1&ndash;Apr 14)</td><td>Salamonie Lake (late Dec&ndash;late Feb); St. Joseph River and Lake Michigan tributaries</td></tr>
<tr><td><strong>February</strong></td><td>Ice crappie continues at Salamonie; winter-run steelhead (Oct 15&ndash;Apr 15)</td><td>Salamonie Lake; St. Joseph River, Trail Creek, Little Calumet, Salt Creek</td></tr>
<tr><td><strong>March</strong></td><td>Walleye run builds, peaking March&ndash;April; winter steelhead still running; crappie staging for the spring spawn</td><td>Maumee River at Hosey Dam; Lake Michigan tributaries; Monroe, Patoka, Salamonie</td></tr>
<tr><td><strong>April</strong></td><td>Spring walleye (Apr&ndash;May); crappie spawn begins; inland trout streams open 6 a.m. on the last Saturday in April; smallmouth waking up in the rivers</td><td>Brookville, Mississinewa, Maumee, Tippecanoe tailwaters; Brookville tailwater for trout</td></tr>
<tr><td><strong>May</strong></td><td>Crappie spawn peak in shallow brush; largemouth bass on beds; smallmouth spring peak in the rivers; bluegill spawn begins late in the month</td><td>Monroe, Patoka, Salamonie, Eagle Creek; Sugar Creek, Tippecanoe, White River</td></tr>
<tr><td><strong>June</strong></td><td>Bluegill spawn through summer; channel catfish on summer nights; smallmouth rivers typically wadeable June&ndash;October</td><td>Statewide lakes and ponds; Wabash and White rivers; Sugar Creek, Tippecanoe</td></tr>
<tr><td><strong>July</strong></td><td>Summer-run (Skamania) steelhead enter the tributaries (Jul 1&ndash;Mar 31); catfish nights; bluegill all summer; bass on weed edges and docks</td><td>Lake Michigan tributaries; Wabash, Monroe, Patoka; statewide lakes</td></tr>
<tr><td><strong>August</strong></td><td>Catfish still the night game; bluegill; smallmouth streams run low and clear &mdash; wade quietly, the fish are wary</td><td>Wabash and White rivers; Sugar Creek, Tippecanoe, Blue River</td></tr>
<tr><td><strong>September</strong></td><td>Peak smallmouth on the Tippecanoe (Sept&ndash;Oct); fall walleye feed begins (Sept&ndash;Oct); muskie fall window opens; fall feed-up on the smallmouth streams</td><td>Tippecanoe River; Brookville, Mississinewa; Sugar Creek, White River</td></tr>
<tr><td><strong>October</strong></td><td>Tippecanoe smallmouth peak continues; walleye fall feed; muskie best trophy window; winter-run steelhead season opens Oct 15; fall walleye on the Maumee &mdash; a second, less-crowded season</td><td>Tippecanoe River; Brookville; Lake Michigan tributaries; Maumee River</td></tr>
<tr><td><strong>November</strong></td><td>Muskie fall window; walleye; steelhead &mdash; both runs in the tributaries; crappie moving deep</td><td>Brookville, Patoka; Lake Michigan tributaries; Monroe, Salamonie</td></tr>
<tr><td><strong>December</strong></td><td>Ice fishing starts late in the month at Salamonie; steelhead; stream trout catch-and-release starts Jan 1 (through Apr 14); inland lakes stay open</td><td>Salamonie Lake; St. Joseph River and Lake Michigan tributaries; Brookville tailwater</td></tr>
</tbody>
</table>
<h2>The rules that don't change with the season</h2>
<p>Black bass: 5 a day combined, 14-inch minimum on lakes, 12&ndash;15 inch slot protected on rivers (Patoka: 15-inch minimum). Crappie: 25 a day, no size limit statewide, 9-inch minimum at Hardy and Dogwood lakes only. Walleye: 6 a day combined walleye/sauger/saugeye, 14-inch minimum south of SR 26, 16-inch north. Muskie: 1 a day, 36-inch minimum. Trout &amp; salmon aggregate: 5 a day, 14-inch minimum, trout/salmon stamp required. Possession limit statewide is twice the daily bag. A fishing license is required at 18+ &mdash; resident annual $23, nonresident $60, 1-day $10/$15 &mdash; see <a href="first-trip.html">your first trip</a> for the full list.</p>
<p class="golinks">Season guides: <a href="article-fall-fishing-indiana.html">Fall fishing</a> &middot; <a href="article-spring-crappie-indiana.html">Spring crappie</a> &middot; <a href="article-largemouth-bass-indiana.html">Largemouth bass</a> &middot; <a href="lake-michigan-pier-fishing-indiana.html">Lake Michigan pier fishing</a> &middot; <a href="maumee-river.html">Maumee River</a> &middot; <a href="lakes.html">Indiana fishing lakes</a> &middot; <a href="species.html">Fish species &amp; limits</a></p>"""
    return prose_page("When to fish", "Indiana fishing seasons: what bites, month by month",
                      "The whole Indiana fishing year on one page &mdash; walleye runs, crappie spawns, smallmouth peaks, steelhead runs and ice fishing, month by month.",
                      prose)

def trivia_body():
    return """<section>
        <p class="eyebrow">Daily game</p>
        <h1 class="pagetitle">Indiana Fishing Trivia</h1>
        <p class="lede">One Indiana fishing question a day. Pick an answer, see the story behind it, and keep your streak alive &mdash; a new question lands at midnight Eastern.</p>
        <img class="spotimg" src="family-fishing.jpg" width="1200" height="802" alt="Anglers fishing from a wooden pier over a pond, one lifting a net" />
        <p class="photocredit">Photo: fishing from a pond pier &mdash; public domain, via Wikimedia Commons.</p>
        <div id="trivia" style="background:#eef6f3;border:1px solid #cfe3da;border-radius:12px;padding:18px;margin:18px 0">
          <p class="meta" id="tdate"></p>
          <h2 id="tq" style="margin-top:6px"></h2>
          <div id="tchoices"></div>
          <p id="tresult" aria-live="polite" style="font-weight:700"></p>
          <p id="texplain"></p>
          <p id="tnext"></p>
          <p><button class="btn" id="tshare" type="button" style="display:none">Share my result</button></p>
          <p class="meta" id="tscore"></p>
        </div>
        <h2>Keep exploring</h2>
        <p>Gear up for the answer: <a href="gear.html">Indiana fishing gear guides</a> &middot; <a href="lakes.html">12 verified Indiana lake guides</a> &middot; <a href="fishing-report-indiana.html">This week&rsquo;s fishing report</a> &middot; <a href="article-ice-fishing-indiana.html">First-ice watch</a></p>
        <p class="meta">Questions come from facts verified in this directory&rsquo;s guides. Fishing rules change &mdash; confirm limits in the current Indiana DNR Fishing Regulation Guide.</p>
      </section>
      <script>
      var QS=[
       {q:"Which is Indiana's largest inland lake?",c:["Patoka Lake","Monroe Lake","Brookville Lake","Lake Wawasee"],a:1,e:"Monroe Lake covers 10,750 acres southeast of Bloomington.",u:"monroe-lake.html",n:"Read the Monroe Lake guide"},
       {q:"Which is Indiana's largest natural lake?",c:["Lake Maxinkuckee","Geist Reservoir","Lake Wawasee","Morse Reservoir"],a:2,e:"Lake Wawasee covers 3,410 acres near Syracuse.",u:"wawasee-lake.html",n:"Read the Lake Wawasee guide"},
       {q:"Patoka Lake has a lake-specific minimum length for largemouth bass. What is it?",c:["12 inches","14 inches","15 inches","18 inches"],a:2,e:"Patoka's largemouth minimum is 15 inches.",u:"patoka-lake.html",n:"Read the Patoka Lake guide"},
       {q:"How many acres is Lake Maxinkuckee, Indiana's second-largest natural lake?",c:["1,350","1,910","3,410","8,800"],a:1,e:"Maxinkuckee is 1,910 acres near Culver, with one free public ramp.",u:"maxinkuckee-lake.html",n:"Read the Maxinkuckee guide"},
       {q:"Eagle Creek Reservoir in Indianapolis has a horsepower limit of what?",c:["10 hp","25 hp","50 hp","No limit"],a:0,e:"Eagle Creek is a 10-horsepower lake, which keeps it quiet.",u:"eagle-creek-reservoir.html",n:"Read the Eagle Creek guide"},
       {q:"Brookville Lake is best known statewide for which stocked fish?",c:["Steelhead","Walleye","Sauger","Rainbow trout only"],a:1,e:"Brookville is Indiana's premier walleye lake, with muskie stocked since 1974.",u:"brookville-lake.html",n:"Read the Brookville Lake guide"},
       {q:"The Maumee River's famous spring run in Indiana is mainly for which fish?",c:["Muskie","Walleye","Blue catfish","Northern pike"],a:1,e:"The Maumee walleye run pushes up from Lake Erie each spring past Hosey Dam.",u:"maumee-river.html",n:"Read the Maumee River guide"},
       {q:"How long is Indiana's Tippecanoe River?",c:["62 miles","112 miles","182 miles","362 miles"],a:2,e:"The Tippecanoe runs 182 miles from Winamac to Lafayette.",u:"tippecanoe-river.html",n:"Read the Tippecanoe guide"},
       {q:"Sauger below the Ohio River dams have what minimum length in Indiana?",c:["10 inches","12 inches","14 inches","15 inches"],a:2,e:"Indiana sauger must be at least 14 inches.",u:"article-sauger-indiana.html",n:"Read the sauger guide"},
       {q:"About how many trout does the Indiana DNR stock in a year?",c:["5,200","25,000","52,000","120,000"],a:2,e:"About 52,000 trout go into 37 waters across 22 counties.",u:"trout-stocking-indiana.html",n:"See where trout are stocked"},
       {q:"How many Free Fishing Days does Indiana offer residents each year?",c:["Two","Four","Seven","Ten"],a:1,e:"Four days a year, residents fish public water without a license.",u:"free-fishing-days-indiana.html",n:"Check Free Fishing Days"},
       {q:"Which river is Indiana's premier smallmouth river?",c:["Wabash River","White River","Tippecanoe River","Maumee River"],a:2,e:"The Tippecanoe's riffles and Oakdale Dam tailwater lead the state for smallmouth.",u:"tippecanoe-river.html",n:"Read the Tippecanoe guide"},
       {q:"Geist Reservoir, the metro bass lake, sits by which community?",c:["Culver","Fishers","French Lick","Syracuse"],a:1,e:"Geist is 1,890 acres at Fishers, northeast of Indianapolis.",u:"geist-reservoir.html",n:"Read the Geist guide"},
       {q:"Morse Reservoir near Cicero and Noblesville covers about how many acres?",c:["750","1,500","3,410","5,260"],a:1,e:"Morse is about 1,500 acres, with bank fishing at Morse Park.",u:"morse-reservoir.html",n:"Read the Morse guide"},
       {q:"Steelhead anglers in Indiana also need which stamp?",c:["Trout/salmon stamp","Migratory bird stamp","Lake stamp","No stamp ever"],a:0,e:"A trout/salmon stamp is required in addition to a fishing license.",u:"article-steelhead-indiana.html",n:"Read the steelhead guide"},
       {q:"Which lake is Indiana's second-largest reservoir?",c:["Monroe Lake","Patoka Lake","Brookville Lake","Geist Reservoir"],a:1,e:"Patoka is 8,800 acres near French Lick, second only to Monroe.",u:"patoka-lake.html",n:"Read the Patoka guide"},
       {q:"The White River runs about how many miles through Indiana?",c:["182","240","362","510"],a:2,e:"The White River is 362 miles of smallmouth and catfish water.",u:"white-river.html",n:"Read the White River guide"},
       {q:"Monroe Lake's famous spring bank-fishing spot for crappie is where?",c:["Hosey Dam","Paynetown causeway","Oakdale Dam","Morse Park"],a:1,e:"The Paynetown causeway is Monroe's spring crappie hotspot.",u:"monroe-lake.html",n:"Read the Monroe guide"},
       {q:"Which fish stacks below Ohio River dams all winter?",c:["Sauger","Muskie","Bluegill","Yellow perch"],a:0,e:"Sauger stack in the tailwaters below the Ohio River dams in winter.",u:"article-sauger-indiana.html",n:"Read the sauger guide"},
       {q:"Trail Creek steelhead run near which Lake Michigan city?",c:["Portage","Michigan City","Gary","South Bend"],a:1,e:"Trail Creek meets Lake Michigan at Michigan City.",u:"article-steelhead-indiana.html",n:"Read the steelhead guide"}
      ];
      var now=new Date(), et=new Date(now.toLocaleString("en-US",{timeZone:"America/New_York"}));
      var day=Math.floor(Date.UTC(et.getFullYear(),et.getMonth(),et.getDate())/86400000);
      var item=QS[((day%QS.length)+QS.length)%QS.length];
      var key="hfd-trivia-"+et.getFullYear()+"-"+(et.getMonth()+1)+"-"+et.getDate();
      document.getElementById("tdate").textContent="Today's question \\u00b7 "+et.toLocaleDateString("en-US",{weekday:"long",month:"long",day:"numeric",year:"numeric"});
      document.getElementById("tq").textContent=item.q;
      var box=document.getElementById("tchoices"), saved=null;
      try{saved=JSON.parse(localStorage.getItem(key)||"null");}catch(e){}
      function stats(){try{return JSON.parse(localStorage.getItem("hfd-trivia-stats")||'{"played":0,"correct":0,"streak":0,"last":0}');}catch(e){return{played:0,correct:0,streak:0,last:0};}}
      function showScore(){var s=stats();document.getElementById("tscore").textContent="Score: "+s.correct+" correct of "+s.played+" played \\u00b7 streak "+s.streak+" day"+(s.streak===1?"":"s");}
      function reveal(pick,record){
        var btns=box.querySelectorAll("button");
        btns.forEach(function(b,i){b.disabled=true;if(i===item.a){b.style.background="#1d6b4f";b.style.color="#fff";}else if(i===pick){b.style.background="#a33";b.style.color="#fff";}});
        var right=pick===item.a;
        document.getElementById("tresult").textContent=right?"Correct!":"Not quite \\u2014 the answer is "+item.c[item.a]+".";
        document.getElementById("texplain").textContent=item.e;
        document.getElementById("tnext").innerHTML='<a href="'+item.u+'">'+item.n+' \\u2192</a> \\u00b7 Come back tomorrow for a new question.';
        var sh=document.getElementById("tshare");sh.style.display="";
        sh.onclick=function(){var s=stats();var txt="Indiana Fishing Trivia: I got today's question "+(right?"right":"wrong")+" (streak "+s.streak+"). Can you beat it? https://hoosier-fishing-directory.vercel.app/daily-trivia.html";
          if(navigator.share){navigator.share({title:"Indiana Fishing Trivia",text:txt});}
          else if(navigator.clipboard){navigator.clipboard.writeText(txt);sh.textContent="Copied \\u2014 paste it anywhere";}};
        if(record){var s=stats();s.played++;if(right)s.correct++;s.streak=(right?(s.last===day-1?s.streak+1:1):0);s.last=day;
          try{localStorage.setItem("hfd-trivia-stats",JSON.stringify(s));localStorage.setItem(key,JSON.stringify({pick:pick}));}catch(e){}}
        showScore();
      }
      item.c.forEach(function(choice,i){var b=document.createElement("button");b.type="button";b.className="btn";b.textContent=choice;
        b.style.cssText="display:block;width:100%;text-align:left;margin:8px 0;padding:12px 14px";
        b.onclick=function(){reveal(i,true);};box.appendChild(b);});
      if(saved&&typeof saved.pick==="number"){reveal(saved.pick,false);}else{showScore();}
      </script>"""


PAGES = [
    {"id": "home", "url": "index.html", "label": "Home",
     "title": "Hoosier Fishing Directory | Indiana Fishing Lakes, Rivers & Gear",
     "blurb": "Indiana fishing in one place: 12 lakes, 9 rivers and creeks, 10 fish species, and beginner gear guides with prices dated to the day they were checked.",
     "keys": "home fishing indiana lakes rivers"},
    {"id": "daily-trivia", "url": "daily-trivia.html", "label": "Daily Trivia",
     "title": "Indiana Fishing Trivia: One Question a Day | Hoosier Fishing Directory",
     "blurb": "One Indiana fishing question a day &mdash; lakes, rivers, species and rules. Pick an answer, keep your streak, share your result.",
     "keys": "trivia game quiz daily question indiana fishing"},
    {"id": "lakes", "url": "lakes.html", "label": "Lakes",
     "title": "Indiana Fishing Lakes: 12 Verified Lakes with Ramps & Species | Hoosier Fishing Directory",
     "blurb": "Twelve verified Indiana fishing lakes &mdash; Monroe, Patoka, Brookville, Geist, Eagle Creek, Wawasee and more &mdash; with species, boat ramps, shore access and places to stay.",
     "keys": "lakes monroe patoka brookville geist eagle creek wawasee"},
    {"id": "best-lakes", "url": "best-fishing-lakes-indiana.html", "label": "None",
     "title": "Best Fishing Lakes in Indiana, Ranked: 12 Verified Lakes | Hoosier Fishing Directory",
     "blurb": "The 12 Indiana fishing lakes this directory has verified, ranked by size, species, access and shore fishing — with a comparison table and answers to the questions anglers actually ask.",
     "keys": "best lakes indiana ranked monroe patoka brookville walleye crappie"},
    {"id": "find-a-spot", "url": "find-a-spot.html", "label": "Find a Spot",
     "title": "Find Your Fishing Spot in Indiana: Filter by Fish, Region & Access | Hoosier Fishing Directory",
     "blurb": "Find where to fish in Indiana — filter 12 lakes and 9 rivers by species, region, boat or shore access, and nearby city. No account, no map app.",
     "keys": "find fishing spot near me indianapolis fort wayne south bend walleye crappie shore"},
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
    {"id": "article-biggest-tournaments", "url": "article-biggest-fishing-tournaments-indiana-2027.html", "label": "None",
     "title": "Indiana's Biggest Fishing Tournaments in 2027: $22,000 First Place | Hoosier Fishing Directory",
     "blurb": "Indiana's largest 2027 fishing tournaments ranked: MLF BFL $22,000 first place, King Kat catfish at Evansville, Hoosier Open, Slab Masters crappie, kayak championship. Checked Dec 28, 2026.",
     "keys": "biggest largest fishing tournaments indiana 2027 mlf bfl phoenix king kat catfish evansville hoosier open slab masters crappie kayak muskie classic bass federation prize money entry"},
    {"id": "article-bluegill", "url": "article-bluegill-indiana.html", "label": "None",
     "title": "Bluegill in Indiana: Winter Schools, Spring Beds & the No-Limit Rule | Hoosier Fishing Directory",
     "blurb": "Indiana's most fished fish: deep winter schools, May bedding colonies at 65 degrees, the northern lakes that grow hand-size bluegill, and the unlimited statewide limit with four exceptions.",
     "keys": "bluegill indiana sunfish panfish wawasee maxinkuckee big long clear sylvan bedding spawn bobber red worms bee moth limits redear jc murphey"},
    {"id": "article-sauger", "url": "article-sauger-indiana.html", "label": "None",
     "title": "Sauger in Indiana: Winter Fishing Below the Ohio River Dams | Hoosier Fishing Directory",
     "blurb": "Sauger stack below the Ohio River dams all winter. Markland, McAlpine, Cannelton, Newburgh and J.T. Myers access, jigging tactics, and the 14-inch limit.",
     "keys": "sauger indiana ohio river winter dams markland mcalpine falls of the ohio cannelton newburgh jt myers jigging tailwater"},
    {"id": "article-steelhead", "url": "article-steelhead-indiana.html", "label": "None",
     "title": "Steelhead in Indiana: Trail Creek, St. Joseph & Winter Runs | Hoosier Fishing Directory",
     "blurb": "While the reservoirs ice over, chrome steelhead push up Trail Creek and the St. Joseph River. Public access, spawn bags, and the $11 trout/salmon stamp.",
     "keys": "steelhead indiana trail creek michigan city st joseph river winter run skamania spawn bag trout salmon stamp lake michigan"},
    {"id": "article-winter", "url": "article-winter-fishing-indiana.html", "label": "None",
     "title": "Winter Fishing in Indiana: Where to Go When the Water Gets Cold | Hoosier Fishing Directory",
     "blurb": "The boats come out, the crowds go home, and the fish keep eating. Where Indiana fishing stays good all winter.",
     "keys": "winter fishing ice crappie walleye cold"},
    {"id": "article-ice-fishing", "url": "article-ice-fishing-indiana.html", "label": "None",
     "title": "Ice Fishing in Indiana: Where to Go, What to Catch, and How to Stay Safe on the Ice | Hoosier Fishing Directory",
     "blurb": "Hard-water season runs late December through February in northern Indiana. The lakes that freeze, the panfish and pike under the ice, and the safety rules that come first.",
     "keys": "ice fishing indiana wawasee maxinkuckee bluegill crappie perch pike safety 4 inches"},
    {"id": "article-bass-lures", "url": "article-best-bass-lures-indiana.html", "label": "None",
     "title": "Best Bass Lures for Indiana Lakes | Hoosier Fishing Directory",
     "blurb": "Two kinds of Indiana water, two kinds of cover — timber down south, weeds up north. Match the lure to the cover and the season.",
     "keys": "bass lures senko crankbait jig spinnerbait topwater"},
    {"id": "article-largemouth-bass", "url": "article-largemouth-bass-indiana.html", "label": "None",
     "title": "Largemouth Bass in Indiana: Where, When, and How to Catch Them | Hoosier Fishing Directory",
     "blurb": "Indiana's most popular game fish, lake by lake and season by season — where the big ones live, what changes when the water turns cold, and the limits that apply.",
     "keys": "largemouth bass indiana monroe patoka wawasee geist eagle creek december bass limits"},
    {"id": "article-crappie", "url": "article-crappie-indiana.html", "label": "None",
     "title": "Crappie in Indiana: Where, When, and How to Catch Them | Hoosier Fishing Directory",
     "blurb": "Indiana's most generous bag limit and its most social panfish — black and white crappie, lake by lake and season by season, from the spring spawn to ice fishing at Salamonie.",
     "keys": "crappie indiana black white salamonie mississinewa monroe patoka jig bobber ice fishing limits"},
    {"id": "article-catfish", "url": "article-catfish-indiana.html", "label": "None",
     "title": "Catfish in Indiana: Where, When, and How to Catch Them | Hoosier Fishing Directory",
     "blurb": "Three species, one state full of catfish water — channel cats everywhere, flatheads in the big rivers at night, and blue cats in the Ohio River. Where to find them, what to feed them, and the limits that apply.",
     "keys": "catfish indiana channel flathead blue ohio river wabash white river turtle creek cut bait limits"},
    {"id": "article-smallmouth-bass", "url": "article-smallmouth-bass-indiana.html", "label": "None",
     "title": "Smallmouth Bass in Indiana: Where, When, and How to Catch Them | Hoosier Fishing Directory",
     "blurb": "Indiana's river bass — the hardest-fighting fish in the state, from the Tippecanoe's riffles to Brookville's rocky points. Where to find them, what to throw, and the limits that apply.",
     "keys": "smallmouth bass indiana tippecanoe brookville monroe white river wabash tube jig ned rig river slot limits"},
    {"id": "article-walleye", "url": "article-walleye-indiana.html", "label": "None",
     "title": "Walleye in Indiana: Where, When, and How to Catch Them | Hoosier Fishing Directory",
     "blurb": "Indiana's night fish — the low-light hunter behind the state's most storied record tie. Brookville Lake grows them, the Tippecanoe and Maumee rivers run them, and December is still a walleye month.",
     "keys": "walleye indiana brookville tippecanoe maumee hosey dam oakdale saugeye sauger jig blade bait limits"},
    {"id": "article-spring-crappie", "url": "article-spring-crappie-indiana.html", "label": "None",
     "title": "Spring Crappie Fishing in Indiana | Hoosier Fishing Directory",
     "blurb": "The spawn pulls scattered crappie into shallow, reachable cover — and for a few weeks a year, the bank angler can keep up with the boat.",
     "keys": "spring crappie spawn monroe patoka salamonie jig bobber"},
    {"id": "article-fall-fishing", "url": "article-fall-fishing-indiana.html", "label": "None",
     "title": "Fall Fishing in Indiana: Walleye, Muskie, and Bass | Hoosier Fishing Directory",
     "blurb": "Cooling water, schooling baitfish, and empty ramps. Fall is when Indiana's walleye, muskie, and bass all feed hard at once.",
     "keys": "fall fishing walleye muskie bass brookville tippecanoe"},
    {"id": "best-fishing-line", "url": "best-fishing-line.html", "label": "None",
     "title": "Best Fishing Line for Indiana Fishing | Hoosier Fishing Directory",
     "blurb": "Five lines for Indiana lakes and rivers — mono, fluorocarbon, braid, copolymer and a budget spool.",
     "keys": "best fishing line mono fluorocarbon braid indiana"},
    {"id": "best-tackle-box", "url": "best-tackle-box.html", "label": "None",
     "title": "Best Tackle Box for Indiana Fishing | Hoosier Fishing Directory",
     "blurb": "Five ways to carry tackle — a hard box, a soft bag, a backpack, a two-tier tray system and a budget box.",
     "keys": "best tackle box indiana plano kastking"},
    {"id": "monroe-lake", "url": "monroe-lake.html", "label": "None",
     "title": "Monroe Lake Fishing Guide: Ramps, Species & Shore Access | Hoosier Fishing Directory",
     "blurb": "Monroe Lake fishing guide &mdash; Indiana's largest inland lake, 10,750 acres, crappie, bass, catfish, walleye and hybrid stripers, 9&ndash;11 ramps and the Paynetown causeway in spring.",
     "keys": "monroe lake fishing guide paynetown causeway crappie"},
    {"id": "patoka-lake", "url": "patoka-lake.html", "label": "None",
     "title": "Patoka Lake Fishing Guide: Ramps, Species & the 15-Inch Bass Rule | Hoosier Fishing Directory",
     "blurb": "Patoka Lake fishing guide &mdash; Indiana's second-largest reservoir, 8,800 acres, bass, crappie, catfish, stocked walleye and hybrid stripers, 10 concrete ramps.",
     "keys": "patoka lake fishing guide french lick newton-stewart"},
    {"id": "monroe-vs-patoka", "url": "monroe-vs-patoka-lake.html", "label": "None",
     "title": "Monroe Lake vs Patoka Lake: Which Indiana Lake Should You Fish? | Hoosier Fishing Directory",
     "blurb": "Monroe Lake vs Patoka Lake &mdash; Indiana's two biggest reservoirs head to head: 10,750 vs 8,800 acres, ramps, fees, species, shore access, and which lake fits your trip.",
     "keys": "monroe vs patoka lake comparison which lake indiana fishing"},
    {"id": "brookville-lake", "url": "brookville-lake.html", "label": "None",
     "title": "Brookville Lake Fishing Guide: Walleye, Muskie & Tailwater Trout | Hoosier Fishing Directory",
     "blurb": "Brookville Lake fishing guide &mdash; Indiana's premier walleye lake, 5,260 acres, stocked muskie since 1974, white bass, and a trout fishery below the dam.",
     "keys": "brookville lake fishing guide walleye muskie tailwater trout"},
    {"id": "wawasee-lake", "url": "wawasee-lake.html", "label": "None",
     "title": "Lake Wawasee Fishing Guide: Bass, Pike & Panfish on Indiana's Largest Natural Lake | Hoosier Fishing Directory",
     "blurb": "Lake Wawasee fishing guide &mdash; Indiana's largest natural lake, 3,410 acres near Syracuse, largemouth bass, northern pike, bluegill, redear and yellow perch, one free public ramp.",
     "keys": "lake wawasee fishing guide syracuse bass pike bluegill"},
    {"id": "wabash-river", "url": "wabash-river.html", "label": "None",
     "title": "Wabash River Fishing Guide: Trophy Flatheads, Walleye & Smallmouth | Hoosier Fishing Directory",
     "blurb": "Wabash River fishing guide &mdash; trophy flatheads at Davis Ferry Park, spring walleye and sauger, smallmouth in the rocky riffles of the upper river.",
     "keys": "wabash river fishing guide davis ferry flathead catfish"},
    {"id": "tippecanoe-river", "url": "tippecanoe-river.html", "label": "None",
     "title": "Tippecanoe River Fishing Guide: Smallmouth, Walleye & Dam Tailwaters | Hoosier Fishing Directory",
     "blurb": "Tippecanoe River fishing guide &mdash; Indiana's premier smallmouth river, 182 miles, Oakdale Dam tailwater, September&ndash;October smallmouth peak.",
     "keys": "tippecanoe river fishing guide smallmouth oakdale dam"},
    {"id": "maxinkuckee-lake", "url": "maxinkuckee-lake.html", "label": "None",
     "title": "Lake Maxinkuckee Fishing Guide: Walleye, Bass & One Free Ramp | Hoosier Fishing Directory",
     "blurb": "Lake Maxinkuckee fishing guide &mdash; Indiana's second-largest natural lake, 1,910 acres near Culver, up to 86 feet deep, a growing walleye fishery and one free public ramp.",
     "keys": "lake maxinkuckee fishing guide culver walleye bass"},
    {"id": "geist-reservoir", "url": "geist-reservoir.html", "label": "None",
     "title": "Geist Reservoir Fishing Guide: Bass, Crappie & Docks near Indianapolis | Hoosier Fishing Directory",
     "blurb": "Geist Reservoir fishing guide &mdash; 1,890 acres at Fishers, dock bass, crappie around the bridges, catfish over 20 pounds, and the marina and Waterfront Park ramps.",
     "keys": "geist reservoir fishing guide fishers indianapolis bass docks"},
    {"id": "morse-reservoir", "url": "morse-reservoir.html", "label": "None",
     "title": "Morse Reservoir Fishing Guide: Ramps, Shore Spots & Species | Hoosier Fishing Directory",
     "blurb": "Morse Reservoir fishing guide &mdash; 1,500 acres near Cicero and Noblesville, bass, crappie, catfish and hybrid stripers, marina and park ramps, bank fishing at Morse Park &amp; Beach.",
     "keys": "morse reservoir fishing guide cicero noblesville bass crappie catfish hybrid striper ramps shore"},
    {"id": "eagle-creek-reservoir", "url": "eagle-creek-reservoir.html", "label": "None",
     "title": "Eagle Creek Reservoir Fishing Guide: Crappie, Catfish & Bass in Indianapolis | Hoosier Fishing Directory",
     "blurb": "Eagle Creek Reservoir fishing guide &mdash; 1,350 acres in Eagle Creek Park, Indianapolis, white crappie to 12 inches, channel catfish, largemouth bass, a 10-horsepower limit and a fishing pier.",
     "keys": "eagle creek reservoir fishing guide indianapolis crappie catfish bass 10 hp"},
    {"id": "white-river", "url": "white-river.html", "label": "None",
     "title": "White River Fishing Guide: Smallmouth, Catfish & Williams Dam | Hoosier Fishing Directory",
     "blurb": "White River fishing guide &mdash; 362 miles of smallmouth water through Indianapolis, Williams Dam on the East Fork, and trophy flatheads on summer nights.",
     "keys": "white river fishing guide smallmouth williams dam indianapolis catfish"},
    {"id": "st-joseph-river", "url": "st-joseph-river.html", "label": "None",
     "title": "St. Joseph River Fishing Guide: Steelhead, Salmon & Smallmouth | Hoosier Fishing Directory",
     "blurb": "St. Joseph River fishing guide &mdash; Indiana's Lake Michigan steelhead river, salmon and steelhead runs through South Bend and Mishawaka, plus smallmouth bass May to October.",
     "keys": "st joseph river fishing guide steelhead salmon south bend mishawaka smallmouth"},
    {"id": "maumee-river", "url": "maumee-river.html", "label": "None",
     "title": "Maumee River Fishing Guide: Walleye Run, Hosey Dam & Smallmouth | Hoosier Fishing Directory",
     "blurb": "Maumee River fishing guide &mdash; Indiana's best spring walleye run in Fort Wayne, Hosey Dam below Anthony Blvd, sauger, smallmouth and white bass on the 24-mile Indiana stretch.",
     "keys": "maumee river fishing guide fort wayne walleye hosey dam"},
    {"id": "rentals", "url": "canoe-kayak-rentals.html", "label": "None",
     "title": "Canoe & Kayak Rentals in Indiana: River Liveries & Lake Rentals | Hoosier Fishing Directory",
     "blurb": "Twelve verified Indiana canoe and kayak rentals — Whitewater River and Blue River liveries, White River and Tippecanoe floats, and hourly kayak rentals on Eagle Creek, Geist, Patoka and Maxinkuckee.",
     "keys": "canoe kayak rental indiana livery whitewater blue river white river tippecanoe eagle creek geist patoka"},
    {"id": "tournaments", "url": "fishing-tournaments-indiana.html", "label": "None",
     "title": "Indiana Fishing Tournaments: 2027 Calendar | Hoosier Fishing Directory",
     "blurb": "Indiana's 2027 bass tournament calendar — MLF Phoenix BFL, Hoosier Open, Indiana Bass Federation and the Fishers of Men weeknight series — with the lake and launch.",
     "keys": "indiana fishing tournaments 2027 bass bfl hoosier open ibf monroe patoka brookville wawasee calendar"},
    {"id": "free-fishing-days", "url": "free-fishing-days-indiana.html", "label": "None",
     "title": "Indiana Free Fishing Days: Fish Without a License | Hoosier Fishing Directory",
     "blurb": "Four days a year, Indiana residents can fish any public water without a license or trout stamp. The 2026 dates are past — the 2027 dates are not announced yet.",
     "keys": "free fishing days indiana dnr license free resident 2027"},
    {"id": "trout-stocking", "url": "trout-stocking-indiana.html", "label": "None",
     "title": "Indiana Trout Stocking: Where the DNR Stocks Trout | Hoosier Fishing Directory",
     "blurb": "The DNR stocks about 52,000 trout a year across 37 waters in 22 counties — rainbow trout in spring and fall, browns in May. Where they go, when they go in, and how to catch them.",
     "keys": "trout stocking indiana dnr rainbow brown pigeon river oliver lake brookville tailwater"},
    {"id": "fishing-report", "url": "fishing-report-indiana.html", "label": "None",
     "title": "Indiana Fishing Report: What's Biting This Week | Hoosier Fishing Directory",
     "blurb": "Indiana's weekly fishing report — what the DNR is reporting on each water, plus current USGS river flows. Checked December 14, 2026; where the DNR is silent, the page says so.",
     "keys": "indiana fishing report whats biting this week dnr monroe steelhead crappie river flows usgs"},
    {"id": "winter-hub", "url": "winter-fishing-indiana-2026-27.html", "label": "None",
     "title": "Indiana Winter Fishing 2026–27: Steelhead, First Ice & Sauger | Hoosier Fishing Directory",
     "blurb": "Indiana winter fishing 2026–27 — steelhead running in the Lake Michigan tributaries, first ice coming to the northern lakes, sauger below the Ohio River dams, trout streams catch-and-release through April 14, and the 2026–27 ice gear. Checked January 1, 2027.",
     "keys": "indiana winter fishing steelhead first ice sauger ohio river dams trout deadline 2026 2027"},
    {"id": "seasonal-calendar", "url": "seasonal-species-calendar.html", "label": "None",
     "title": "Indiana Fishing Seasons: What Bites, Month by Month | Hoosier Fishing Directory",
     "blurb": "The whole Indiana fishing year on one page &mdash; walleye runs, crappie spawns, smallmouth peaks, steelhead runs and ice fishing, month by month.",
     "keys": "fishing seasons indiana calendar month by month walleye crappie steelhead"},
    {"id": "lake-michigan-pier", "url": "lake-michigan-pier-fishing-indiana.html", "label": "None",
     "title": "Lake Michigan Pier Fishing in Indiana: Whitefish & Steelhead | Hoosier Fishing Directory",
     "blurb": "December pier fishing on Indiana's Lake Michigan shore — whitefish and lake trout off the Michigan City and Portage piers, chrome steelhead after rain, and the access rules. Checked December 12, 2026.",
     "keys": "lake michigan pier fishing indiana whitefish steelhead michigan city portage breakwall december"},
    {"id": "contact", "url": "contact.html", "label": "None",
     "title": "Contact | Hoosier Fishing Directory",
     "blurb": "How to reach the Hoosier Fishing Directory &mdash; corrections, missing lakes, gear questions.",
     "keys": "contact email"},
]

def plan_trip_block():
    """'Plan your trip' block (Dec 2, 2026, from competitor research: the
    DNR-link checklist every lake-guide site runs). Same block on all ten
    deep guides; all four DNR/license links verified live Dec 2, 2026."""
    return """<h2>Plan your trip</h2>
<p>Before you go: check the <a href="https://www.in.gov/dnr/fish-and-wildlife/fishing/indiana-fishing-reports" target="_blank" rel="noopener">Indiana DNR fishing reports</a> for the latest conditions, look up the lake on the <a href="https://www.in.gov/dnr/fish-and-wildlife/fishing/lake-depth-maps" target="_blank" rel="noopener">DNR depth-map archive</a>, and confirm size and bag limits in the current <a href="https://www.in.gov/dnr/fish-and-wildlife/fishing" target="_blank" rel="noopener">DNR fishing guide</a>. Licenses ($23 resident annual, $60 nonresident) are sold at <a href="https://gooutdoorsin.com/" target="_blank" rel="noopener">gooutdoorsin.com</a>, and stocking history is in the <a href="https://www.in.gov/dnr/fish-and-wildlife/fishing/indiana-fish-stocking" target="_blank" rel="noopener">DNR stocking database</a>.</p>
<p class="meta">Checked Dec 2, 2026. DNR links were live on that date; reports and stocking change through the season.</p>"""


def add_plan_trip(filename):
    """Inject the Plan Your Trip block into a built deep-guide page, right
    before its Source line. Runs after page() writes the file; the file is
    regenerated clean on every build, so this never double-inserts."""
    p = os.path.join(OUT, filename)
    html = read(p)
    marker = '<p class="meta">Source'
    if marker in html and "Plan your trip" not in html:
        html = html.replace(marker, plan_trip_block() + "\n" + marker, 1)
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        print("plan-trip added to", filename)


# Read-next blocks (Dec 11, 2026, overnight study: guides ended without one —
# cheapest bounce fix; 3-5 internal links + read-next). Per-guide related
# pages, injected before the Source line after Plan Your Trip.
READ_NEXT = {
    "monroe-lake.html": [
        ("monroe-vs-patoka-lake.html", "Monroe vs Patoka Lake, head to head"),
        ("patoka-lake.html", "Patoka Lake guide"),
        ("fishing-report-indiana.html", "Indiana fishing report"),
    ],
    "patoka-lake.html": [
        ("monroe-vs-patoka-lake.html", "Monroe vs Patoka Lake, head to head"),
        ("monroe-lake.html", "Monroe Lake guide"),
        ("fishing-report-indiana.html", "Indiana fishing report"),
    ],
    "brookville-lake.html": [
        ("article-walleye-indiana.html", "Walleye fishing in Indiana"),
        ("maumee-river.html", "Maumee River walleye run"),
        ("monroe-lake.html", "Monroe Lake guide"),
        ("fishing-report-indiana.html", "Indiana fishing report"),
    ],
    "wawasee-lake.html": [
        ("maxinkuckee-lake.html", "Lake Maxinkuckee guide"),
        ("winter-fishing-indiana-2026-27.html", "Winter fishing in Indiana 2026-27"),
        ("fishing-report-indiana.html", "Indiana fishing report"),
    ],
    "maxinkuckee-lake.html": [
        ("wawasee-lake.html", "Lake Wawasee guide"),
        ("winter-fishing-indiana-2026-27.html", "Winter fishing in Indiana 2026-27"),
        ("fishing-report-indiana.html", "Indiana fishing report"),
    ],
    "geist-reservoir.html": [
        ("eagle-creek-reservoir.html", "Eagle Creek Reservoir guide"),
        ("fishing-tournaments-indiana.html", "2027 Indiana tournaments calendar"),
        ("fishing-report-indiana.html", "Indiana fishing report"),
    ],
    "morse-reservoir.html": [
        ("geist-reservoir.html", "Geist Reservoir guide"),
        ("eagle-creek-reservoir.html", "Eagle Creek Reservoir guide"),
        ("fishing-report-indiana.html", "Indiana fishing report"),
    ],
    "eagle-creek-reservoir.html": [
        ("geist-reservoir.html", "Geist Reservoir guide"),
        ("morse-reservoir.html", "Morse Reservoir guide"),
        ("article-crappie-indiana.html", "Crappie fishing in Indiana"),
        ("fishing-report-indiana.html", "Indiana fishing report"),
    ],
    "wabash-river.html": [
        ("tippecanoe-river.html", "Tippecanoe River guide"),
        ("white-river.html", "White River guide"),
        ("article-catfish-indiana.html", "Catfish fishing in Indiana"),
    ],
    "tippecanoe-river.html": [
        ("wabash-river.html", "Wabash River guide"),
        ("maumee-river.html", "Maumee River guide"),
        ("canoe-kayak-rentals.html", "Canoe and kayak rentals"),
        ("fishing-report-indiana.html", "Indiana fishing report"),
    ],
    "white-river.html": [
        ("wabash-river.html", "Wabash River guide"),
        ("tippecanoe-river.html", "Tippecanoe River guide"),
        ("article-smallmouth-bass-indiana.html", "Smallmouth bass in Indiana"),
    ],
    "st-joseph-river.html": [
        ("winter-fishing-indiana-2026-27.html", "Winter fishing in Indiana 2026-27"),
        ("trout-stocking-indiana.html", "Indiana trout stocking"),
        ("fishing-report-indiana.html", "Indiana fishing report"),
    ],
    "lake-michigan-pier-fishing-indiana.html": [
        ("winter-fishing-indiana-2026-27.html", "Winter fishing in Indiana 2026-27"),
        ("st-joseph-river.html", "St. Joseph River guide"),
        ("species.html", "Fish species & limits"),
        ("fishing-report-indiana.html", "Indiana fishing report"),
        ("lake-michigan-pier-fishing-indiana.html", "Lake Michigan pier fishing"),
    ],
    "maumee-river.html": [
        ("st-joseph-river.html", "St. Joseph River guide"),
        ("article-walleye-indiana.html", "Walleye fishing in Indiana"),
        ("fishing-report-indiana.html", "Indiana fishing report"),
    ],
}


def add_read_next(filename):
    """Inject the Read next block into a built guide page, right before its
    Source line (after Plan Your Trip). Regenerated clean every build."""
    links = READ_NEXT.get(filename)
    if not links:
        return
    p = os.path.join(OUT, filename)
    html = read(p)
    marker = '<p class="meta">Source'
    if marker in html and "Read next" not in html:
        items = " &middot; ".join(
            f'<a href="{u}">{label}</a>' for u, label in links)
        block = f"<h2>Read next</h2>\n<p>{items}.</p>"
        html = html.replace(marker, block + "\n" + marker, 1)
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        print("read-next added to", filename)


def add_article_read_next(filename):
    """Read-next block on article pages (Dec 11, 2026 bounce fixes):
    articles ended at the disclosure note with no next click."""
    p = os.path.join(OUT, filename)
    html = read(p)
    marker = '<p class="affnote">Prices'
    if marker in html and "Read next" not in html:
        block = ("<h2>Read next</h2>\n<p>"
                 '<a href="fishing-report-indiana.html">Indiana fishing report</a> &middot; '
                 '<a href="winter-fishing-indiana-2026-27.html">Winter fishing 2026-27</a> &middot; '
                 '<a href="monroe-vs-patoka-lake.html">Monroe vs Patoka Lake, head to head</a> &middot; '
                 '<a href="best-fishing-lakes-indiana.html">Best fishing lakes in Indiana</a>.</p>')
        html = html.replace(marker, block + "\n        " + marker, 1)
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        print("article read-next added to", filename)


TOP_NEXT_GENERIC = [
    ("fishing-report-indiana.html", "Fishing report"),
    ("winter-fishing-indiana-2026-27.html", "Winter fishing"),
    ("monroe-vs-patoka-lake.html", "Monroe vs Patoka"),
    ("best-fishing-lakes-indiana.html", "Best lakes"),
]


def add_top_next(filename, links):
    """First-screen next-click strip (Dec 11, 2026): mobile bounce 91%
    (7-day) vs desktop 51% — Facebook in-app visitors never reach the
    bottom read-next, so the next click goes right under the lede."""
    import re as _re
    p = os.path.join(OUT, filename)
    html = read(p)
    if filename in {"article-ice-fishing-indiana.html", "article-bluegill-indiana.html",
                    "article-crappie-indiana.html", "article-catfish-indiana.html",
                    "article-largemouth-bass-indiana.html",
                    "article-smallmouth-bass-indiana.html",
                    "trout-stocking-indiana.html"}:
        return  # Dec 31 / Jan 1 landing cards replace this generic strip
    if "quicklinks" in html and "Also useful" in html:
        return
    m = _re.search(r'<p class="lede">.*?</p>', html, _re.S)
    if not m:
        return
    items = "".join(f'\n          <a href="{u}">{label}</a>' for u, label in links)
    strip = (f'\n        <div class="quicklinks" aria-label="Also useful">'
             f'\n          <span>Also useful:</span>{items}\n        </div>')
    html = html[:m.end()] + strip + html[m.end():]
    with open(p, "w", encoding="utf-8") as f:
        f.write(html)
    print("top-next added to", filename)


# --- finder data: 12 lakes + 9 rivers, tags from the verified LAKES/RIVERS ---
# kind, region (North/Central/South/East/West), species tags, access tags, nearby cities.
FINDER_SPOTS = [
    ("Monroe Lake", "monroe-lake.html", "Lake", "South",
     ["bass", "crappie", "walleye", "catfish", "bluegill"], ["boat", "shore"], ["Bloomington"]),
    ("Patoka Lake", "patoka-lake.html", "Lake", "South",
     ["bass", "crappie", "walleye", "catfish", "bluegill", "muskie"], ["boat", "shore"], []),
    ("Brookville Lake", "brookville-lake.html", "Lake", "East",
     ["walleye", "bass", "catfish", "muskie", "crappie"], ["boat", "shore"], []),
    ("Lake Wawasee", "wawasee-lake.html", "Lake", "North",
     ["bass", "pike", "bluegill", "crappie", "perch"], ["boat", "shore"], []),
    ("Geist Reservoir", "geist-reservoir.html", "Lake", "Central",
     ["bass", "crappie", "catfish", "bluegill"], ["boat", "shore"], ["Indianapolis"]),
    ("Eagle Creek Reservoir", "eagle-creek-reservoir.html", "Lake", "Central",
     ["crappie", "catfish", "bass", "bluegill"], ["boat", "shore"], ["Indianapolis"]),
    ("Lake Maxinkuckee", "maxinkuckee-lake.html", "Lake", "North",
     ["walleye", "bass", "bluegill", "crappie", "perch"], ["boat", "shore"], []),
    ("Morse Reservoir", "morse-reservoir.html", "Lake", "Central",
     ["bass", "crappie", "catfish", "bluegill", "walleye"], ["boat", "shore"], ["Indianapolis"]),
    ("Salamonie Lake", "lakes.html", "Lake", "North",
     ["crappie", "catfish", "walleye", "bass", "bluegill"], ["boat", "shore"], []),
    ("Mississinewa Lake", "lakes.html", "Lake", "North",
     ["crappie", "bluegill", "bass", "catfish", "walleye"], ["boat", "shore"], []),
    ("Lake Lemon", "lakes.html", "Lake", "South",
     ["bass", "bluegill", "crappie", "catfish"], ["boat", "shore"], ["Bloomington"]),
    ("Hardy Lake", "lakes.html", "Lake", "South",
     ["bass", "crappie", "bluegill", "muskie"], ["boat", "shore"], []),
    ("Wabash River", "wabash-river.html", "River", "West",
     ["catfish", "bass", "walleye"], ["boat", "shore"], ["Lafayette"]),
    ("White River, East Fork", "white-river.html", "River", "South",
     ["bass", "catfish", "walleye"], ["boat", "shore", "wade"], []),
    ("White River, West Fork", "white-river.html", "River", "Central",
     ["bass", "catfish"], ["boat", "shore", "wade"], ["Indianapolis"]),
    ("Tippecanoe River", "tippecanoe-river.html", "River", "West",
     ["bass", "walleye", "catfish"], ["boat", "shore", "wade"], ["Lafayette"]),
    ("St. Joseph River", "st-joseph-river.html", "River", "North",
     ["trout", "bass", "walleye", "pike", "muskie"], ["boat", "shore", "wade"], ["South Bend"]),
    ("Maumee River", "maumee-river.html", "River", "East",
     ["walleye", "bass", "catfish"], ["boat", "shore"], ["Fort Wayne"]),
    ("Sugar Creek", "rivers.html", "River", "West",
     ["bass", "catfish"], ["shore", "wade"], ["Lafayette"]),
    ("Blue River", "rivers.html", "River", "South",
     ["bass", "catfish"], ["shore", "wade"], []),
    ("Eel River (northern)", "rivers.html", "River", "East",
     ["bass", "catfish", "pike"], ["boat", "shore", "wade"], ["Fort Wayne"]),
]


def find_spot_body():
    def _spot_photo(name, url):
        low = name.lower()
        for key, photo in HEADING_PHOTOS:
            if key in low:
                return photo
        return CARD_PHOTOS.get(url, CARD_PHOTOS["find-a-spot.html"])
    spots_json = json.dumps([
        {"name": n, "url": u, "kind": k, "region": r, "species": s,
         "access": a, "near": c, "img": _spot_photo(n, u)[0],
         "alt": _spot_photo(n, u)[1]}
        for n, u, k, r, s, a, c in FINDER_SPOTS])
    return f"""<section class="page active">
        <div class="crumb">Where to fish</div>
        <h1 class="pagetitle">Find your fishing spot in Indiana</h1>
        <p class="lede">Pick a fish, a part of the state, or a city &mdash; the list below filters to the lakes and rivers in this directory that match. All 21 waters are verified against Indiana DNR surveys or property pages. No account, no map app, no sign-up: just the answer.</p>
        <style>
          .fbtn {{ display:inline-block; padding:8px 12px; margin:0 6px 6px 0; border:1px solid var(--line); border-radius:999px; background:var(--surface); color:var(--ink); font-weight:700; font-size:.9rem; cursor:pointer; }}
          .fbtn.on {{ background:var(--navy); color:#f3efe3; border-color:var(--navy); }}
          .fgroup {{ margin-bottom:14px; }}
          .fgroup b {{ display:block; margin-bottom:6px; }}
          .fcard {{ border:1px solid var(--line); border-radius:10px; padding:12px 14px; margin-bottom:10px; background:var(--surface); }}
          .fcard h3 {{ margin:0 0 4px; font-size:1.05rem; }}
          .fcard p {{ margin:0 0 4px; font-size:.92rem; }} .fcard .cardimg {{ width:100%; height:150px; object-fit:cover; border-radius:7px; margin-bottom:8px; }}
        </style>
        <div class="fgroup"><b>What do you want to catch?</b>
          <button class="fbtn on" data-group="species" data-value="all">Any fish</button>
          <button class="fbtn" data-group="species" data-value="bass">Bass</button>
          <button class="fbtn" data-group="species" data-value="crappie">Crappie</button>
          <button class="fbtn" data-group="species" data-value="walleye">Walleye</button>
          <button class="fbtn" data-group="species" data-value="catfish">Catfish</button>
          <button class="fbtn" data-group="species" data-value="bluegill">Bluegill</button>
          <button class="fbtn" data-group="species" data-value="muskie">Muskie</button>
          <button class="fbtn" data-group="species" data-value="pike">Pike</button>
          <button class="fbtn" data-group="species" data-value="trout">Trout &amp; steelhead</button>
          <button class="fbtn" data-group="species" data-value="perch">Perch</button>
        </div>
        <div class="fgroup"><b>Which part of Indiana?</b>
          <button class="fbtn on" data-group="region" data-value="all">Anywhere</button>
          <button class="fbtn" data-group="region" data-value="North">North</button>
          <button class="fbtn" data-group="region" data-value="Central">Central</button>
          <button class="fbtn" data-group="region" data-value="South">South</button>
          <button class="fbtn" data-group="region" data-value="East">East</button>
          <button class="fbtn" data-group="region" data-value="West">West</button>
        </div>
        <div class="fgroup"><b>How are you fishing?</b>
          <button class="fbtn on" data-group="access" data-value="all">Any way</button>
          <button class="fbtn" data-group="access" data-value="boat">Boat ramp</button>
          <button class="fbtn" data-group="access" data-value="shore">From shore</button>
          <button class="fbtn" data-group="access" data-value="wade">Wading</button>
        </div>
        <div class="fgroup"><b>Near a city?</b>
          <button class="fbtn on" data-group="near" data-value="all">Anywhere</button>
          <button class="fbtn" data-group="near" data-value="Indianapolis">Indianapolis</button>
          <button class="fbtn" data-group="near" data-value="Fort Wayne">Fort Wayne</button>
          <button class="fbtn" data-group="near" data-value="South Bend">South Bend</button>
          <button class="fbtn" data-group="near" data-value="Bloomington">Bloomington</button>
          <button class="fbtn" data-group="near" data-value="Lafayette">Lafayette</button>
        </div>
        <p id="fcount"></p>
        <div id="flist"></div>
        <script>
          var SPOTS = {spots_json};
          var F = {{species: "all", region: "all", access: "all", near: "all"}};
          var LABELS = {{bass: "Bass", crappie: "Crappie", walleye: "Walleye", catfish: "Catfish", bluegill: "Bluegill", muskie: "Muskie", pike: "Pike", trout: "Trout & steelhead", perch: "Perch"}};
          function render() {{
            var out = SPOTS.filter(function (s) {{
              return (F.species === "all" || s.species.indexOf(F.species) !== -1)
                && (F.region === "all" || s.region === F.region)
                && (F.access === "all" || s.access.indexOf(F.access) !== -1)
                && (F.near === "all" || s.near.indexOf(F.near) !== -1);
            }});
            document.getElementById("fcount").innerHTML = "<strong>" + out.length + " of " + SPOTS.length + " waters match.</strong>";
            document.getElementById("flist").innerHTML = out.map(function (s) {{
              return '<article class="fcard"><a href="' + s.url + '"><img class="cardimg" src="' + s.img + '" alt="' + s.alt + '" loading="lazy" /></a><h3><a href="' + s.url + '">' + s.name + '</a></h3>'
                + '<p class="meta">' + s.kind + ' &middot; ' + s.region + ' Indiana</p>'
                + '<p><strong>Fish:</strong> ' + s.species.map(function (t) {{ return LABELS[t] || t; }}).join(", ") + '.</p>'
                + '<p><strong>Access:</strong> ' + s.access.join(", ") + '.</p></article>';
            }}).join("") || "<p>No waters match that combination &mdash; try widening one filter.</p>";
          }}
          document.querySelectorAll(".fbtn").forEach(function (b) {{
            b.addEventListener("click", function () {{
              var g = b.getAttribute("data-group");
              F[g] = b.getAttribute("data-value");
              document.querySelectorAll('.fbtn[data-group="' + g + '"]').forEach(function (x) {{ x.classList.remove("on"); }});
              b.classList.add("on");
              render();
            }});
          }});
          render();
        </script>
        <h2>How the filters work</h2>
        <p>Species tags come from the DNR surveys and property pages behind each listing &mdash; if a lake is tagged walleye, walleye are stocked or surveyed there, not just rumored. Region is by county: north is roughly the top third of the state, central the middle, south the bottom. &ldquo;Near a city&rdquo; means within about a 30-minute drive. Waters without their own deep guide link to the lakes or rivers hub, where their full card lives.</p>
        <p class="golinks">Or browse them all: <a href="lakes.html">All 12 lakes</a> &middot; <a href="rivers.html">All 9 rivers &amp; creeks</a> &middot; <a href="best-fishing-lakes-indiana.html">Best lakes, ranked</a> &middot; <a href="species.html">Fish species &amp; limits</a></p>
      </section>"""


BEST_LAKES_FAQ = [
    ("What is the best fishing lake in Indiana?",
     "Monroe Lake. At 10,750 acres it is Indiana's largest inland lake, with the most species and the most boat ramps, plus the Paynetown causeway for spring crappie from the bank. But the best lake depends on what you want to catch: Brookville for walleye, Eagle Creek for crappie near Indianapolis, Wawasee for northern pike."),
    ("What is the best lake in Indiana for crappie?",
     "Monroe Lake in spring at the Paynetown causeway, Eagle Creek Reservoir (one of the state's best white crappie lakes), and Salamonie Lake, where white crappie bite well year-round, including through the ice."),
    ("What is the best fishing lake near Indianapolis?",
     "Geist Reservoir and Eagle Creek Reservoir are both in the Indianapolis area, and Morse Reservoir is about 20 miles north near Noblesville. All three have boat ramps and shore access."),
    ("Which Indiana lake is best for fishing from shore, without a boat?",
     "Monroe Lake. The Paynetown causeway in spring is one of the few places in Indiana where bank fishing is genuinely as good as fishing from a boat. Eagle Creek Reservoir also has a fishing pier and extensive bank access inside Eagle Creek Park."),
    ("Do I need a license or permit to fish an Indiana lake?",
     "Yes, an Indiana fishing license: $23 a year for residents, $60 for nonresidents, $10 for a one-day resident license. Some lakes also require a state lake permit ($25 annual / $5 daily). Buy a license at gooutdoorsin.com and confirm limits in the current DNR Fishing Regulation Guide."),
]


def best_lakes_body():
    ranks = [
        (1, "Monroe Lake", "monroe-lake.html", "10,750 acres", "9–11 ramps",
         "Everything — and the best first trip",
         "Indiana's largest inland lake, with the most species (crappie, bass, catfish, walleye, hybrid stripers) and the most ramps. The Paynetown causeway is the state's best spring bank fishing for crappie."),
        (2, "Patoka Lake", "patoka-lake.html", "8,800 acres", "10 concrete + 1",
         "Big-water bass and multi-species days",
         "Indiana's second-largest reservoir, near French Lick. Bass, crappie and catfish, with walleye, hybrid and striped bass stocked every year. Note the lake-specific 15-inch minimum on largemouth bass."),
        (3, "Brookville Lake", "brookville-lake.html", "5,260 acres", "~10 ramps",
         "Walleye — and muskie",
         "Indiana's premier walleye lake, up to 82 feet deep. Muskie have been stocked since 1974 (past state records over 30 lb came from here), and the tailwater below the dam is a trout fishery."),
        (4, "Lake Wawasee", "wawasee-lake.html", "3,410 acres", "1 ramp",
         "Northern pike in a natural lake",
         "Indiana's largest natural lake, near Syracuse. Largemouth bass, northern pike, bluegill, redear and yellow perch. One DNR ramp, no launch fee; most shoreline is private, so fish the public access site."),
        (5, "Geist Reservoir", "geist-reservoir.html", "1,890 acres", "3 ramps",
         "Fishing close to Indianapolis",
         "In Fishers / northeast Indianapolis. Largemouth bass, crappie, bluegill, channel catfish and white bass, with a marina, a waterfront park and a ramp. Open horsepower, with idle zones at the causeway and bridges."),
        (6, "Eagle Creek Reservoir", "eagle-creek-reservoir.html", "1,350 acres", "1 ramp + car-top",
         "Crappie near Indianapolis — and bank fishing",
         "One of the state's best white crappie lakes, inside Eagle Creek Park in Indianapolis. Channel catfish, bass and bluegill too. A fishing pier plus extensive bank access; 10 hp limit."),
        (7, "Lake Maxinkuckee", "maxinkuckee-lake.html", "1,910 acres", "1 ramp",
         "Walleye in a natural lake",
         "Near Culver, up to 86 feet deep. Walleye (18,540 fingerlings stocked in October 2026), bass, bluegill, crappie and perch. One DNR ramp with a fishing pier, courtesy dock and restrooms; no fee."),
        (8, "Salamonie Lake", "lakes.html", "2,855 acres", "5 ramps",
         "Crappie year-round — and ice fishing",
         "White crappie are excellent here all year, including through the ice from late December to late February. Channel catfish, walleye stocked annually, white bass, bass, bluegill and redear."),
        (9, "Mississinewa Lake", "lakes.html", "3,180 acres", "4 SRAs",
         "Crappie numbers and spring tailwater walleye",
         "White crappie are the most abundant fish here (to 13.4 inches), plus bluegill, bass and channel catfish; walleye and saugeye are stocked. The tailwater below the dam is strong for spring walleye and saugeye."),
        (10, "Morse Reservoir", "morse-reservoir.html", "1,500 acres", "Marina + parks",
         "A big multi-species lake near Indianapolis",
         "About 20 miles north of Indianapolis, near Noblesville, with ~35 miles of shoreline. Bass, crappie, bluegill, catfish, hybrid stripers, walleye and white bass. Marina, park and beach access."),
        (11, "Lake Lemon", "lakes.html", "1,650 acres", "2 ramps",
         "A quieter lake near Bloomington",
         "About 10 miles northeast of Bloomington, averaging 10 feet deep. Largemouth and yellow bass, bluegill, crappie and channel and flathead catfish. A launch permit is required at each ramp."),
        (12, "Hardy Lake", "lakes.html", "741 acres", "4 ramps",
         "Redear and a small-lake day",
         "The smallest state-managed reservoir, near Scottsburg. Largemouth bass, black crappie, bluegill and redear (which grow best here); hybrid and striped bass stocked annually, plus tiger muskie. Note the 9-inch minimum on crappie."),
    ]
    tiers = [(1, 5, "The top 5"), (6, 10, "Also excellent"), (11, 12, "Smaller, but worth it")]
    parts = []
    for lo, hi, label in tiers:
        parts.append(f"<h2>{label}</h2>")
        for rank, name, url, acres, ramps, best, text in ranks:
            if lo <= rank <= hi:
                parts.append(f"""<article class="card">
          <h3>{rank}. <a href="{url}">{name}</a></h3>
          <p class="meta">{acres} &middot; {ramps}</p>
          <p><strong>Best for:</strong> {best}.</p>
          <p>{text}</p>
        </article>""")
    rows = "".join(
        f"<tr><td>{rank}</td><td><a href=\"{url}\">{name}</a></td><td>{acres}</td>"
        f"<td>{best}</td><td>{ramps}</td></tr>"
        for rank, name, url, acres, ramps, best, _ in ranks)
    faqs = "".join(
        f"<h3>{q}</h3><p>{a}</p>" for q, a in BEST_LAKES_FAQ)
    return f"""<section class="page active">
        <div class="crumb">Where to fish</div>
        <h1 class="pagetitle">Best fishing lakes in Indiana, ranked</h1>
        <p class="lede">The 12 lakes this directory has verified against Indiana DNR surveys and property pages &mdash; ranked by size, species, access and shore fishing, not by rumor. This is not every lake in Indiana; it is every lake we have checked well enough to stand behind. Rankings are ours, the facts are the DNR's.</p>
        <h2>At a glance</h2>
        <table class="costs">
        <thead><tr><th>#</th><th>Lake</th><th>Size</th><th>Best for</th><th>Ramps</th></tr></thead>
        <tbody>{rows}</tbody>
        </table>
        {''.join(parts)}
        <h2>Questions anglers actually ask</h2>
        {faqs}
        <p class="golinks">Find your own match: <a href="find-a-spot.html">Find a fishing spot</a> &middot; <a href="lakes.html">All 12 lakes</a> &middot; <a href="species.html">Fish species &amp; limits</a> &middot; <a href="seasonal-species-calendar.html">What bites when</a></p>
        <p class="meta">Rankings checked Dec 2, 2026. Fishing rules change; confirm size and bag limits in the current DNR Fishing Regulation Guide before you fish.</p>
      </section>"""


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
         rivers_body(), og_image="wabash-river.jpg")
    page("best-fishing-lakes-indiana.html",
         "Best Fishing Lakes in Indiana, Ranked: 12 Verified Lakes | Hoosier Fishing Directory",
         "The 12 Indiana fishing lakes this directory has verified, ranked by size, species, access and shore fishing — with a comparison table and answers to the questions anglers actually ask.",
         best_lakes_body(), faq=BEST_LAKES_FAQ)
    page("find-a-spot.html",
         "Find Your Fishing Spot in Indiana: Filter by Fish, Region & Access | Hoosier Fishing Directory",
         "Find where to fish in Indiana — filter 12 lakes and 9 rivers by species, region, boat or shore access, and nearby city. No account, no map app.",
         find_spot_body())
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
         rod_body(), og_image="fishing-rod-hero.jpg")
    page("best-reel.html",
         "Best Fishing Reel for Beginners in Indiana | Hoosier Fishing Directory",
         "Four beginner spinning reels &mdash; Daiwa Crossfire LT, Pflueger President, Shimano Sienna and KastKing Sharky III.",
         reel_body(), og_image="fishing-reel-closeup.jpg")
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
         waders_body(), og_image="waders-hero.jpg")
    page("best-fishing-line.html",
         "Best Fishing Line for Indiana Fishing | Hoosier Fishing Directory",
         "Five lines for Indiana lakes and rivers — mono, fluorocarbon, braid, copolymer and a budget spool.",
         line_body())
    page("best-tackle-box.html",
         "Best Tackle Box for Indiana Fishing | Hoosier Fishing Directory",
         "Five ways to carry tackle — a hard box, a soft bag, a backpack, a two-tier tray system and a budget box.",
         box_body())
    page("monroe-lake.html",
         "Monroe Lake Fishing Guide: Ramps, Species & Shore Access | Hoosier Fishing Directory",
         "Indiana's largest inland lake &mdash; 10,750 acres of crappie, bass, catfish, walleye and hybrid stripers southeast of Bloomington, with 9 ramps and the state's best spring bank fishing at the Paynetown causeway.",
         monroe_lake_body())
    page("patoka-lake.html",
         "Patoka Lake Fishing Guide: Ramps, Species & the 15-Inch Bass Rule | Hoosier Fishing Directory",
         "Indiana's second-largest reservoir &mdash; 8,800 acres near French Lick, with bass, crappie, catfish, stocked walleye and hybrid stripers, and a lake-specific 15-inch minimum on largemouth bass.",
         patoka_lake_body(), og_image="patoka-lake.jpg")
    page("monroe-vs-patoka-lake.html",
         "Monroe Lake vs Patoka Lake: Which Indiana Lake Should You Fish? | Hoosier Fishing Directory",
         "Indiana's two biggest reservoirs, head to head &mdash; Monroe Lake (10,750 acres) vs Patoka Lake (8,800 acres): ramps, fees, species, shore access, and which one fits your Saturday.",
         monroe_vs_patoka_body(), og_image="monroe-lake-hero.jpg")
    page("brookville-lake.html",
         "Brookville Lake Fishing Guide: Walleye, Muskie & Tailwater Trout | Hoosier Fishing Directory",
         "Indiana's premier walleye lake &mdash; 5,260 acres near Brookville, with stocked muskie since 1974, white bass, and a trout fishery in the tailwater below the dam.",
         brookville_lake_body(), og_image="brookville-lake-dam.jpg")
    page("wawasee-lake.html",
         "Lake Wawasee Fishing Guide: Bass, Pike & Panfish on Indiana's Largest Natural Lake | Hoosier Fishing Directory",
         "Indiana's largest natural lake &mdash; 3,410 acres near Syracuse, with largemouth bass, northern pike, bluegill, redear and yellow perch, one free public ramp, and weed-flat fishing all summer.",
         wawasee_lake_body(), og_image="lake-wawasee.jpg")
    page("wabash-river.html",
         "Wabash River Fishing Guide: Trophy Flatheads, Walleye & Smallmouth | Hoosier Fishing Directory",
         "Indiana's big catfish river &mdash; trophy flatheads at Davis Ferry Park, spring walleye and sauger, and smallmouth in the rocky riffles of the upper river.",
         wabash_river_body(), og_image="wabash-river.jpg")
    page("tippecanoe-river.html",
         "Tippecanoe River Fishing Guide: Smallmouth, Walleye & Dam Tailwaters | Hoosier Fishing Directory",
         "Indiana's premier smallmouth river &mdash; 182 miles from Winamac to Lafayette, with the best smallmouth and walleye water in the Oakdale Dam tailwater and a September&ndash;October peak.",
         tippecanoe_river_body(), og_image="tippecanoe-river.jpg")
    page("maxinkuckee-lake.html",
         "Lake Maxinkuckee Fishing Guide: Walleye, Bass & One Free Ramp | Hoosier Fishing Directory",
         "Indiana's second-largest natural lake &mdash; 1,910 acres near Culver, up to 86 feet deep, with a growing walleye fishery, smallmouth and largemouth bass, and one free public ramp.",
         maxinkuckee_lake_body(), og_image="lake-maxinkuckee.jpg")
    page("geist-reservoir.html",
         "Geist Reservoir Fishing Guide: Bass, Crappie & Docks near Indianapolis | Hoosier Fishing Directory",
         "Indianapolis's metro bass lake &mdash; 1,890 acres at Fishers, with dock bass, tournament weekends, crappie around the bridges, and catfish over 20 pounds.",
         geist_reservoir_body(), og_image="geist-reservoir.jpg")
    page("morse-reservoir.html",
         "Morse Reservoir Fishing Guide: Ramps, Shore Spots & Species | Hoosier Fishing Directory",
         "Morse Reservoir fishing: 1,500 acres near Cicero and Noblesville, bass, crappie, catfish and hybrid stripers, marina and park ramps, bank fishing at Morse Park.",
         morse_reservoir_body(), og_image="morse-reservoir.jpg")
    page("eagle-creek-reservoir.html",
         "Eagle Creek Reservoir Fishing Guide: Crappie, Catfish & Bass in Indianapolis | Hoosier Fishing Directory",
         "Indianapolis's quiet crappie lake &mdash; 1,350 acres in Eagle Creek Park, with a 10-horsepower limit, a fishing pier, white crappie to 12 inches, and channel catfish and bass.",
         eagle_creek_reservoir_body(), og_image="eagle-creek-reservoir.jpg")
    page("white-river.html",
         "White River Fishing Guide: Smallmouth, Catfish & Williams Dam | Hoosier Fishing Directory",
         "Indiana's central river &mdash; 362 miles of smallmouth water through Indianapolis, with the Williams Dam stretch on the East Fork and trophy flatheads on summer nights.",
         white_river_body(), og_image="white-river.jpg")
    page("st-joseph-river.html",
         "St. Joseph River Fishing Guide: Steelhead, Salmon & Smallmouth | Hoosier Fishing Directory",
         "Indiana's Lake Michigan steelhead river &mdash; salmon and steelhead runs through downtown South Bend and Mishawaka, plus one of the state's best smallmouth fisheries the rest of the year.",
         st_joseph_river_body(), og_image="st-joseph-river.jpg")
    page("maumee-river.html",
         "Maumee River Fishing Guide: Walleye Run, Hosey Dam & Smallmouth | Hoosier Fishing Directory",
         "Indiana's best spring walleye run &mdash; the Maumee from Fort Wayne to the Ohio line, with Hosey Dam below Anthony Blvd, sauger, smallmouth and white bass on the 24-mile Indiana stretch.",
         maumee_river_body())
    page("canoe-kayak-rentals.html",
         "Canoe & Kayak Rentals in Indiana: River Liveries & Lake Rentals | Hoosier Fishing Directory",
         "Float a river or paddle a lake without owning a boat — twelve verified Indiana canoe and kayak rentals, from Whitewater River liveries to hourly lake rentals, with shuttle service where it exists.",
         canoe_kayak_rentals_body(), faq=RENTALS_FAQ)
    page("fishing-tournaments-indiana.html",
         "Indiana Fishing Tournaments: 2027 Calendar | Hoosier Fishing Directory",
         "Indiana's 2027 bass tournament calendar — MLF Phoenix BFL, Hoosier Open, Indiana Bass Federation and the Fishers of Men weeknight series — with the lake and launch for each event.",
         tournaments_body(), og_image="tournament-weighin.jpg")
    page("free-fishing-days-indiana.html",
         "Indiana Free Fishing Days: Fish Without a License | Hoosier Fishing Directory",
         "Four days a year, Indiana residents can fish any public water without a license or trout stamp. The 2026 dates are past — the 2027 dates are not announced yet, and this page updates the day the DNR posts them.",
         free_fishing_days_body(), og_image="family-fishing.jpg")
    page("trout-stocking-indiana.html",
         "Indiana Trout Stocking: Where the DNR Stocks Trout | Hoosier Fishing Directory",
         "The DNR stocks about 52,000 trout a year across 37 waters in 22 counties — rainbow trout in spring and fall, browns in May. Where they go, when they go in, and how to catch them.",
         trout_stocking_body(), og_image="rainbow-trout.jpg")
    page("fishing-report-indiana.html",
         "Indiana Fishing Report: What's Biting This Week | Hoosier Fishing Directory",
         "Indiana's weekly fishing report — what the DNR is reporting on each water, plus current USGS river flows. Checked December 14, 2026; where the DNR is silent, the page says so.",
         fishing_report_body(), og_image="fishing-report-hero.jpg")
    page("winter-fishing-indiana-2026-27.html",
         "Indiana Winter Fishing 2026–27: Steelhead, First Ice & Sauger | Hoosier Fishing Directory",
         "Indiana winter fishing 2026–27 — steelhead running in the Lake Michigan tributaries, first ice coming to the northern lakes, sauger below the Ohio River dams, trout streams catch-and-release through April 14, and the 2026–27 ice gear. Checked January 1, 2027.",
         winter_hub_body(), og_image="winter-hub-hero.jpg")
    page("lake-michigan-pier-fishing-indiana.html",
         "Lake Michigan Pier Fishing in Indiana: Whitefish & Steelhead | Hoosier Fishing Directory",
         "December pier fishing on Indiana's Lake Michigan shore — whitefish and lake trout off the Michigan City and Portage piers, chrome steelhead after rain, and the access rules. Checked December 12, 2026.",
         lake_michigan_pier_body(), og_image="lake-michigan-pier-hero.jpg")
    page("seasonal-species-calendar.html",
         "Indiana Fishing Seasons: What Bites, Month by Month | Hoosier Fishing Directory",
         "The whole Indiana fishing year on one page &mdash; walleye runs, crappie spawns, smallmouth peaks, steelhead runs and ice fishing, month by month.",
         seasonal_calendar_body())
    page("daily-trivia.html",
         "Indiana Fishing Trivia: One Question a Day | Hoosier Fishing Directory",
         "One Indiana fishing question a day — lakes, rivers, species and rules. Pick an answer, keep your streak, and share your result.",
         trivia_body(), og_image="family-fishing.jpg")
    page("first-trip.html",
         "Your First Fishing Trip in Indiana: License, Gear & Where to Go | Hoosier Fishing Directory",
         "First fishing trip in Indiana: license prices, where to go first, what to bring, and the rules that matter on day one.",
         prose_page("Start here", "Your first fishing trip in Indiana",
                    "License prices, where to go first, what to bring, and the rules that matter on day one.",
                    FIRST_TRIP_PROSE))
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
             a["blurb"], article_body(a),
             og_image={"article-walleye-indiana.html": "walleye.jpg", "article-smallmouth-bass-indiana.html": "smallmouth-bass.jpg", "article-largemouth-bass-indiana.html": "largemouth-bass.jpg", "article-crappie-indiana.html": "crappie.jpg", "article-catfish-indiana.html": "catfish.jpg", "article-ice-fishing-indiana.html": "ice-fishing.jpg", "article-steelhead-indiana.html": "lake-michigan-pier-hero.jpg", "article-sauger-indiana.html": "sauger.jpg", "article-bluegill-indiana.html": "bluegill.jpg", "article-biggest-fishing-tournaments-indiana-2027.html": "tournament-weighin.jpg"}.get(a["slug"], "monroe-lake-hero.jpg"))

    for g in ["monroe-lake.html", "patoka-lake.html", "brookville-lake.html",
              "wawasee-lake.html", "maxinkuckee-lake.html", "geist-reservoir.html",
              "morse-reservoir.html", "wabash-river.html", "tippecanoe-river.html", "white-river.html",
              "st-joseph-river.html", "maumee-river.html",
              "lake-michigan-pier-fishing-indiana.html"]:
        add_plan_trip(g)
    for g in READ_NEXT:
        add_read_next(g)
    for a in ARTICLES:
        add_article_read_next(a["slug"])
    for g in ["best-rod.html", "best-reel.html", "tackle.html",
              "fish-finders.html", "waders.html", "best-fishing-line.html",
              "best-tackle-box.html", "gear.html"]:
        add_article_read_next(g)
    for g, links in READ_NEXT.items():
        add_top_next(g, links)
    for a in ARTICLES:
        add_top_next(a["slug"], TOP_NEXT_GENERIC)
    for g in ["best-rod.html", "best-reel.html", "tackle.html",
              "fish-finders.html", "waders.html", "best-fishing-line.html",
              "best-tackle-box.html", "gear.html", "species.html",
              "lakes.html", "rivers.html", "winter-fishing-indiana-2026-27.html",
              "fishing-report-indiana.html", "monroe-vs-patoka-lake.html",
              "best-fishing-lakes-indiana.html", "find-a-spot.html",
              "first-trip.html", "canoe-kayak-rentals.html",
              "trout-stocking-indiana.html", "fishing-tournaments-indiana.html"]:
        add_top_next(g, [l for l in TOP_NEXT_GENERIC if l[0] != g])

    def page_lastmod(u):
        # Real per-page change date for the sitemap: today if this build
        # changed the file (differs from HEAD or untracked), else the last
        # commit date that touched it. Stale/frozen lastmod deprioritizes
        # recrawl (education round 2, Dec 11, 2026).
        try:
            dirty = subprocess.run(
                ["git", "status", "--porcelain", "--", u],
                cwd=OUT, capture_output=True, text=True).stdout.strip()
            if dirty:
                return TODAY
            d = subprocess.run(
                ["git", "log", "-1", "--format=%cs", "--", u],
                cwd=OUT, capture_output=True, text=True).stdout.strip()
            return d or TODAY
        except Exception:
            return TODAY

    urls = [p["url"] for p in PAGES]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        loc = DOMAIN + ("/" if u == "index.html" else "/" + u)
        sm.append(f'  <url><loc>{loc}</loc><lastmod>{page_lastmod(u)}</lastmod><changefreq>weekly</changefreq></url>')
    sm.append("</urlset>")
    write_raw("sitemap.xml", "\n".join(sm) + "\n")
    write_raw("robots.txt",
              f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
    # No AdSense pub ID yet: fishing has not applied. Do NOT copy baseball's
    # pub-5227007751752536 here. Empty ads.txt until fishing's own application.
    write_raw("ads.txt", "")
    write_raw("googlee103a23f0f84c2b7.html",
              "google-site-verification: googlee103a23f0f84c2b7.html")
    # Second Search Console property under ericnestafidel@gmail.com (Dec 11,
    # 2026; the first property lives under a different account). Keep both
    # files — removing either un-verifies its property.
    write_raw("google3be7b6778c001b5d.html",
              "google-site-verification: google3be7b6778c001b5d.html")
    # IndexNow (free, Bing/Yandex/etc.) — key file must stay at site root.
    write_raw("d23a1b08f1e021549c516c628cc2357d.txt", "d23a1b08f1e021549c516c628cc2357d")
    write_raw("README.md", README_TEXT)

README_TEXT = """# Hoosier Fishing Directory

Indiana fishing in one place: lakes, rivers and creek access, fish species,
and beginner gear guides. Fourth hands-off directory, same model as Hoosier
Diamond Directory (baseball), Hoosier Softball Diamond Directory, and
Hoosier Small-Town Weekends.

Static site, built by `python3 build.py`, deployed on Vercel (free Hobby).
Live: https://hoosier-fishing-directory.vercel.app
Contact: hoosierdiamonddirectory@gmail.com

## Pages (52, Dec 12, 2026 — 18 at launch, +12 in the Dec 1 expansion, +1 Wawasee guide in the Dec 1 daily run, +4 guides Dec 2, 2026, +2 in the Dec 2 competitor-research run, +1 Eagle Creek guide in the Dec 3 daily run, +1 Maumee River guide in the Dec 4 daily run, +1 canoe & kayak rentals page Dec 4, 2026, +1 largemouth bass deep-dive article Dec 5, 2026, +1 crappie deep-dive article Dec 5, 2026, +1 catfish deep-dive article Dec 5, 2026, +1 smallmouth bass deep-dive article Dec 6, 2026, +1 walleye deep-dive article Dec 7, 2026, +1 ice fishing article Dec 7, 2026, +1 tournaments calendar Dec 7, 2026, +1 free fishing days page Dec 7, 2026, +1 trout stocking page Dec 7, 2026, +1 weekly fishing report page Dec 9, 2026, +1 winter fishing hub Dec 10, 2026, +1 Monroe vs Patoka head-to-head Dec 11, 2026, +1 Lake Michigan pier guide Dec 12, 2026)

- `index.html` — home, hero (Monroe Lake aerial), search, featured: Indiana winter fishing 2026–27 hub (rotated Dec 10, 2026 — was Ice fishing in Indiana)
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
  `tackle.html` (6), `fish-finders.html` (4), `waders.html` (3),
  `best-fishing-line.html` (5), `best-tackle-box.html` (5)
- `monroe-lake.html`, `patoka-lake.html`, `brookville-lake.html`, `wawasee-lake.html`, `maxinkuckee-lake.html`, `geist-reservoir.html`, `eagle-creek-reservoir.html` — deep lake
  guides (ramps, species by season, shore access, stays & eats, gear links)
- `wabash-river.html`, `tippecanoe-river.html`, `white-river.html`, `st-joseph-river.html`, `maumee-river.html` — deep river guides (access
  points, species by season, hazards, gear links; Tippecanoe, White River and St. Joseph River have eats lines)
- `seasonal-species-calendar.html` — month-by-month what bites where
- `canoe-kayak-rentals.html` — 12 verified canoe & kayak rentals (8 river liveries with shuttle trips, 4 hourly lake rentals); outfitter links plain, no affiliate programs; sources are each outfitter's own site, checked Dec 4, 2026. Plus a tracked SAILO boat-rental link (Awin, approved Dec 8, 2026, up to 5%, 60-day cookie) added Dec 8, 2026 — one link to SAILO's Indiana rentals page; no per-lake SAILO pages were found/verified, so no lake-guide links. Held over as verified-but-not-listed: Whitewater Canoe Rental (Whitewater River, 2nd outfitter), Gilligan's Boats (Patoka Lake, 2nd marina), Chain O'Lakes State Park boat rental (Albion). Left out as unverified: Brookville Lake marinas for kayaks specifically (DNR lists Quakertown Marina + Kent's Harbor for kayak/paddleboard rentals, but Kent's Harbor's own site lists only pontoon/ski boats and points kayakers at Morgan's/Whitewater); Morse Reservoir (no rental found); Tippecanoe River State Park itself (does NOT rent boats — confirmed); Sugar Creek liveries (Crawfordsville area — excluded, site stays anonymous).
- `fishing-tournaments-indiana.html` — 2027 bass tournament calendar: MLF Phoenix BFL Indiana (5 events), Hoosier Open (7), IBF Zone 1 (3), Fishers of Men Dogwood weeknights (10); lake-stay links on the lake-guide entries; re-checked monthly in the daily routine; sources MLF schedule, Hoosier Open Facebook Nov 2026, IBF Zone 1 minutes Oct 31 2026, Fishers of Men. Dec 7, 2026.
- `free-fishing-days-indiana.html` — evergreen Free Fishing Days page: 2026 dates listed as past (May 10, Jun 6–7, Sep 26); 2027 dates NOT announced yet by DNR — page updates the day they post. Dec 7, 2026.
- `trout-stocking-indiana.html` — DNR trout stocking: 2026 plan (52,000 trout, 37 waters, 22 counties), lake + stream + fall tables, rules (5/day, 7 in), gear section with Amazon links (PowerBait B07XYRFM7L, Mepps Aglia trout B0000AUWQT, PLUSINNO kit B0CT25MCP5); DNR plan checked in the daily routine, page updates when it changes. Dec 7, 2026.
- `fishing-report-indiana.html` — weekly Indiana fishing report: DNR Fishing Reports table entries (14 waters, dated Nov 24 back to Oct 5, 2026) + USGS gauge flows for 11 rivers (Dec 9, 2026 morning readings), explicit "no fresh report" gaps, never invents a bite; refreshes weekly in the daily routine. Dec 9, 2026.
- `winter-fishing-indiana-2026-27.html` — Indiana winter fishing 2026–27 hub: steelhead now (DNR Nov 24, 2026), first ice in the north, sauger below the Ohio River dams, trout streams catch-and-release Jan 1–Apr 14, license expiry Mar 31, 2027, 2026–27 ice gear, 2027 tournament dates; featured on the homepage Dec 10, 2026.
- `monroe-vs-patoka-lake.html` — Monroe vs Patoka head-to-head pilot (Dec 11, 2026, Eric-approved from the overnight study): lead story, verdict above the fold, DNR-verified comparison table, verdicts by angler (families/bass/crappie/kayaks), honest drawbacks; linked from both lake guides + lakes hub. Test: beat the site's 73% average bounce and lift Monroe/Patoka guide visits within two weeks (Dec 11–25, 2026); if it fails, stop at one pilot.
- `first-trip.html` — license prices verified from DNR (resident annual $23,
  nonresident $60, 1-day $10/$15, trout/salmon stamp $11, senior $3)
- `about.html`, `privacy.html`, `disclosure.html`, `contact.html`
- `articles.html` + articles: `article-winter-fishing-indiana.html`,
  `article-best-bass-lures-indiana.html`, `article-spring-crappie-indiana.html`,
  `article-fall-fishing-indiana.html`,
  `article-largemouth-bass-indiana.html` (new Dec 5, 2026 daily run — species deep-dive),
  `article-crappie-indiana.html` (new Dec 5, 2026 daily run — species deep-dive),
  `article-catfish-indiana.html` (new Dec 5, 2026 daily run — species deep-dive),
  `article-smallmouth-bass-indiana.html` (new Dec 6, 2026 daily run — species deep-dive)
  (Christmas gift guide removed from the site Dec 23, 2026 — the Facebook
  post stays up)
- `sitemap.xml`, `robots.txt`, `ads.txt` (empty until AdSense applies),
  `googlee103a23f0f84c2b7.html` + `google3be7b6778c001b5d.html` (Search Console
  verification files for two properties under different accounts — keep both)

## Photos

Real Wikimedia Commons photos only, never AI-generated. 9 photos at launch
(see PHOTO-CREDITS.md): Monroe hero (Doc Searls, CC BY 2.0), Patoka (Sarah
Ewart, CC BY-SA 3.0), Brookville Dam (Wilson44691, CC0), Wawasee (Chris Light,
CC BY-SA 4.0), Eagle Creek (ComplexRational, CC BY-SA 4.0), Tippecanoe River
(Chris Light, CC BY-SA 4.0), Wabash River (Ken Lund, CC BY-SA 2.0), Sugar Creek
(Daniel Schwen, CC BY-SA 4.0), bank fishing at Tipsaw Lake (USDA Forest
Service, public domain). Lakes without a verified Commons photo have no photo.

## Money / affiliates (Dec 6, 2026)

- Amazon Associates LIVE (tag hoosierdiamon-20). All gear links are Amazon.
- Dick's via CJ: PENDING (applied Nov 27, 2026; re-checked Dec 10, still pending, 2% sale; ScoreCard+ enrollment $45/order, 3-day referral period). Rawlings via CJ: PENDING (applied Nov 29, 2% sale per Program Terms — highlights text mentions 3%; re-checked Dec 10, still pending). Easton via CJ: PENDING (3% sale, re-checked Dec 10). Deltran Battery Tender via CJ: PENDING (6% sale, re-checked Dec 10). Columbia via CJ: PENDING (applied Dec 9, 8% sale, re-checked Dec 10). Academy via CJ: DECLINED Dec 9, 2026 (1% sale). No Dick's/Rawlings links yet. Groupon North America via CJ: DECLINED Dec 3, 2026 (actual rate was 1%, not the ~10% quoted in roundups). Sportsman's Guide via CJ: DECLINED Dec 7, 2026. Expedia via CJ declined Nov 29, 2026. CJ Dec 1–10: 11 clicks, $0 revenue, no sales.
- Bass Pro / Cabela's via Impact: NOT APPLIED — Impact account 8341845 has no
  Brands Marketplace access (same block as Wilson/Walmart/Scheels). Fix route:
  Impact support message in the daily-growth checks. Do not claim approval.
  Re-checked Dec 4: ticket #933268 got a reply Dec 3, 7:46 PM EST (Carol Wang) —
  the rescreen did NOT approve Marketplace access: traffic on the domain and
  social accounts "doesn't quite meet the minimum requirements just yet."
  Ticket status is now "Awaiting your response"; Marketplace still blocked, do
  NOT apply to Bass Pro. Re-evaluation requested Dec 10, 2026 (all 6 media
  properties connected, last synced Nov 28 / Dec 1); awaiting Impact's answer.
  Ticket 933949 merged into 933268 and Closed. Fanatics still Approved (8%&ndash;12%,
  7-day cookie).
- AvantLink: DENIED Dec 1, 2026 (application 1691901 — "website or affiliate
  model did not appear to be a fit"). Pure Fishing and Simms cannot be applied
  until an AvantLink account exists; only route offered is a merchant
  invitation. Re-apply once the site is more established. Pure Fishing is NOT
  on CJ (CJ advertiser lookup Dec 4 returned no such advertiser) — it was only
  ever an AvantLink prospect.
- Tackle Warehouse: NO program found (Awin + AvantLink checked). Karl's:
  not in Awin; checked Sovrn Dec 2 — NOT listed there either. No Karl's
  program found anywhere yet.
- Sovrn Commerce: account exists but still "Under review" (site review
  pending, re-checked Dec 5, no change). NOTE Dec 5: Sovrn Settings &gt; Site
  lists the Pending site as hoosier-small-town-weekends.vercel.app, not the
  fishing site — the fishing site may never have been submitted to Sovrn, or
  it sits under a different account view; follow up when Sovrn replies.
  Closest bait merchants on Sovrn: Baits.com (10%),
  Fishing Tackle and Bait (1&ndash;5%), Big Bite Baits (no rate shown) —
  revisit once the Sovrn account is approved.
- Tackle Direct (Rakuten), Garmin: Garmin APPLIED Dec 1 via Awin (2%,
  30-day, pending); re-checked Dec 10: still Pending Approval, terms confirmed 2%, 30-day cookie, 45-day auto-validation, Marine
  SKUs excluded. Boat Trader (Awin, "Boats Group" 124170) PENDING, 30-day cookie; Campspot (Awin 22326) JOINED Dec 18, 2026 — 3% per booking, 30-day cookie, verified in Awin Dec 20; link placed on canoe-kayak-rentals.html Dec 20. Awin Dec 1–10: 3 clicks (all SAILO), 0 sales, $0.
  Applied Dec 9 (Supervisor-vetted, terms verified in-network before applying): Piscifun 89509, 10%+ commission, 30-day cookie, AOV $75 — APPROVED Dec 14, 2026 (Awin welcome email), tracked link live on best-reel.html same day; KastKing 47583, 5% all products, 30-day cookie, AOV $100+; Columbia Sportswear CJ 2844548, 8% sale — all three still PENDING, re-checked Dec 10. Dakota Lithium 79634, 7%, AOV $1,000, 30-day cookie — HOLD, its Awin link status shows "Offline". Rapala is NOT in CJ (searched Dec 9 — aggregator listings claiming CJ 4491880 are wrong for this account).
  Rakuten Advertising account EXISTS
  (Hoosier Fishing Directory, SID 4786481, site Active, created Dec 2) —
  Tackle Direct is NOT on Rakuten (verified Dec 2, three directory searches; re-confirmed Dec 9, two more searches),
  so do not keep checking Rakuten for it; watch the Rakuten account for other
  advertisers. Dec 10: Scheels Sports (MID 53843) still "Partnership pending
  approval" in Rakuten — the account's ONLY partnership (Approved filter
  returns zero); public baseline 2–5% last-click by monthly tier. Orvis (MID 38663): Apply button does NOT appear — "Not partnered," program terms not met; publisher profile still 3/4 complete (Eric fills it himself). Bass Pro Shops &amp; Cabela's Canada,
  SAIL, Coolwick and Outback Equipment all "Not partnered." No rates claimed beyond the verified Garmin 2%.
- Booking.com via CJ: DECLINED 12-04-2026 (verified Dec 5 in an UNFILTERED CJ advertiser list — "Booking.com North America", ID 7864295, Lead 4%). Do not reapply until ~Feb 2027. Stay links SWAPPED Dec 5 to Expedia Creator tracked links (18 hotels) + direct hotel booking URLs (8 not on Expedia); town-level "search all stays" links swapped Dec 7 to tracked Expedia Creator search links (11 towns). Dec 6: all 8 direct hotels re-checked on Expedia — still not listed; Holiday Inn Express Plymouth (tracked link expedia.com/affiliate/IFXqyon) added as a third stay for Lake Maxinkuckee (no hotel in Culver itself is on Expedia; Plymouth is ~15 min away), bringing tracked Expedia hotels to 19. Dec 7: Drury Inn & Suites Lafayette (expedia.com/affiliate/i2iK1ei) + Monticello Inn (expedia.com/affiliate/JDuXPFD) added, bringing tracked Expedia hotels to 21; stay blocks added to the Wabash, Tippecanoe, and White River guides; Lafayette town search link added (expedia.com/affiliate/JWc4M2U). Priceline.com via CJ: DECLINED Dec 8, 2026. Do not re-check/use. RVShare via CJ: APPROVED Dec 5, 2026 (accepted Dec 5; Sale 4% on completed stays, $7 per new RV listed, 30-day cookie, ~$900 avg booking value) — tracked CJ link (kqzyfj.com/click-101947178-15734916?url=https%3A%2F%2Frvshare.com%2Frv-rental%2Findiana%2F, property 101947178) live on the stay blocks Dec 6, 2026; Dec 7 the ?url= deep-link parameter was added so the link lands on the Indiana RV rentals page (the bare click URL landed on the RVShare homepage). SAILO, INC via Awin: APPROVED Dec 8, 2026 (aid 92667; up to 5% per completed boat rental, 60-day cookie, ~$1,600 avg order, 9% conversion) — one tracked deep link (awin1.com/cread.php?awinmid=92667&awinaffid=3172017&ued=https%3A%2F%2Fwww.sailo.com%2Fboat-rentals%2FIndiana) live on canoe-kayak-rentals.html Dec 8, 2026; no per-lake SAILO pages found/verified, so no lake-guide links; SAILO's own site blocked the browser with Cloudflare Turnstile, so on-page Indiana listings were not visually confirmed — the tracked link was verified to redirect to the correct SAILO Indiana page with tracking params intact.
- Vrbo via Expedia Group Travel Creator Program: ACCEPTED Nov 30, 2026.
  All 9 Vrbo property links converted to tracked Creator Hub links
  (vrbo.com/affiliate/<code>) Dec 2, 2026 after the Creator Hub password
  was reset; links carry rel="noopener sponsored".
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

Home features one lake/river per build — #1 is Monroe Lake (Dec 1, 2026),
#2 is Lake Wawasee (Dec 1, 2026 daily run),
#3 is St. Joseph River (Dec 2, 2026 daily run),
#4 is Eagle Creek Reservoir (Dec 3, 2026 daily run).
#5 is Maumee River (Dec 4, 2026 daily run).
#6 is Largemouth bass in Indiana (Dec 5, 2026 daily run — first article feature).
#7 is Crappie in Indiana (Dec 5, 2026 daily run — second species deep-dive).
#8 is Catfish in Indiana (Dec 5, 2026 daily run — third species deep-dive).
#9 is Smallmouth Bass in Indiana (Dec 6, 2026 daily run — fourth species deep-dive).
#10 is Walleye in Indiana (Dec 7, 2026 weekly article — fifth species deep-dive).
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
13. `/article-winter-fishing-indiana.html`
14. `/about.html`  15. `/contact.html`  16. `/privacy.html`  17. `/disclosure.html`
18. `/best-fishing-line.html`  19. `/best-tackle-box.html`
20. `/article-best-bass-lures-indiana.html`  21. `/article-spring-crappie-indiana.html`
22. `/article-fall-fishing-indiana.html`  23. `/monroe-lake.html`
24. `/patoka-lake.html`  25. `/brookville-lake.html`  26. `/wabash-river.html`
27. `/tippecanoe-river.html`  28. `/seasonal-species-calendar.html`
29. `/wawasee-lake.html` (new Dec 1, 2026 daily run)
30. `/maxinkuckee-lake.html` (new Dec 2, 2026)
31. `/geist-reservoir.html` (new Dec 2, 2026)
32. `/white-river.html` (new Dec 2, 2026)
33. `/st-joseph-river.html` (new Dec 2, 2026 daily run)
34. `/best-fishing-lakes-indiana.html` (new Dec 2, 2026 — ranked best-of page, 12 lakes + FAQ + FAQPage schema)
35. `/find-a-spot.html` (new Dec 2, 2026 — client-side finder: 12 lakes + 9 rivers by species, region, access, nearby city)
36. `/eagle-creek-reservoir.html` (new Dec 3, 2026 daily run)
37. `/maumee-river.html` (new Dec 4, 2026 daily run)
38. `/article-largemouth-bass-indiana.html` (new Dec 5, 2026 daily run)
39. `/article-crappie-indiana.html` (new Dec 5, 2026 daily run)
40. `/article-catfish-indiana.html` (new Dec 5, 2026 daily run)
41. `/article-smallmouth-bass-indiana.html` (new Dec 6, 2026 daily run)
42. `/article-walleye-indiana.html` (new Dec 7, 2026 weekly article)
43. `/monroe-vs-patoka-lake.html` (new Dec 11, 2026 — head-to-head pilot)
Expect indexing to take weeks; the sitemap does most of the work over time.

## AdSense watch

Apply the first time the site qualifies: 15-30+ original pages,
About/Contact/Privacy live, clean nav, no placeholders, steady traffic.
The site now has 39 pages — the page bar is met; the traffic bar cleared
Dec 3 (27 visitors / 48 views in 7 days across 3 days as of Dec 4), and the only blocker
left is indexing (0 pages indexed as of Dec 4; Search Console last read the
sitemap Dec 3, when it listed 37 pages — the 39-page sitemap is live now).
See ADSENSE-READINESS.md (moved Dec 10, 2026 to ~/workspace/goals/hoosier-fishing-directory-daily-growth/hidden_files/) for the daily check. DO NOT apply until indexing clears (≥2 pages indexed).
Do NOT use baseball's pub ID (pub-5227007751752536) — that is baseball's.

## Daily growth routine

Check fishing Facebook groups for questions and reply helpfully (as the
Hoosier Fishing Directory Page, never as Eric), post 2-3 Pinterest pins a
day, publish or improve one page a day. Weekly article run Mondays (rotation:
gear, spots, seasonal, trip planning, how-tos). Weekly link refresh Fridays
(re-check approvals, swap newly approved links in, fix stale prices and
re-date only after a real re-check).

## Sources

Full per-lake/per-river source list: research-report.md (moved Dec 10, 2026 to ~/workspace/goals/hoosier-fishing-directory-daily-growth/hidden_files/).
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
