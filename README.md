# Hoosier Fishing Directory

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
- `winter-fishing-indiana-2026-27.html` — Indiana winter fishing 2026–27 hub: steelhead now (DNR Nov 24, 2026), first ice in the north, sauger below the Ohio River dams, Dec 31 trout deadline, license expiry Mar 31, 2027, 2026–27 ice gear, 2027 tournament dates; featured on the homepage Dec 10, 2026.
- `monroe-vs-patoka-lake.html` — Monroe vs Patoka head-to-head pilot (Dec 11, 2026, Eric-approved from the overnight study): lead story, verdict above the fold, DNR-verified comparison table, verdicts by angler (families/bass/crappie/kayaks), honest drawbacks; linked from both lake guides + lakes hub. Test: beat the site's 73% average bounce and lift Monroe/Patoka guide visits within two weeks (Dec 11–25, 2026); if it fails, stop at one pilot.
- `first-trip.html` — license prices verified from DNR (resident annual $23,
  nonresident $60, 1-day $10/$15, trout/salmon stamp $11, senior $3)
- `about.html`, `privacy.html`, `disclosure.html`, `contact.html`
- `articles.html` + articles: `article-winter-fishing-indiana.html`,
  `article-best-bass-lures-indiana.html`, `article-spring-crappie-indiana.html`,
  `article-fall-fishing-indiana.html`, `article-christmas-gifts-anglers.html`,
  `article-largemouth-bass-indiana.html` (new Dec 5, 2026 daily run — species deep-dive),
  `article-crappie-indiana.html` (new Dec 5, 2026 daily run — species deep-dive),
  `article-catfish-indiana.html` (new Dec 5, 2026 daily run — species deep-dive),
  `article-smallmouth-bass-indiana.html` (new Dec 6, 2026 daily run — species deep-dive)
  (Christmas guide comes down from the site Dec 23, 2026 — the Facebook post
  stays up; cron fishing-christmas-takedown-dec23)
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
29. `/article-christmas-gifts-anglers.html` (last — comes down Dec 23, 2026)
30. `/wawasee-lake.html` (new Dec 1, 2026 daily run)
31. `/maxinkuckee-lake.html` (new Dec 2, 2026)
32. `/geist-reservoir.html` (new Dec 2, 2026)
33. `/white-river.html` (new Dec 2, 2026)
34. `/st-joseph-river.html` (new Dec 2, 2026 daily run)
35. `/best-fishing-lakes-indiana.html` (new Dec 2, 2026 — ranked best-of page, 12 lakes + FAQ + FAQPage schema)
36. `/find-a-spot.html` (new Dec 2, 2026 — client-side finder: 12 lakes + 9 rivers by species, region, access, nearby city)
37. `/eagle-creek-reservoir.html` (new Dec 3, 2026 daily run)
38. `/maumee-river.html` (new Dec 4, 2026 daily run)
39. `/article-largemouth-bass-indiana.html` (new Dec 5, 2026 daily run)
40. `/article-crappie-indiana.html` (new Dec 5, 2026 daily run)
41. `/article-catfish-indiana.html` (new Dec 5, 2026 daily run)
42. `/article-smallmouth-bass-indiana.html` (new Dec 6, 2026 daily run)
43. `/article-walleye-indiana.html` (new Dec 7, 2026 weekly article)
44. `/monroe-vs-patoka-lake.html` (new Dec 11, 2026 — head-to-head pilot)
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
