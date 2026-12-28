# The Reading Nook Edit

Website (thereadingnookedit.com) plus automatic Pinterest posting for Amazon Associates income.

## How it works
- `content/guides.json` holds every guide: one sub-niche of cozy reading nooks each, with a story, intro, 10 ideas (each with matching product links), 6 tiered picks, costs, sizing, FAQ, a styling tip and the Pinterest board it belongs to.
- `scripts/theme.py` holds the site's look (dark academia design, Dec 2026): CSS, logo, homepage, category hub pages under /nooks/ and the guide template. Self-hosted fonts live in `docs/fonts/`.
- `scripts/build_site.py` builds the site into `docs/` (served by GitHub Pages), makes 3 pin designs per guide from Pexels photos, and writes one RSS feed per Pinterest board.
- The "Build site and release today's pins" workflow runs every morning. It adds that day's pins to the feeds (2 a day, set in `schedule`). Pinterest's auto-publish picks them up within 24 hours.

## Pinterest feeds (Settings → Bulk create Pins → Auto-publish)
| Board | Feed |
|---|---|
| Reading Nooks by Aesthetic | https://thereadingnookedit.com/feeds/reading-nooks-by-aesthetic.xml |
| Reading Nooks for Every Reader | https://thereadingnookedit.com/feeds/reading-nooks-for-every-reader.xml |
| Small Space Reading Nooks | https://thereadingnookedit.com/feeds/small-space-reading-nooks.xml |
| Kids & Teen Reading Nooks | https://thereadingnookedit.com/feeds/kids-teen-reading-nooks.xml |
| Seasonal & Outdoor Reading Nooks | https://thereadingnookedit.com/feeds/seasonal-outdoor-reading-nooks.xml |

## Each month
Ask Claude for the next batch of guides (new sub-niches, more designs for the winners). Add them to `content/guides.json`, extend `schedule` if needed, and the next morning's run builds them.

## Settings
- Secret `PEXELS_API_KEY`, variable `AMAZON_TAG` (readingnook0eb-20).
- `pinterest_verify` in `guides.json`: the code from Pinterest's "Claim website" meta tag.

## Products
Picks link to Amazon searches by default. Add `"asin": "B0XXXXXXX"` to any pick to link straight to that product page instead (the button changes to "View on Amazon").

Brand bonus products (Amazon Creator Connections) live in `products` in `guides.json`, each with its campaign link and end date (`until`). Add `"product": "clip-light"` to a pick to use one. After the end date the pick goes back to its Amazon search by itself. Pages using one show an extra line in the disclosure at the top.

## Photos chosen by eye
The first Pexels result is often wrong ("walnut side table" returns bowls of nuts), so check photos after adding guides. To set one by hand, add it to `content/photo_picks.json` under the guide's slug: `pins` 1-3 or `ideas` 1-10, each with `id`, `photographer`, `url` and `src` (the Pexels large2x address). The next build swaps it in.

## Optional guide fields
- `sections`: extra headed sections shown after the ideas (`title`, `text`).
- `pin_dates`: fixes a seasonal pin to a day, e.g. `{"2": "2027-01-16"}`. Never move a pin that has already gone out.
- `pin_titles`, `pin_desc`, `plan_heading`: wording for guides that don't fit the usual "Reading Nook" pattern.
- Add new guides to the end of the list, so pins already released keep their dates.
