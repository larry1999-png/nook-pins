# The Reading Nook Edit – Pinterest pin maker

Makes a month of daily Pinterest pins for Amazon Associates: a Pexels photo, the pin design drawn on top, a short story and an Amazon link with the affiliate disclosure.

## Each month (about 10 minutes)
1. In a Claude chat, ask for next month's plan (`content/YYYY-MM.json`: 30 pins, each a different sub-niche, with title, story, Pexels search and Amazon search).
2. GitHub → Actions → "Make this month's pins" → Run workflow.
3. Download `pinterest_YYYY-MM.csv` from the run (or the repo).
4. Pinterest → Settings → Bulk create Pins → upload the CSV. Each pin goes live on its own date at 8pm US Eastern.

## One-time setup
- This repo must be **public** (Pinterest fetches the images from it).
- Settings → Secrets and variables → Actions:
  - Secret `PEXELS_API_KEY` (free from pexels.com/api)
  - Variable `AMAZON_TAG` (your Associates tracking ID, ideally a new one just for Pinterest)
- On Pinterest, create these five boards before the first upload:
  Reading Nooks by Aesthetic · Reading Nooks for Every Reader · Small Space Reading Nooks · Kids & Teen Reading Nooks · Seasonal & Outdoor Reading Nooks

## How the content stays fresh
One niche (cozy reading nooks), a different sub-niche every day: aesthetics (dark academia, cottagecore, Japandi...), readers (fantasy, romance, mystery...), spaces (closet, attic, bay window...), kids and teens, and seasons/outdoors. The script refuses a month where a sub-niche repeats or the same board runs two days in a row, and warns if a sub-niche was used in the previous two months.

## Rules this follows
- Every description ends with "#ad As an Amazon Associate I earn from qualifying purchases."
- No prices on pins (Amazon prices change).
- Links are Amazon search results for the product type, so they never go dead.
