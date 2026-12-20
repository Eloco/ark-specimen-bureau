# Ark Specimen Bureau · ARK SPECIMEN BUREAU

**语言 / Languages:** [中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [العربية](README.ar.md) · [Русский](README.ru.md)

A **draw-by-country** web card game built on real biodiversity data. Single-file HTML, no backend, no accounts; progress lives in browser localStorage.

**Play online:** https://eloco.github.io/ark-specimen-bureau/

> The pools are not invented: each country's pool is its **native species** (the `native` flag in iNaturalist place checklists, backed by each checklist's establishment_means), photos are by real observers, and rarity is the **actual IUCN Red List status**.

![Collect page](docs/screenshot-collect.png)
![Codex](docs/screenshot-codex.png)

## From data to card pool

| Step | Action | Checkable endpoint |
|---|---|---|
| Fetch | Query iNaturalist `species_counts?native=true` for 33 countries (place_id in `PLACES` in `tools/fetch_species.py`) | Raw responses under `cache/` |
| Verify names | Send every scientific name to GBIF `species/match`; judge accepted name vs synonym | `data/gbif-report.json` |
| Grade | IUCN status from the field transcribed by iNat; unassessed = NE | Column 6 of `data/species.json` |
| Tabulate | One row per species; last columns carry native country codes | `rows` in `data/species.json` |
| Pool | Front end inlines `DB_RAW` and puts cards into pools by country code | Search `DB_RAW` in `index.html` |

The chain is one-way: a card appears in a country's pool only because it is native there, regardless of observation heat or photo quality.

## How to play

| Action | Real counterpart | Rule |
| --- | --- | --- |
| Draw by country | Native species of each country | Pool = native species; draws are random in-pool, with a 30% chance to prefer assessed species when the country has any |
| Codex browsing | List / collection | “My Collection” shows collected cards; “Full List” pages through all 3,847 cards (uncollected dimmed and marked “Not collected”), group filter **Animals / Plants / Fungi / Fossils**, 60 per page, “Load 120 more” to continue |
| Rarity | IUCN Red List | EX 6★ / CR 5★ / EN 4★ / VU 3★ / NT·DD 2★ / LC 1★ / Not Evaluated NE 1★ / Domesticated 2★ |
| Insert card | Describing a new species | Type a scientific name; GBIF checks it live and judges “accepted name / synonym / suspected new species” |
| Discard pile | Extinction (EX) | Moves to the cemetery, leaves the pool, refunds 8 gene points |
| Rediscovery | Lazarus species | 6 gene points, 45% success; returns one rarity tier higher |
| Variant cards | Breed / Subspecies / Hybrid / Melanism / Albinism / Island Rule | From 3 gene points, odds by rarity; species in the case library become real documented individuals with new photos |
| Fossil dig | Palaeontological excavation | 4 gene points draw one of 27 PBDB fossil cards into the cemetery |
| Field atlas | Geographic distribution | Equirectangular world map: circle size = pool size, ring = filed share, gold points = PBDB fossil occurrences; scroll to zoom, drag to pan |

Resources: **survey points** (max 8, +1 per 20 minutes), **gene points** (duplicate +2, declare extinct +8).

## Data status (measured 2026-12-18)

