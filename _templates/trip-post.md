---
# Copy this file to _posts/YYYY-MM-DD-short-name.md (the date is the post date)
# and fill it in. Lines starting with # are comments; delete what you don't need.
title: "Three days in Lisbon"
date: 2025-06-20 18:00:00 +0200
location: Lisbon, Portugal          # optional, shown under the title and in lists
trip_dates: June 2025               # optional, free text
description: >-
  One or two sentences about the trip. Shown at the top of the post
  and on the home page and Posts list.
image: /images/photos/lisboa/lisboa-1.jpg   # optional cover photo, any image in the repo; also the preview image when the post is shared
albums: [lisboa]                    # optional, photo series (folder names in images/photos/) shown under the post
---

Write the story of the trip here in Markdown.

Add a photo from a photo series. Its caption is the photo's name from
_data/photo_names/lisboa.yml; add caption="..." to use a different one:

{% include trip-photo.html set="lisboa" n=3 %}

Or any other photo kept in the repo, e.g. in images/trips/2025-lisbon/:

{% include trip-photo.html src="/images/trips/2025-lisbon/tram.jpg" caption="Tram 28" %}

Then run python3 scripts/build_albums.py, so the cover and photos get light WebP copies.
