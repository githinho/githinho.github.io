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

## Adding a photo series

1. Put the photos in `images/photos/<album>/`, named `<album>-1.jpg`, `<album>-2.jpg`, ... in the order they should appear (2048px on the long side works well).
2. Make the small copies and size data the site needs:

   ```bash
   pip3 install pillow   # once
   python3 scripts/build_albums.py
   ```

   This writes `images/photos/<album>/thumbs/`, updates `_data/albums.yml`, and creates `_photos/<album>.md` if it is missing.
3. Edit `_photos/<album>.md`: `title`, `description`, `year`, `country`, and `photos.main` (the number of the cover photo).
4. Commit the photos, thumbs, `_data/albums.yml` and the page.

The gallery at `/photos/` lists every page in `_photos/`, newest `added` first, with a filter by `country`.

## License

The code is licensed under MIT license ([LICENSE-CODE.md](LICENSE-CODE.md)). All images in the `images` folder are licensed under CC BY-SA 4.0 license ([LICENSE-IMAGES.md](LICENSE-IMAGES.md)).
