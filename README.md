# edruzin.me

Personal website

## Development

```bash
# install asdf
# docs: https://asdf-vm.com/guide/getting-started.html
brew install asdf

asdf plugin add ruby
brew install openssl@3 readline libyaml gmp

asdf install
asdf reshim
gem install bundler

# install dependencies
bundle install

# run development server
bundle exec jekyll serve
```

## Writing a trip post

1. Copy [`_templates/trip-post.md`](_templates/trip-post.md) to `_posts/YYYY-MM-DD-short-name.md`.
2. Fill in the front matter:
   - `title`, `date` (required)
   - `description`: one or two sentences, shown at the top of the post and in the post lists
   - `location`, `trip_dates`: optional, shown under the title
   - `image`: optional cover photo, e.g. `/images/photos/rome/rome-1.jpg`. It is also the preview image when the post is shared on social media or in chat apps
   - `albums`: optional list of photo series to show under the post, by their `set` name, e.g. `[rome, rome2]`. Each of those album pages then links back to the post ("From the trip: ...").
3. Write the story in Markdown. Add photos with
   `{% include trip-photo.html set="rome" n=3 caption="..." %}` for a photo from a series, or
   `{% include trip-photo.html src="/images/trips/2025-rome/x.jpg" %}` for any other image in the repo.
4. Run `python3 scripts/build_albums.py`. It makes light WebP copies of the post's cover and photos in `images/sized/` (480 to 1600px wide), so phones download a small file and big screens still get a sharp one. Commit them with the post.
5. Preview with `bundle exec jekyll serve` and open http://localhost:4000/posts/.

Posts use the `trip` layout by default (set in `_config.yml`).

## Adding a photo series

1. Put the photos in `images/photos/<album>/`, named `<album>-1.jpg`, `<album>-2.jpg`, ... in the order they should appear (2048px on the long side works well).
2. Make the small copies and size data the site needs:

   ```bash
   pip3 install pillow   # once
   python3 scripts/build_albums.py
   ```

   This writes `images/photos/<album>/thumbs/` and `images/photos/<album>/web/` (light WebP copies), updates `_data/albums.yml`, and creates `_photos/<album>.md` if it is missing.
3. Edit `_photos/<album>.md`: `title`, `description`, `year`, `country`, and `photos.main` (the number of the cover photo).
4. Commit the photos, `thumbs/`, `web/`, `_data/albums.yml` and the page.
5. To put it on the map at the top of /photos/, add a line to [`_data/places.yml`](_data/places.yml):
   `<album>: { lat: 43.5081, lng: 16.4402 }` (latitude first; right-click the spot on openstreetmap.org to get the numbers).

The gallery at `/photos/` lists every page in `_photos/`, newest `added` first, with a filter by `country`.

## Checks on pull requests

[`.github/workflows/build.yml`](.github/workflows/build.yml) runs on every pull request. It fails if a photo was added without running `scripts/build_albums.py` (check locally with `python3 scripts/build_albums.py --check`), or if the site doesn't build.

## Hidden from search

Every page has `<meta name="robots" content="noindex">` (in `_includes/head.html`), and `vercel.json` sends an `X-Robots-Tag: noindex` header for every file, photos included. There is deliberately no `robots.txt` that blocks crawlers: search engines would then never see the noindex and could still list the pages by URL.

## License

The code is licensed under MIT license ([LICENSE-CODE.md](LICENSE-CODE.md)). All images in the `images` folder are licensed under CC BY-SA 4.0 license ([LICENSE-IMAGES.md](LICENSE-IMAGES.md)).
