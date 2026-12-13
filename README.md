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
   `{% include trip-photo.html set="rome" n=3 caption="..." %}` for a photo from a series, or
   `{% include trip-photo.html src="/images/trips/2025-rome/x.jpg" %}` for any other image in the repo.
4. Preview with `bundle exec jekyll serve` and open http://localhost:4000/posts/.

Posts use the `trip` layout by default (set in `_config.yml`).

## Adding a photo series

1. Put the photos in `images/photos/<set>/` named `<set>-1.jpg`, `<set>-2.jpg`, ...
2. Add `_photos/<set>.md` like the existing ones (`layout: photo_set`, `photos.set`, `photos.size`, `photos.main` for the cover photo).
3. To put it on the map at the top of /photos/, add a line to [`_data/places.yml`](_data/places.yml):
   `<set>: { lat: 43.5081, lng: 16.4402 }` (latitude first; right-click the spot on openstreetmap.org to get the numbers).

## License

The code is licensed under MIT license ([LICENSE-CODE.md](LICENSE-CODE.md)). All images in the `images` folder are licensed under CC BY-SA 4.0 license ([LICENSE-IMAGES.md](LICENSE-IMAGES.md)).