- **3,847 cards**: 3,820 living/extinct species (animals 2,787 / plants 857 / fungi 176) + 27 fossil cards (T. rex, Triceratops, Stegosaurus, Archaeopteryx… ages and localities from PBDB); 48 cards are marked IUCN `EX`.
- **33 countries**, pool size = native species count: United States 919, China 775, India 660, Japan 644, Australia 606, Indonesia 547, Vietnam 530, South Africa 460, Brazil 388, Thailand 386, Malaysia 377, Russia 368, Türkiye 354, Spain 341, Philippines 339, Kenya 333, Canada 329, South Korea 328, France 327, Germany 317, Mexico 316, New Zealand 300, United Kingdom 298, Ecuador 296, Costa Rica 262, Madagascar 249, Egypt 248, Peru 245, Colombia 243, Tanzania 230, Argentina 189, Iceland 176, Chile 159. One card can join several pools; **2,135 cards are native to multiple countries**.
- **All 3,847 scientific names verified against two independent checklists** (re-run 2026-12-18 over every current name):
  - GBIF Backbone: 3,768 exact matches / 22 gender-ending differences / 42 resolved to genus (HIGHERRANK) / 15 with no match-endpoint result. Three of those 15 (*Alionoctula abramus*, *Cephalophorus harveyi*, *Neocotylidia diaphana*) are not yet in the GBIF Backbone — recently split genera with their own iNaturalist entries and thousands of research-grade observations; the other 12 are findable via `species/search` (e.g. *Chloris chloris*, *Coronella austriaca*).
  - Catalogue of Life backbone (`datasetKey=7ddf754f-…`) run independently, same order of results (3,768 / 22 / 42 / 15). Only names neither database recognises may receive the suspected-new-species stamp when inserting a card.
  - **84 names are synonyms in GBIF** (e.g. `Bos bison` → `Bison bison`) and are shown under their current iNaturalist entry name — normal taxonomic revision.
- IUCN distribution: NE 3,246 / VU 202 / NT 151 / EN 132 / CR 55 / EX 48 / LC 10 / EW 1 / DD 1 / Domesticated 1. **Not Evaluated is 84%** — IUCN's real coverage (about 169k species assessed worldwide, millions not), not missing data here.

### Localised images

- Under `img/`, 2,767 species each have AVIF (600px, q58) + JPEG (q82): 5,534 files, 157 MB; `index.html` stays around 1.1 MB because **images are not inside the HTML**.
- Column 8 of `species.json` is the credit, column 14 the original iNat image URL; the page tries local AVIF/JPEG via `<picture>`, falls back to the original URL on `onerror`, then hides the frame (`.noimg`). A mirror without the `img/` directory therefore still displays (local failure → remote fallback), while GitHub Pages hits local images directly.
- Only redistributable licences (CC0 / CC BY / CC BY-NC / BY-SA etc.) are transcoded and self-hosted; 1,100 `all rights reserved` / ND images keep hotlinks to the original site and are not copied.

## Extinct cards and the fossil layer

### Extinct cards (48, only in the Fossil Dig or cemetery)

8 earliest hand-picked cards (other extinct cards carry dates and last confirmed records in column 12): Chinese paddlefish (declared 2022), Japanese wolf, thylacine, moa, great auk, elephant bird, passenger pigeon, Pinta Island tortoise.
13 added in that round (dates + last confirmed records, images from Wikimedia Commons):

| Species | Scientific name | Region | Date |
| --- | --- | --- | --- |
| Dodo | *Raphus cucullatus* | Mauritius | c. 1681 |
| Quagga | *Equus quagga quagga* | South Africa | 1883 |
| Bluebuck | *Hippotragus leucophaeus* | South Africa | c. 1800 |
| Steller's sea cow | *Hydrodamalis gigas* | Bering Sea | 1768 |
| Bali tiger | *Panthera tigris balica* | Indonesia | 1937 |
| Javan tiger | *Panthera tigris sondaica* | Indonesia | last confirmed 1976 / declared 2008 |
| Caspian tiger | *Panthera tigris virgata* | Central Asia | 1970s |
| Japanese sea lion | *Zalophus japonicus* | Japan | last confirmed 1951 / declared 1970s |
| Huia | *Heteralocha acutirostris* | New Zealand | 1907 |
| Laughing owl | *Sceloglaux albifacies* | New Zealand | after 1914 |
| Golden toad | *Incilius periglenes* | Costa Rica | after 1989 |
| Caribbean monk seal | *Neomonachus tropicalis* | Caribbean | last seen 1952 / declared 2008 |
| Formosan clouded leopard | *Neofelis nebulosa brachyura* | Taiwan, China | last confirmed 1983 / declared 2013 |

