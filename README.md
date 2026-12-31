# Arrays Ingenieria, company website

Source for https://arraysingenieria.com.

Built and maintained by Siddhant Kumar for Arrays Ingenieria Pvt. Ltd. It is plain static
HTML/CSS/JS, so the files here are what gets served.

## Pages and URLs
Every page lives in its own folder and is served at a clean URL: `about/index.html` is `/about/`.
Inside `tools/build.py` pages are still named by their old file name (`"about.html"`); the build maps
that to the folder, writes every internal link as `/about/`, and writes `_redirects` so old
addresses (`/about.html`, `/privacy.html`) 301 to the new ones.
- Core: `/` (`index.html`), `about/`, `projects/`, `gallery/`, `recognition/` (News & Media), `achievements/`,
  `industries/`, `insights/`, `contact/`, `privacy-policy/`, `terms/`, and `404.html` (served with a real 404 status)
- Services: `capex-solar-epc/`, `solar-installation-commissioning/`, `service-*/`, `solar-for-tea-estates/`
- Generated on every build (edit the file in `tools/`, not the HTML):

| Pages | Edit |
|---|---|
| `project-*/` case studies, `faq/`, `clients/`, `solar-glossary/` | `tools/content.py` |
| Solar guides and `insights/` | `tools/articles.py` |
| `solar-for-*/`, one page per industry (for tea estates only the lower half of the page: `TEA`) | `tools/industries.py` |
| `solar-epc-*/`, one page for each of the 28 states, one each for Delhi NCR, for Jammu, Kashmir and Ladakh and for the other territories, an overview of the North-East (`covers`), and the all-India table on `where-we-work/` | `tools/states.py` |
| The drawing, the four numbered notes and the size table on each industry page | `tools/scenes.py` (drawings), `tools/industry_extra.py` (texts and sizes) |
| `solar-questionnaire/` | `tools/questionnaire.py`, `assets/js/questionnaire.js` |
| `solar-savings-calculator/` | `render_calculator_page()` in `tools/build.py`, `CALCULATOR_FAQ` in `tools/content.py`, `assets/js/calculator.js` |
| `gallery/` | `GALLERY` in `tools/build.py` |
| Which industry and state pages the services, guides, case studies and home page lead to | `tools/explore.py` |

Solar capacity by state, city yields and the sizing sums are in `tools/solar_data.py`.

## What the build enforces (it fails if any of these break)
Clean internal links and anchors, one `<h1>` per page, no skipped heading levels, a `<main>` landmark,
one canonical tag, titles of 50 to 60 characters, descriptions of 135 to 155, alt text on every image
and valid JSON-LD without the gaps Search Console has mailed about: dates need a time zone, events, posts and
photos need all their fields, and video markup belongs on a video's own page. It also writes `assets/css/style.min.css` (self-hosted fonts + styles) and
`assets/js/*.min.js`, makes WebP copies of photos under `assets/opt/` with `srcset`/`sizes`, preloads the
hero image and main fonts, and defers every script. Edit `style.css` and the `.js` sources, never the
`.min` files. Minification needs `pip install rcssmin rjsmin` (without them the build still works,
with lighter minification).

## What we are (keep all copy consistent with this)
Installation & commissioning (I&C), EPC and all civil works, on the CAPEX model (the client owns the plant).
We do not manufacture modules or inverters and do not offer OPEX/RESCO financing; for OPEX programmes
we work as the developer's I&C/EPC partner.

## After any edit: run the build
    python3 tools/build.py

It needs only Python 3 and rewrites the pages in place. It:
- bakes the shared header/footer into every page (edit them in `tools/build.py`, not in the pages)
- sets each page's title, description, canonical, Open Graph and Twitter tags (`PAGES` in `tools/build.py`)
- regenerates `gallery/` from the `GALLERY` list and the video cards from `VIDEOS`
- adds image width/height and lazy-loading, regenerates `sitemap.xml` (with every image),
  `robots.txt` and `_redirects`
- checks every internal link, image and `#anchor`, and fails if anything is broken

### Adding a photo
1. Save it under `assets/photos/` (projects/events), `assets/news/` (clippings) or `assets/press/`
   (or a per-event folder like `assets/borpatra/`) with an SEO file name that starts with the brand and
   names the plant, e.g. `arrays-ingenieria-ex-servicemen-led-borpatra-tea-estate-230kwp-solar-modules.jpg`.
   The build appends "Arrays Ingenieria (Ingenieria), ex-servicemen-led MSME" to any photo alt text that
   does not already name the company.
2. Add a line to `GALLERY` in `tools/build.py` with a caption and a descriptive alt text
   that names the place, the capacity and "Arrays Ingenieria".
3. Run `python3 tools/build.py`.

