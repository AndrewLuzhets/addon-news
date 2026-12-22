# Add-on news

One place for the update and sale news shown inside Andrew Luzhetskyi's Blender add-ons
(the news rows at the top of each add-on's panel and in its Help menu).

Each add-on reads its own file:

| Add-on | Address |
|---|---|
| ABO Connect | https://andrewluzhets.github.io/addon-news/abo_connect/news.json |
| MapGen | https://andrewluzhets.github.io/addon-news/mapgen/news.json |
| OpenSet Connect | https://andrewluzhets.github.io/addon-news/openset_connect/news.json (read from 1.1) |

MapGen 1.2.0 and newer read the address above. MapGen 1.1.x still reads its old address,
https://andrewluzhets.github.io/mapgen/news.json (in the `mapgen` repo): change that file too when MapGen gets news.

## How to post news

Edit on GitHub (the pencil icon) or locally, then commit to `main`. A GitHub Action checks the files and
publishes them in about a minute. If a check fails, the Action shows why and nothing changes online.
Add-ons check at most once a day, so buyers see news within a day.

- **New version of an add-on:** edit `src/latest/<addon>.json`: `version`, `notes_url` (the Superhive page),
  `whats_new` (one or two plain sentences; shown as the tooltip).
- **A sale:** add an entry to `src/sales.json`. Every add-on shows it, except the add-on on sale itself
  and any add-on the buyer already has:

```json
[
  {
    "id": "openset-2027-01",
    "text": "OpenSet Connect 30% Off",
    "url": "https://superhivemarket.com/products/openset-connect",
    "product": "openset_connect",
    "modules": ["openset_connect"],
    "start": "2027-01-12",
    "end": "2027-01-22"
  }
]
```

  `id` must be new for each sale (Hide remembers it). `end` is required. The tooltip uses the product's
  `blurb` from `src/products.json`. Remove old sales whenever you like; ended ones are never shown.
- **A new add-on:** add it to `src/products.json` and add `src/latest/<id>.json`.

Check locally before pushing: `python build.py --check`.

Rules the add-ons follow (from `~/.claude/rules/addon-help-menu.md`): only superhivemarket.com links open, at most
two rows, an X hides each item for good, nothing while a job runs, sales never in free editions.