### Lost & Found files (9 cases)

Rediscovery in the game is not fiction: the cemetery page lists 9 real cases declared extinct and later found (following [Re:wild](https://www.rewild.org/)'s Search for Lost Species and original reports):

Bermuda petrel 1951 · takahē 1948 · northern elephant seal 1892 · Laotian rock rat 2005 · Wallace's giant bee 1981/2019 · silver-backed chevrotain 2019 · Somali elephant shrew 2020 · Attenborough's long-beaked echidna 2023 · Lord Howe stick insect 2001.

### Variant case library (67 documented individuals)

Mutation is not a filter recolour. Every direction maps to a verifiable biological fact; when a species hits the case library the card becomes a real documented individual (Commons image with author and licence):

| Direction | Documented cases | Baseline species |
| --- | --- | --- |
| Breed | Border collie, Welsh corgi, golden retriever, Siberian husky | Grey wolf *Canis lupus* |
| Subspecies | Amur tiger *P. tigris altaica*, European bison *Bison bonasus*, Arctic fox | Bengal tiger / American bison / Arctic fox |
| Hybrid | Liger *P. tigris × leo*, mule, zonkey | Lion·tiger / Asiatic wild ass / plains zebra |
| Melanism | Black panther (melanistic leopard) | Leopard *Panthera pardus* |
| Albinism | White tiger | Bengal tiger |
| Island Rule | No photo case yet in early examples (pygmy elephant, giant tortoise as text references) | — |

Combinations outside the case library are not offered: the lab only does verifiable lineage splits, no recoloured guesses (the table shows early examples; all 67 cases are in the in-page Mutation Lab).

### The cost of this definition (up front)

1. **`native=true` depends on checklist completeness.** National protected-species lists and many invertebrate/plant checklists are missing, so some truly native species are filtered out; false labels also exist.
2. **EX and some flagship cards come from a hand-curated layer**, ranges labelled from known historical distribution — they have no research-grade observations and cannot enter `species_counts`.
3. **Statuses lag the official list by about a year** (iNaturalist transcribes IUCN yearly). For absolute authority see the [IUCN Red List](https://www.iucnredlist.org/).
4. **Extinct counts are collection records** (museum specimens / fossil transcriptions), not live observations, and are labelled on the card.
5. Photo copyright belongs to each observer, **credited per card under CC licences** (see detail pages).

## What you can do

- **Play**: open the online page, pick a country and draw; progress is in localStorage and clears with the cache.
- **Check a card**: paste its scientific name into GBIF `/v1/species/match` and see whether it is `ACCEPTED`; check the status in the IUCN Red List. Disagreement with the card is a data error.
- **Add a country**: add its place_id to `PLACES` in `tools/fetch_species.py`, run `--only XX`, then re-inline.
- **Reproduce the data**: fetch, verify names, re-inline (see “Run locally”), rate-limited to 1.25 s/request throughout.
- **Report errors**: `native=true` false negatives are the main source; attach the scientific name and one iNat observation link from that country in an issue.

## Data sources by priority

| Priority | Source | Use | Endpoint |
| --- | --- | --- | --- |
| P0 Primary | **iNaturalist API** | Native-range judgement, photos, names, observation counts, IUCN status (transcribed) | `api.inaturalist.org/v1/observations/species_counts?...&native=true`, `/v1/taxa` |
| P0 Third-party check | **Catalogue of Life** | Second independent name verification (COL backbone), shown alongside GBIF | `api.gbif.org/v1/species/match?datasetKey=7ddf754f-d193-4cc9-b351-99906754a03b` (COL backbone), no key |
| P0 Verification | **GBIF Backbone Taxonomy** | Name acceptance, synonym recognition, live judgement when inserting cards | `api.gbif.org/v1/species/match`, no key |
| P1 Authority | **IUCN Red List** | Status authority, extinction (EX) definition (official API needs a token; not connected directly — EX list via Wikidata mirror, hand-checked) | `query.wikidata.org/sparql` (EX=Q237350) |
| P1 Rediscovery | **Re:wild · Search for Lost Species** | LOST & FOUND cases, Lazarus narrative | Hand-compiled, sources noted |
| P1 Palaeontology | **PBDB · Paleobiology Database** | Fossil taxonomy, ages (Ma), localities, occurrence coordinates | `paleobiodb.org/data1.2/taxa/single.json`, `/occs/list.json`, no key, CC BY 4.0 |
| P1 Images | **Wikimedia Commons** | Fossil skeletons / restorations (mostly CC BY-SA, credited per card) | `commons.wikimedia.org/w/api.php` |
| P2 Completion | POWO / FishBase / AmphibiaWeb | Finer taxonomic fixes | Not connected yet |
| P3 Narrative | Wikipedia / species accounts | Card one-liners (hand-written, never scraped live) | — |

## Run locally

```bash
open index.html          # pure static, double-click works
```

Re-fetch data (Python 3 + `pip install zhconv`):

```bash
python3 tools/fetch_species.py              # all 33 countries (rate limit 1.25s/request)
python3 tools/fetch_species.py --only CN     # one country only
python3 tools/validate_gbif.py              # verify names via GBIF, writes data/gbif-report.json
```

Intermediate results are cached under `cache/`; interrupted runs can simply restart.

### Data structure

`data/species.json`:

```json
{"meta": {"exact":3768,"fuzzy":22,"higher":42,"none":15,"syn":84,"checked":3847,
          "col":{"exact":3768,"fuzzy":22,"higher":42,"none":15},"verified_on":"2026-12-18","land":"<Natural Earth path>"},
 "rows": [["Chinese name","scientific name","primary country code","primary country name","group","IUCN status","image URL","credit",
           observation count,"note","CN,JP,IN","age","fossil metadata","original image URL"]]}
```

A fixed **14 columns**, order never changes:

| Column | Content |
| --- | --- |
| 0–1 | Chinese name, scientific name |
| 2–3 | Primary country code, primary country name |
| 4–5 | Group (animal/plant/fungus/fossil), IUCN status |
| 6 | Image path (`img/<slug>-<n>.jpg` self-hosted, `https://…` hotlinked) |
| 7 | Credit (author + licence + uploader) |
| 8–9 | iNat observation count, note |
| 10 | Comma-separated **native country codes**; the front end decides pool membership from this |
| 11 | Age: fossils “period · fea–lla Ma” (recomputed from PBDB first/last appearance), extinct species last-confirmed/declared year |
| 12 | Fossil metadata (taxon, formation, occurrence points; fossil cards only) |
| 13 | Original iNat image URL, fallback when front-end loading fails (self-hosted cards only) |

`index.html` inlines the same data as `DB_RAW`, so the single file opens offline; re-inline after changing data.

> Historical pitfall: early rows had three different column counts (11/12/13) and column 11 held image URLs in some rows, so “age” displayed as an https string and 21 extinct + 27 fossil cards lost their ages. Now unified at 14 columns, missing values always empty strings.

## Known issues / PRs welcome

- [ ] 33 countries; add one via place_id in `PLACES` in `tools/fetch_species.py`.
- [ ] `native=true` false negatives remain the main error source; GBIF occurrence country facets already backfill (`establishmentMeans=NATIVE` is too sparse to filter on).
- [ ] Fossil layer 27 species, extinct layer 48; Mexican grizzly bear (extinct 1964) is missing for lack of a suitable Commons image — another image source could fill it.
- [ ] NE is 84%; the assessed-first weighting (currently 30%) can be tuned further.
- [ ] Chinese names come from iNat translations with simplified/traditional conversion and alias cleanup; a few odd names remain.
- [ ] No backend; clearing localStorage loses the save.

## Licence

- **Code** (HTML/CSS/JS in `index.html`, `tools/`): MIT, see [LICENSE](LICENSE).
- **Compiled species list** (`data/species.json`): CC BY 4.0.
- **Fossil images**: Wikimedia Commons, credited per card under the original CC licence.
- **Species photos**: belong to each iNaturalist observer under the original CC licence (BY / BY-NC / CC0 etc.); data and detail pages carry credits.
- **IUCN statuses**: belong to IUCN, transcribed via iNaturalist.

Sources: iNaturalist (names double-verified via [GBIF](https://www.gbif.org/) and [Catalogue of Life](https://www.catalogueoflife.org/)), [IUCN Red List](https://www.iucnredlist.org/), [PBDB](https://paleobiodb.org/), [Re:wild](https://www.rewild.org/), Wikimedia Commons. This project is not affiliated with iNaturalist, GBIF, COL, IUCN, PBDB or Re:wild.

Land outlines: Natural Earth 110m (world-atlas), equirectangular projection.

## 2026-12-18 Pool expansion and self-hosting
- Countries 15 → 33 (added Mexico, Canada, United Kingdom, Germany, France, Spain, South Korea, Thailand, Malaysia, Philippines, Argentina, Chile, Colombia, Costa Rica, Tanzania, Türkiye, Russia, Egypt); pool 1,791 → 3,847 cards; group quotas raised for insects/fishes/amphibians-reptiles/molluscs/arachnids/fungi.
- Self-hosted images: 2,747 redistributable photos transcoded to AVIF (600px q58) + JPEG (q82) under `img/` (originals ~310 MB → ~156 MB both formats), author credits and original links kept per card (species.json column 12 in that round), resizing/transcoding noted. 1,097 all-rights-reserved / ND images are not transcoded and keep original links; 7 failed downloads keep original links.
- Mutation Lab rebuilt: documented cases 12 → 67 (breed 12 / subspecies 12 / island 12 / albinism-leucism 12 / melanism 8 / hybrid 11); combinations without a case are not offered (no more CSS recolour pretending), hybrids need both parents, group limits on directions, cost/odds by rarity, no repeat farming. White tiger is labelled leucism.
- Five-language UI navigation (中文/English/日本語/العربية/Русский, Arabic RTL, missing translations fall back to English). Font CDN moved to Google Fonts. Added validate CI (JSON/image existence/font source, real failures).

## 2026-12-18 Fixes in that round

- **Field Atlas completed to 33 countries**: `COUNTRY` had 33 entries but the coordinate table only 15, leaving Argentina/Canada/Chile/Colombia/Costa Rica/Germany/Egypt/Spain/France/United Kingdom/South Korea/Mexico/Malaysia/Philippines/Russia/Thailand/Türkiye/Tanzania without markers. Coordinates added; five European countries (Iceland/United Kingdom/France/Germany/Spain) show flags only, and all labels got dark outlines.
- **Marker circles shrunk**: radius from `5 + √n × 1.15` (China 775 species ≈ 37px, overlapping Southeast Asia and Europe) to `min(26, 3.5 + √n × 0.62)`.
- **Data schema unified at 14 columns**, restoring the “age” field displaced by image URLs (48 rows: 27 fossils + 21 extinct and additions), plus an “original image URL” fallback column.
- **Image loading fallback**: on `<picture>` failure, `onerror` first falls back to the original iNat URL, then hides the frame; mirrors without an `img/` directory no longer show broken images.
- **Name verification extended to all 3,847** (previously 1,791), GBIF and COL both run; 3 recently split genera absent from GBIF are noted separately in the README and page.

## 2026-12-20 Five languages completed

- Full five-language UI (中文/English/日本語/العربية/Русский): all interface copy plus country/region/group/status/mutation names, Arabic RTL; missing translations fall back to English and non-Chinese interfaces never leak Chinese.
- Species names fall back to scientific names outside Chinese (Chinese names remain the data layer, no machine translation); card notes without a translation show a placeholder note instead of leaking the Chinese original.
- README now in English / 日本語 / العربية / Русский, cross-linked at the top.