### Adding a film
Save it under `assets/video/` as `.mp4` and `.webm` (720p, no sound, well under 10 MB) with a preview picture of the same name as `.jpg` and `.webp`.
Give it an entry in `WATCH` in `tools/build.py`: that makes its own video page, the only page with the video markup, because Google lists a video only
from a page about that one video. Show it elsewhere with `render_film()`. A project page shows it through `film`, `film_title` and `film_lead`
in `tools/content.py`.

### Adding an insight (essay)
Add an entry to `INSIGHTS` in `tools/content.py` (title, summary, takeaways, paragraphs, sources with links).
The build regenerates `insights/` with BlogPosting structured data. Every number needs a source.

### Adding an industry or a state page
Copy an entry in `INDUSTRIES` (`tools/industries.py`) or `STATES` (`tools/states.py`) and change it. The page joins the hub page, the footer (states),
the sitemap, `llms.txt` and the questionnaire on the next build. An industry also needs its texts in `tools/industry_extra.py` and a drawing in
`tools/scenes.py`; a state also needs its row in `ALL_INDIA` and its place on the map (`statePage` in `assets/js/main.js`; the build checks it).
A page whose rules were read later than the others carries its own `checked` date. Rules for these pages: every rule, price or policy needs a source
listed in `SRC`; the text must be about that industry or state, not a copy with the name changed; and a page may only claim
projects that are in `TRACK_RECORD` or `PROJECTS` in `tools/content.py`. Where there is none, the page says so.

### After publishing
For about a minute after a push to `main`, Cloudflare answers some requests with the old version and some with the new one. Scripts and styles
are therefore stored for five minutes only, and only in the visitor's browser (`netlify.toml`): do not give them a long storage time again. If a wrong copy ever
stays somewhere, raise the number in `_asset_version()` in `tools/build.py`, build and publish.

### When a rule changes
- A state's net-metering limit: change it in `NET_METERING` (the words) and `NM_CAP` (the numbers for the questionnaire) in
  `tools/states.py`. The net-metering guide, the state pages and the questionnaire all read from there.
- Monthly MNRE capacity figures: `tools/solar_data.py`.
- The cost behind the lump sums (set by the owner on 23 December 2026): `COST_PER_KW` in `MODEL` in `tools/solar_data.py` and in
  `assets/js/components.js`; the build fails if the two files differ. It works out the cost in the calculator, in the worked examples and in
  the enquiry emails to the company. Never print the rate itself on the site, in a FAQ or in a guide, and never show a cost or a payback in
  the quote form or the questionnaire: every commercial project is studied before it is priced. `check_no_rate()` in `tools/build.py` fails
  the build if either happens. After a change, read the "take" lines in `tools/industries.py` and `tools/states.py` again, because a new
  cost can change their conclusion.
- Plant output, tariffs and module price: the other figures in `MODEL` and the constants next to it, in the same two files.
- The date the questionnaire shows as "Rules checked": `CHECKED` in `tools/questionnaire.py`.

- PM Surya Ghar: the national portal takes new applications from 4 January 2027, 4 pm, and the scheme's last date is 31 March 2027. The texts are
  written so that they stay true after 4 January. If the places run out, or when the scheme ends, search the repository for `PM Surya Ghar`
  and change the wording in `solar-schemes-india/index.html`, `assets/js/` (`quote.js`, `calculator.js`, `questionnaire.js`) and
  `tools/` (`articles.py`, `content.py`, `industries.py`, `states.py`, `questionnaire.py`, `build.py`).
- The strip of dates on the schemes page: `POLICY_DATES` in `tools/content.py`. The page itself marks the next date and those that have passed.
- The first guide in `ARTICLES` leads the Insights page and is the one the date strip links to. A new monthly update goes in front.

### The home page is about the company
The owner asked for this on 31 December 2026. Keep policy news, subsidy dates, calculators and general advice about solar off the home page: they
belong in the guides, on `/solar-schemes-india/` and on `/solar-savings-calculator/`, which took over the calculator, "How Solar Works", "Why Go
Solar" and the questions about cost and subsidy. The home page gives the honour, "Inaugurated by the Hon'ble Chief Minister of Assam", without the
date; the date stays on the project's page and on News & Media. The questions in the FAQ of `index.html` stand twice, in the page and in the
structured data in its `<head>`: change both. Old links to `/#calculator` are sent on to the new page by `assets/js/main.js`.

### The free quote form
`/free-solar-quote/` is six short steps in `assets/js/quote.js`. It starts itself from the page the visitor came from: an industry
page picks the first answer, a state page picks the state, and the industry is written into the email. Links can do the same, for
WhatsApp messages and adverts: `/free-solar-quote/#industry=hospitals&state=assam`. Homes see fewer questions. The link
`/free-solar-quote/#segment=home&scheme=pm-surya-ghar` opens it as a PM Surya Ghar entry. On this site always write the answers after
`#`, never after `?`: Google treats every `?` address as another page, and lists them as "Alternative page with proper canonical tag"
(the build refuses them). Links with `?` that are already out in messages and adverts keep working. Email subjects start with `[HOT]`,
`[WARM]` or `[COLD]` for businesses and `[HOME]` for homes and housing societies. The customer sees a plant size and savings, no cost;
the email has a line `estimate_cost` with a rough lump sum for the company. The questionnaire's email has the same line.

