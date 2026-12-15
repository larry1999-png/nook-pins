# The Reading Nook Edit

Website (thereadingnookedit.com) plus automatic Pinterest posting for Amazon Associates income.

## How it works
- `content/guides.json` holds every guide: one sub-niche of cozy reading nooks each, with a story, 5 picks (Amazon search links), a styling tip and the Pinterest board it belongs to.
- `scripts/build_site.py` builds the site into `docs/` (served by GitHub Pages), makes 3 pin designs per guide from Pexels photos, and writes one RSS feed per Pinterest board.
- The "Build site and release today's pins" workflow runs every morning. It adds that day's pins to the feeds (3 a day in January, 5 a day from February). Pinterest's auto-publish picks them up within 24 hours.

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
