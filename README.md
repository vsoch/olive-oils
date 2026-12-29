# Olive Oil Girl: The Bottles

A Jekyll site for GitHub Pages with one page per bottle of extra virgin
olive oil: photos of the front and back, the producer, the olives, and
whatever is interesting about either. The posts from the
[Olive Oil Girl](https://olive-oil-girl.blogspot.com/) blog were moved here,
onto the pages of the places and bottles they are about.

## Where things are

| Path | What it holds | Published |
| --- | --- | --- |
| `_oils/<oil>.md` | One page per bottle: facts in the front matter, the write-up below it | yes |
| `assets/photos/<oil>/` | The photos the page shows: resized, no EXIF data | yes |
| `inbox/` | Where new photos and zips are dropped; emptied by `scripts/inbox.py` | no, git ignores it |
| `originals/<oil>/` | The untouched photo files for a bottle or place | no, git ignores it |
| `originals/unsorted/<date>/` | Photos not matched to anything yet, by the day they were taken | no, git ignores it |
| `_places/<place>.md` | One page per mill, tasting room, shop or market visited | yes |
| `_learning/<article>` | The Learning articles, sorted by `order` | yes |
| `_data/closures.yml` | The kinds of tops on the Caps and corks page; an oil picks one with `closure_type` | yes |
| `_data/stories.yml` | Which pages hold each old blog post, for the "More of the story" links | yes |
| `_data/stats.yml` | The assumptions behind the stats page | yes |
| `banner:` at the top of `places.html`, `learning.html`, `timeline.html` and `about.md` | The wide picture at the top of that page (a file in `assets/photos/`) | yes |
| `_data/favorites.yml` | My favorites month by month (the last month is the current favorite on the main page), the awards and favorite producers | yes |
| `_data/awards.yml` | The competitions and seals, described | yes |
| `_data/map.yml` | The points on the map, and which oils go with each | yes |
| `_data/shelf.yml` | One entry per photo of the whole shelf, with the bottle count | yes |
| `templates/oil.md` | The blank page, with every field explained | no |
| `scripts/` | Photo handling and the to-do list | no |
| `_layouts/`, `_includes/`, `assets/css`, `assets/js` | The site's look | yes |
| `index.html`, `favorites.html`, `places.html`, `learning.html`, `olives.md`, `map.html`, `awards.html`, `shelf.html`, `farewells.html`, `stats.html`, `timeline.html`, `search.html`, `about.md` | The gallery, favorites, places, learning, the olives of 2012, the map, awards, shelf counts, farewells, stats, timeline, search and about pages | yes |

`<oil>` is the same name everywhere: `producer-oil[-harvest]`, lower case
with hyphens, for example `sciabica-mission-2025`.

## Adding bottles

1. Drop the photos in `inbox/`. Any names, any order; a zip is fine.
2. `scripts/inbox.py` empties the inbox into `originals/unsorted/<date>/`,
   drops exact duplicates, and writes numbered contact sheets and a manifest
   of everything unsorted to `.work/`.
3. For each bottle, file its photos:
   `scripts/add_photo.py originals/unsorted/2026-04-15/IMG_1234.HEIC sciabica-mission-2025 front`
   (and `back`, and any extra such as `neck`). This moves the original to
   `originals/` and writes the copy for the site. It prints the date the
   photo was taken.
4. Copy `templates/oil.md` to `_oils/<oil>.md` and fill it in. Facts come
   from the label or from a source listed under `sources`; a field nobody
   can confirm stays empty and the page leaves that row out.
5. `scripts/status.py` lists what every page still lacks.
   `scripts/status.py --photos` is just the photos to take.

A reshoot replaces a photo: `scripts/add_photo.py NEW.jpg <oil> back --replace`.

## One page per oil

An oil gets one page however many bottles of it there have been. A second
bottle raises `bottles:` on that page; if it differs (another harvest,
another olive), say so in the text and add its photos as extras. The stats
page multiplies `ml:` by `bottles:`.

A place's photos live in `assets/photos/<place>/`, filed the same way:
`scripts/add_photo.py PHOTO sciabicas-modesto sign`. An oil links to where it
was bought with `place: <place>`.

A date you only know roughly still goes in `acquired:` as a real date, so the
timeline can sort it, and `acquired_about: "Late November 2026"` is what the
page shows. A place page with `hosted: true` says Hosted instead of Visited.

## Farewells

When a bottle goes, take a picture of its dates first. On its page, `mine`
has one entry per bottle: `name`, `harvest`, `made`, `best_by` (as printed),
and `note`. An entry with a `farewell:` date is gone, and one without is one
you are keeping. Bottles that are unopened or in use do not go in. `best_by_date` and `from_date` are the same dates as YYYY-MM-DD, for the
plot, which shows up once there are two different best by dates.
`farewell_photos` is a list like `photos.extra`; `wide: true` gives a picture
the whole row. The Farewells page fills
itself in from these. `bottles:` does not change.

## The map

A new oil needs a line under `from` in `_data/map.yml`, and a spot if the town
is new. If the page has a `place:`, the map already knows where it was bought.
`bought` is for a shop with no page, or for more than one shop. A place page
is linked to the map when `spots` has the same name as it, and
`/map/?view=bought&spot=eataly-toronto` opens the map on one.
Leaflet and its clustering plugin are in `assets/leaflet/`; the background
map comes from OpenStreetMap when somebody opens the page.

## Awards

An oil with a medal on the bottle has `awards:`, one line each: `competition`
(an `id` in `_data/awards.yml`), `award`, `year` (empty when it cannot be
read), `photo` (a square picture in `assets/photos/awards/`, cut out of a
bottle picture), and `note`. The Awards page and the oil's page show them.
Only what is on the bottle counts. The seals on the Awards page come from
`certifications:`; a new spelling goes under `match` in `_data/awards.yml`.

## Things you edit by hand

- **Your comments on a bottle**: `my_notes` in its page. Anything written
  there shows in a highlighted box; left empty, nothing shows.
- **Favorites**: `_data/favorites.yml`. Add a month at the end of `months` and it becomes the current favorite on the main page and at the top of the Favorites page.
- **A new shelf count**: file the photo with
  `scripts/add_photo.py PHOTO shelf 2027-01-15` and add an entry to
  `_data/shelf.yml`.

## Privacy

Phone photos record when and often where they were taken. The originals
never leave this machine: `inbox/` and `originals/` are in `.gitignore`.
The copies under `assets/photos/` are written as new images with no EXIF
data at all.

## Setup

The scripts need Python 3 with Pillow:

    python3 -m venv .venv
    .venv/bin/pip install -r scripts/requirements.txt
    .venv/bin/python scripts/status.py

`scripts/check.py` looks for broken links in a built copy of the site.

To preview the site, with Ruby installed:

    bundle config set --local path vendor/bundle
    bundle install
    bundle exec jekyll serve

## Publishing

Push to GitHub, then Settings → Pages → Deploy from a branch → `main`,
`/ (root)`. GitHub builds it; no workflow is needed. For a project site
(`https://<user>.github.io/<repo>/`) set `baseurl: "/<repo>"` in
`_config.yml` first.