### The solar questionnaire
The result is worked out in the visitor's browser by `assets/js/questionnaire.js`; its sums follow `fit()` in
`tools/solar_data.py` line for line, so change both together. Nothing is sent until the visitor presses Send. Then the answers
and the result go through FormSubmit like the other forms. Links can fill in the first step:
`/solar-questionnaire/#sector=steel-plants&state=gujarat`.

### Sending the forms
All three forms (contact, quote, questionnaire) use `sendForm()` in `assets/js/main.js`. FormSubmit can take half a minute to answer,
so after four seconds the visitor reads "Still sending…", and the entry goes through even if the page is closed.

### The ex-army team text
The team card, the line in the page header and the "Our team" row come from `render_team_card()`, `HERO_TEAM` and `TEAM_ROW` in
`tools/build.py`. Hand-written pages take them, and the price and payback sentences, through the markers `team`,
`hero-team`, `price` and `payback` (`<!-- build:price -->…<!-- /build:price -->`). The team card is not on the home page: the owner
asked for that on 30 December 2026.

### Photos of the founder
Name another person in a photo only when the owner has said who it is, or a name tag can be read. The two photos with the President of
India say so in the alt text, never in text on the page (owner, 30 December 2026). The rule and the captions are in `tools/profile.py`.

### The animated drawings
`tools/scenes.py` draws the strip above the footer (`assets/scenes/footer-day.svg` and `footer-night.svg`; a tap on the sun changes them)
and one scene per industry. They move only by CSS inside the file, stand still as `name.svg#still` and for visitors who ask for less
motion. Change the drawing in `scenes.py`, never in `assets/scenes/`.

### Search engines and AI assistants
The build writes `sitemap.xml` (pages, images and videos), `robots.txt` (welcomes every search engine and AI
crawler) and `llms.txt` (a plain-language summary of the
company and every page, for AI assistants). Update the "Key facts" in `write_llms()` when facts change.

### Adding a case study
Add an entry to `PROJECTS` in `tools/content.py` (facts only, from the order, certificate or news report),
then run the build. It creates the page, adds it to the sitemap, the clients page and the related service pages.

### Adding a video or news link
Add an entry to `COVERAGE` in `tools/build.py`. It appears on the News & Media page, the home page,
the "featured in" strips and the structured data. Then run the build.

## Domain
`SITE_URL` in `tools/build.py` is the site's public address, used only where search engines and social
networks need a full URL: canonical tags, `og:`/`twitter:` tags, structured data, `sitemap.xml`,
`robots.txt` and `llms.txt`. It is **https://arraysingenieria.com**, connected to the Cloudflare Pages
project under Custom domains. Every link between pages, image and script is root-relative
(`/about/`, `/assets/...`), so the site works on any host; the build fails if a page link uses a full domain.
The old `*.pages.dev` addresses still load, but every page's canonical tag points at arraysingenieria.com.

After publishing changes, run `python3 tools/indexnow.py` to tell Bing and other IndexNow engines.

## Run locally
    python3 tools/serve.py          # then open http://localhost:8766/

`serve.py` behaves like Netlify: clean URLs, the `_redirects` rules, the headers from `netlify.toml`
(including the Content-Security-Policy) and a real 404 page.

## Headers, privacy and forms
- `netlify.toml` sets HSTS, Content-Security-Policy, `X-Content-Type-Options: nosniff`,
  `X-Frame-Options: SAMEORIGIN`, Referrer-Policy and Permissions-Policy, plus long-term caching for
  CSS, JS and fonts. Netlify itself forces HTTPS and compresses with Brotli/Gzip.
- The site itself sets **no cookies**. Original posts from X, Facebook and Instagram load automatically as a
  visitor scrolls to them (those platforms may set their own cookies, as the Privacy Policy explains); each
  post shows as a text card first, which stays if the platform is blocked. YouTube loads only on play. If you
  add a new third-party service, add its host to the CSP and describe it in `privacy-policy/index.html`.
- The contact form posts to FormSubmit, which forwards it to arraysingenieria@gmail.com. The first
  submission from the live site triggers a one-time activation email from FormSubmit to that inbox:
  click the link in it, or enquiries will not arrive.

## Google Search Console
1. Add the property `https://arraysingenieria.com/`.
2. Verify by DNS, or paste the `content` value of the `google-site-verification` tag into
   `GSC_VERIFICATION` in `tools/build.py` and run the build.
3. Under Sitemaps, submit `sitemap.xml`.

## Deploy (Netlify)
Point the site at this repo (Base directory: leave empty, the site is at the root; see `netlify.toml`).
No build command: run `python3 tools/build.py` and commit the result.
