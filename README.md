# Twin Rivers Duck Club: duck outlook app

Daily duck migration outlook for the Cache and Lower White rivers around Brinkley, Arkansas:
migration alert and prime window, weekend-by-weekend odds (mallard, gadwall, green-winged teal,
pintail), Brinkley weather, USGS river levels, flyway map and public-land map.

It's an installable web app. Open the site on your phone, then:
- **iPhone:** Safari > Share > Add to Home Screen
- **Android:** Chrome > Install (or menu > Add to Home screen)

It works without signal too, showing the last copy you opened.

## Layout
- `site/`: the published app (GitHub Pages deploys it on every push to `main`).
- `app/`: app shell (manifest, service worker, icons) and `make_app.py`, which turns the day's
  outlook page into `site/`.

## Roadmap
1. Daily refresh pushes a new `site/` each morning.
2. Move the refresh itself into a scheduled GitHub Action.
3. Push alerts when the migration alert turns prime.
4. Any-location version: all location settings in one config, page reads per-location data.
