# SALMA 2027 website

Website of SALMA 2027, the 3rd Speech and Audio Language Models Workshop, co-located with NAACL 2027 (June 1–5, 2027, San Francisco, California).
Served by GitHub Pages at <https://salma-workshop.github.io/salma-2027/>.
The 2026 edition is archived at <https://salma-workshop.github.io/salma-2026/>.

## Updating content

Most updates need only a data file:

| What | File |
|---|---|
| Deadlines (home timeline, CFP page, countdown) | `_data/dates.yml` |
| Organizers (add the photo to `assets/img/organizers/`) | `_data/organizers.yml` |
| News items | `_data/news.yml` |
| Past editions | `_data/editions.yml` |
| CFP topics | `_data/topics.yml` |
| Menu | `_data/nav.yml` |
| Conference name, dates, location, contact links | `_config.yml` |

Pages: `index.html` (home), `call-for-papers.html`, `program.html`, `organizers.html`.
Styles: `assets/css/site.css`. Script: `assets/js/site.js`.

## Artwork

`scripts/make_art.py` regenerates `assets/img/hero-bridge.svg`, `logo-mark.svg` and `favicon.svg` (Python 3, standard library only).
The hero is the Golden Gate Bridge at golden hour, seen from the Marin Headlands (1920x720, anchored bottom-right so narrow screens crop the left side).
`og-image.png`, `favicon-32.png` and `apple-touch-icon.png` are static exports of that artwork.

## Local preview

```sh
bundle install
bundle exec jekyll serve   # http://127.0.0.1:4000/salma-2027/
```
