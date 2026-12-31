<h1 align="center">Find an NHS Dentist</h1>
<p align="center">
<i>See which NHS dentists near you to ring first, going by their published patient counts</i>
<br />
<b>🌐 <a href="https://dentist.peng.ly/">dentist.peng.ly</a></b><br />
</p>

<details>
  <summary>Contents</summary>

- [About](#about)
- [The data](#the-data)
- [Deployment](#deployment)
- [Development](#development)
- [Credits](#credits)

</details>

## About

If you need an NHS dentist in England, you look on the NHS website and then ring round until somebody says yes. This can't tell you who'll say yes either. But every month NHSBSA publishes how many patients each practice has seen, and this puts those figures beside the practices near you.

So you type a postcode and get the 15 nearest practices, in order of how much their adult patient count has changed over six months. Some can't be ranked, so they go underneath with the reason. Each one links to its NHS page for the phone number. There's also a page for every practice, and a page and an RSS feed for every council.

A rising count doesn't mean a practice is accepting new patients, and a falling one doesn't mean it isn't. The [about page](https://dentist.peng.ly/about) has the method, how it did on past figures, and what it can't tell you.

---

## The data

| Source                                                                                                                         | What it's for                                                                       |
| ------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------- |
| [NHSBSA's monthly contractor activity](https://opendata.nhsbsa.net/dataset/english-contractor-monthly-general-dental-activity) | Patient counts and contracted work, for each contract                               |
| [NHSBSA's dental official statistics](https://opendata.nhsbsa.net/dataset/dental-official-statistics)                          | Which practice each contract belongs to, under-2s, and totals to check ours against |
| [The NHS directory of dental practices](https://www.odsdatasearchandexport.nhs.uk/)                                            | Names and addresses                                                                 |
| [The NHS website](https://www.nhs.uk/service-search/find-a-dentist)                                                            | Which practices have a page there                                                   |
| [OS Code-Point Open](https://www.ordnancesurvey.co.uk/products/code-point-open)                                                | Where each postcode is, and its council                                             |

The 🦷 Data workflow checks for new files every morning. If there's one, it imports it, checks it, commits it to [`data/`](../data) and deploys the site, then puts the CSV on a [release](https://github.com/NotAFlightRisk/find-an-nhs-dentist/releases). If a check fails it opens an issue instead, and the site stays as it was.

You can run the same thing yourself, from [`pipeline/`](../pipeline):

```bash
uv run -m dentists update   # fetch anything new from NHSBSA into data/
uv run -m dentists build    # check it, and make the files the site needs
```

An old month that NHSBSA has replaced gets fetched again too. If that moves more than 1% of adults, it stops until you've had a look and passed `--accept-reissues`, or ticked the box for it when you run the workflow.

### Corrections

There are three files in [`data/overrides`](../data/overrides) for the things the data gets wrong:

- `shared.yml` has contracts that cover several practices, where the data doesn't show it
- `postcodes.yml` has postcodes that are missing from Code-Point Open
- `hide.yml` has practices whose figures are plainly wrong, so they aren't shown. If one's in a
  combined count, that hides everybody who shares it

If a figure looks off, please [open an issue](https://github.com/NotAFlightRisk/find-an-nhs-dentist/issues/new?template=wrong_figure.yml).

---

## Deployment

The site's all static files, so it'll run anywhere that serves them.

### Option 1: Cloudflare

Change the route in [`wrangler.jsonc`](../wrangler.jsonc) to your own domain, then:

```bash
npm run data && npm run build
npx wrangler deploy
```

Ours goes out through the 🚀 Deploy workflow on every push to `main`.

### Option 2: From a release

Each [release](https://github.com/NotAFlightRisk/find-an-nhs-dentist/releases) has the built site as `site.zip`. Unzip it onto a static host that'll serve `about.html` when somebody asks for `/about`. For nginx, that's:

```nginx
try_files $uri $uri.html $uri/index.html =404;
```

### Option 3: From source

Follow the [Development](#development) steps, then run `npm run build`. The whole site is then in `build/`.

---

## Development

You'll need [Node](https://nodejs.org/) 22.18 or newer, [uv](https://docs.astral.sh/uv/) and [Git](https://git-scm.com/).

```bash
git clone git@github.com:NotAFlightRisk/find-an-nhs-dentist.git
cd find-an-nhs-dentist
npm install
npm run data
npm run dev
```

`npm run data` makes the site's files from what's already in `data/`. It only downloads the postcodes, which are about 14 MB. The dev server is then on [localhost:5173](http://localhost:5173).

Before you open a PR, run `npm run check`, `npm test` and `npm run format`, or `uv run pytest` and `uv run ruff check` in `pipeline/`. There's also `npm run check:privacy`, which searches a finished build in Chrome and fails if any of the postcode ends up in the analytics or error reports.

---

## Credits

##### Contributors

[![contributors badge](https://readme-contribs.as93.net/contributors/NotAFlightRisk/find-an-nhs-dentist?shape=squircle)](https://github.com/NotAFlightRisk/find-an-nhs-dentist/graphs/contributors)

##### Data

NHSBSA Copyright 2023-2026. The figures are NHSBSA's, under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Contains OS data © Crown copyright and database right 2026. Contains Royal Mail data © Royal Mail copyright and database right 2026. Contains National Statistics data © Crown copyright and database right 2026.

This isn't an NHS site, and isn't endorsed by the NHS or NHSBSA.

---

<!-- License + Copyright -->
<p  align="center">
  <a href="https://github.com/NotAFlightRisk"><img width="64" src="https://pixelflare.cc/iain/gif/penguin-dance.gif" /></a><br>
  <sup>
    <i>Licensed under <a href="../LICENSE">MIT</a>, © <a href="https://peng.ly">NotAFlightRisk</a> 2026</i>
  </sup>
</p>

<!--
oooh, hello there! hope you're having a nice day :)
   |\__      |\___
 (:> __)X  (:o ___(
   |/        |/
-->
