# Blood Web mobile benchmarks

## Blood Web on Cloud Run vs GitHub Pages

[Native server](https://blood.docsalot.dev/introduction) · [Static copy](https://slashml.github.io/blood-web/optimized/introduction/) · [Six PageSpeed reports](native-results.csv)

| Site | Performance | FCP (s) | LCP (s) | TBT (ms) | CLS | Speed Index (s) |
|---|---:|---:|---:|---:|---:|---:|
| Blood Web on Cloud Run | 100 | 0.8 | 0.8 | 0 | 0 | 0.8 |
| GitHub Pages | 100 | 0.8 | 0.8 | 0 | 0 | 0.8 |

On December 26, 2026 we tested the optimized introduction in three paired rounds with PageSpeed Insights (Lighthouse 13.9.0, mobile, Moto G Power, slow 4G). All six runs matched at the precision displayed by Google. The reader uses the same template with host-specific URLs, hosting copy and indexing directives. We verified the native routes before testing, so this does not establish cold-start latency or throughput.

Run `python3 bench/mobile/benchmark.py --csv bench/mobile/native-results.csv` for the medians. For a fresh API comparison, use `python3 bench/mobile/benchmark.py --urls bench/mobile/native.json --run bench/mobile/runs/native` with your own API key.

## Optimized reader

[Open the optimized introduction](https://slashml.github.io/blood-web/optimized/introduction/) · [15 individual reports](optimized-results.csv) · [Test URLs](optimized.json) · [Deployed snapshot](https://github.com/slashml/blood-web/tree/6813b844a75d3531feb0d5bdcee634acdee1ee01)

| Site | Performance | FCP (s) | LCP (s) | TBT (ms) | CLS | Speed Index (s) |
|---|---:|---:|---:|---:|---:|---:|
| Blood Web optimized | 100 | 0.8 | 0.8 | 0 | 0 | 0.8 |
| Blood Web | 100 | 1.1 | 1.1 | 0 | 0 | 1.1 |
| Blume | 100 | 0.9 | 1.5 | 0 | 0 | 0.9 |
| Astro Starlight | 100 | 0.9 | 0.9 | 0 | 0 | 0.9 |
| Mintlify | 97 | 0.9 | 2.4 | 30 | 0.078 | 1.5 |

Three rounds on December 26, 2026 around 11:04 pm Eastern. Each column shows the median of Google PageSpeed Insights mobile readings (Lighthouse 13.9.0, Moto G Power, slow 4G). Both Blood Web builds, Blume and Astro share GitHub Pages. Mintlify ran on its own preview host. This compares different frontends and layouts. It does not measure native server throughput.

The optimized reader painted at 0.8 s in all three runs, down from 1.1 s with the previous bundle. Compressed HTML fell from 50,476 to 4,990 bytes. That excludes the separate 34,772-byte font, JavaScript and CSS. Each guide has a direct route, inline layout styles and shared, fingerprinted assets. Search downloads its index on demand. Desktop hover suggests the next guide for prefetch. GitHub Pages supplied a 600-second cache lifetime. The changes were tested together, so individual contributions are unknown.

Blume's LCP ranged from 0.9 to 1.5 s and Mintlify's from 0.9 to 2.7 s. Small differences between rounded lab measurements may vary on repeat runs.

From the repository root, recalculate the table or build the reader variants from the checked-in snapshot with Python 3.10+.

```sh
python3 bench/mobile/benchmark.py --csv bench/mobile/optimized-results.csv
python3 bench/mobile/reader.py
(cd bench/mobile && python3 -m unittest)
```

Publish the generated directories under `/blood-web/` with the other static builds described below. Use a clean output directory for each release. For fresh API runs with your own key, run `python3 bench/mobile/benchmark.py --urls bench/mobile/optimized.json --run bench/mobile/runs/optimized`. This submits 15 requests if all five URLs remain live. Remove Mintlify from a copy of the configuration if the temporary preview expires.

## Same CDN

| Site | Performance | FCP (s) | LCP (s) | TBT (ms) | CLS | Speed Index (s) |
|---|---:|---:|---:|---:|---:|---:|
| Blood Web | 100 | 1.1 | 1.1 | 0 | 0 | 1.1 |
| Blood Web control | 100 | 1.1 | 1.1 | 0 | 0.003 | 1.1 |
| Blume | 100 | 0.9 | 1.5 | 0 | 0 | 0.9 |
| Astro Starlight | 100 | 0.9 | 0.9 | 0 | 0 | 0.9 |

[All 12 PageSpeed reports](pages-results.csv) · [Live URLs](pages.json) · [Published files](https://github.com/slashml/blood-web/tree/e4444879c81ecc5b2568388078f12c5eb735f91d)

On December 26, 2026 we ran three rounds on GitHub Pages with all four introductions on the same origin. Values are medians of the displayed mobile results from Lighthouse 13.9.0, emulated Moto G Power on slow 4G. These measure static page loads. GitHub Pages serves the files directly. The Blood executable plays no role in these requests. All builds use the same guides, with different layouts and bundles.

The control restores the previous headline sizing and font swap. Blood Web now scales the headline on narrow screens and keeps the fallback font if the custom font arrives late. CLS was 0 in all three fixed runs and 0.003, 0.003 and 0 in the control. The earlier 0.087 came from another host under different conditions. The typography change alone cannot explain that whole difference.

Recalculate offline with `python3 bench/mobile/benchmark.py --csv bench/mobile/pages-results.csv`. To rerun with an API key as described below, use `python3 bench/mobile/benchmark.py --urls bench/mobile/pages.json --run bench/mobile/runs/pages`. To rebuild only the two reader variants, run `python3 bench/mobile/reader.py`. The full build below includes both.

## Earlier mixed hosting comparison

Run this from the repository root with Python 3.10+ to recompute the medians offline.

```sh
python3 bench/mobile/benchmark.py
```

### December 26, 2026

| Site | Performance | FCP (s) | LCP (s) | TBT (ms) | CLS | Speed Index (s) |
|---|---:|---:|---:|---:|---:|---:|
| Blood Web | 98 | 1.1 | 1.1 | 0 | 0.087 | 1.1 |
| Mintlify | 96 | 0.9 | 0.9 | 50 | 0.078 | 1.6 |
| Blume | 100 | 0.9 | 0.9 | 0 | 0 | 0.9 |
| Astro Starlight | 100 | 0.9 | 0.9 | 0 | 0 | 0.9 |

[All 12 readings and Google reports](results.csv) · [Tested URLs](urls.json)

Each column is the median of three displayed mobile readings per site. PageSpeed Insights used Lighthouse 13.9.0, a Moto G Power simulation, slow 4G and an initial page load. Blood Web and Mintlify were tested together around 10:30 pm Eastern. Blume and Astro Starlight were tested together about 15 minutes later. Each report link identifies one run. The table uses the rounded values displayed by Google.

Higher performance scores are better. Lower values are better for the other columns. FCP measures first content, LCP measures the largest visible content element, TBT measures blocking time, CLS measures layout shifts and Speed Index measures how quickly the page becomes visually complete.

These are **deployed page comparisons**. Blood Web serves a custom introduction with all six guides bundled into [one HTML reader](../../docs/public/index.html) on DocsAlot. The other builds render the introduction from the [six MDX guides](../../docs/content). Mintlify uses its own hosting. Blume and Starlight share GitHub Pages. Themes, navigation, scripts, fonts, caching and CDNs vary. Three lab runs give a snapshot. For identical-byte HTTP throughput see [the folder benchmark](../folder/).

## Run new tests

1. Check [urls.json](urls.json). The Mintlify preview was temporary. Replace expired URLs with your own public deployments in a copy of that file, or remove unavailable sites and label the subset.
2. For the original procedure, open [PageSpeed Insights](https://pagespeed.web.dev/), test each direct URL three times and record the Mobile results and share links. Keep the trailing slashes on GitHub Pages. Use a copy of [results.csv](results.csv) with one row per run. Run `python3 bench/mobile/benchmark.py --csv my-results.csv`.
3. For an automated repeat, enable Google's PageSpeed Insights API and export your own `PSI_API_KEY` in your shell. The script submits public URLs to Google. A full run uses 12 API requests. Shared anonymous quota can be exhausted. Run from the repository root.

```sh
cd bench/mobile
python3 benchmark.py --run runs/repeat --urls urls.json
python3 benchmark.py --csv runs/repeat/results.csv
python3 -m unittest
```

The runner checks for the introduction, rotates site order across three rounds, and writes each Lighthouse result and a CSV in a new directory. Use a fresh output path each time. Failed audits stop the run. The API returns higher precision and may use a newer Lighthouse version. Keep those runs separate from the saved browser data.

## Rebuild the sites

Use Node 24.21, npm and Python 3.10+. Run these commands from the repository root.

```sh
./docs/prepare.sh
python3 bench/mobile/build.py
```

- **Blood Web** — [install the server](../../README.md#quick-start), then run `blood-web serve docs/dist`. The packaging script copies the precompiled reader and Markdown files. See [how the reader is built](../../docs/README.md).
- **Mintlify** — run `cd bench/mobile/work/mintlify` and `npx mint@4.3.206 validate`. Publish that directory as the root of your own Mintlify site. For a temporary preview run `npx mint@4.3.206 deploy --subdomain YOUR-UNIQUE-NAME`, then follow the CLI's Git push instructions in a separate clone. Keep the write token private.
- **GitHub Pages builds** — publish the contents of `bench/mobile/work/pages/` including `.nojekyll` to a static host under `/blood-web/`. To preview, run `cd bench/mobile/work && mkdir -p preview && ln -s ../pages preview/blood-web && python3 -m http.server 8181 --directory preview`. Visit `http://localhost:8181/blood-web/`. To change the domain or base path, edit the two framework configs and the Starlight link prefix in `build.py`, plus the base in `reader.py`. Update your test URLs after deployment.

The builder regenerates selected subdirectories in ignored `work/`. Pass `astro`, `blume` or `mintlify` to build one. It adjusts two references to the original host, maps the getting-started cards to Starlight components and prefixes internal links for GitHub Pages. The npm lockfiles pin the static builds. Mintlify controls its hosted renderer. [Published static snapshot](https://github.com/slashml/blood-web/tree/23f99a7117014fac52cc8b2cb9d451869100dfea).
