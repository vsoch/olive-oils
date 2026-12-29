---
# Copy to _oils/<slug>.md. The slug is producer-oil[-harvest], lower case
# with hyphens, e.g. sciabica-mission-2025. Photos for the page live in
# assets/photos/<slug>/. Leave a field empty when the bottle does not say
# and no source confirms it; the page simply leaves that row out.

title: ""              # the oil as you would say it: "Sciabica's Mission"
summary: ""            # one sentence for the gallery card

producer: ""
producer_kind: ""    # leave empty for a real producer; "shop" or "brand" when somebody else makes it
producer_url: ""
country: ""
region: ""             # state, province, appellation or town
cultivars: []          # olive varieties, e.g. [Arbequina, Koroneiki]

harvest: ""            # as printed: "2025", "Fall 2025", "2025/26"
best_by: ""            # as printed
size: ""               # as printed: "500 ml"
ml:                    # the same as a number, for the stats page: 500
bottles: 1             # how many of this oil you have had; one page per oil
certifications: []     # e.g. [COOC, Organic, DOP]

# The top of the bottle, for the Caps and corks page. `closure_type` is one
# of the names in _data/closures.yml; `closure` says it in a few words.
closure_type: ""       # e.g. cork-stopper, screw-cap, pop-up-pourer, tap
closure: ""            # e.g. "A cork with a wooden top, under red wax"

acquired:              # YYYY-MM-DD, from the date on the first photo
acquired_from: ""      # shop, mill, market, gift
place: ""              # or the name of its page in _places/, which links to it
price: ""
blog_posts: []         # e.g. [{title: "Old Town Oil in Chicago", url: "https://..."}]

photos:
  front: front.jpg
  back: back.jpg
  top: top.jpg         # optional: the cap, cork or spout, close up
  extra: []            # e.g. [{file: neck.jpg, caption: "The neck tag"}]

# Optional: medals on the bottle. See "Awards" in README.md.
# awards:
#   - {competition: la, award: "Gold", year: "2026", photo: name-of-oil-la.jpg}

# Optional: the bottles you have the dates for, and the goodbyes. See
# "Farewells" in README.md.
# mine:
#   - {name: "Lot 123", harvest: "2025", best_by: "October 2027", best_by_date: 2027-10-31, farewell: 2026-12-28}
# farewell_photos:
#   - {file: farewell-dates.jpg, caption: "The dates"}

# Shots still wanted. Missing front or back photos are noticed without
# listing them here; use this for a photo that exists but is not good
# enough, e.g. ["back: harvest date is under glare"].
reshoot: []

# Your own comments. Optional. When there is something here it shows on the
# page in a highlighted box. Write under the | line, indented two spaces;
# blank lines make paragraphs.
my_notes_about: ""    # "taste" makes the title "How did it taste?" instead of "What I think"
my_notes: |


sources:               # where the facts below came from
  - title: ""
    url: ""
---

## Who makes it

## The olives

## The bottle

## Fun facts
