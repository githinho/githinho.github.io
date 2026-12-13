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
   - `albums`: optional list of photo series to show under the post, by their `set` name, e.g. `[rome, rome2]`
3. Write the story in Markdown. Add photos with
   `{% include trip-photo.html set="rome" n=3 %}` for a photo from a series (its caption is the photo's name, see below; add `caption="..."` to use a different one), or
   `{% include trip-photo.html src="/images/trips/2025-rome/x.jpg" caption="..." %}` for any other image in the repo.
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

   This writes `images/photos/<album>/thumbs/`, updates `_data/albums.yml`, creates `_photos/<album>.md` if it is missing, and adds an empty line per photo to `_data/photo_names/<album>.yml`.
3. Edit `_photos/<album>.md`: `title`, `description`, `year`, `country`, and `photos.main` (the number of the cover photo).
4. Name the photos in `_data/photo_names/<album>.yml` (see below).
5. Commit the photos, thumbs, `_data/` files and the page.

The gallery at `/photos/` lists every page in `_photos/`, newest `added` first, with a filter by `country`.

## Naming photos

Every album has a file `_data/photo_names/<album>.yml` with one line per photo number:

```yaml
1: Old town from the city walls
2: Stradun at night
3:
```

The name is shown under the photo on the album page, at the bottom of the lightbox and under the photo in trip posts, and it is the photo's alt text (what screen readers and search engines read). Photos with no name yet show no caption and get "Photo N from <album>" as alt text. Put a name in quotes if it has a `:` or `#`.

## License

The code is licensed under MIT license ([LICENSE-CODE.md](LICENSE-CODE.md)). All images in the `images` folder are licensed under CC BY-SA 4.0 license ([LICENSE-IMAGES.md](LICENSE-IMAGES.md)).
