# nikolaosbermparis

Personal academic website of Nikolaos Bermparis: research projects, talks and
activities, a journal of articles and field notes, and a personal wiki.
Published at <https://n-bermparis.xyz/> with GitHub Pages.

Plain HTML, CSS and a little vanilla JavaScript. No framework and no build
step: what is in the repository is what is served. There is no analytics or
tracking.

## Structure

```
index.html              Homepage
research.html           Research projects
events.html             Talks & activities (full archive, with photographs)
journal/                Journal: Articles and Field Notes
  index.html            Journal directory
  a-prime-suspect.html
  between-rock-and-reason.html
  toys-of-cryptography/ Series landing page and articles (code/ holds runnable listings)
  code/                 Runnable code for journal articles
plasma-entropy.html     Journal article (original URL kept)
chat-control-watch-dogs.html  Journal article (original URL kept)
wiki.html, library.html, resources.html, paintings.html, documentaries.html, art/books.html
contact/secure.html     Contact, PGP key and CV note
css/style.css           The single shared stylesheet
js/site.js              Mobile menu, filters (shared by every page)
js/math.js              KaTeX initialisation (maths pages only)
assets/fonts/           Self-hosted Crimson Pro (SIL OFL)
assets/vendor/katex/    Self-hosted KaTeX (MIT)
images/                 Original images (never modified)
images/web/             Optimised WebP derivatives (generated)
feed.xml, sitemap.xml, robots.txt, 404.html
tools/                  Maintenance scripts (not published)
```

## Run locally

From the repository root:

```
py -m http.server 8000 --bind 127.0.0.1
```

Then open <http://localhost:8000/>. Stop the server with Ctrl+C.

## Maintenance tools

Standard-library Python, except image optimisation, which needs Pillow.

```
py tools/site.py sync      # regenerate shared head/header/footer blocks and reading times
py tools/site.py check     # check links, anchors, images, metadata, sitemap and feed
py tools/optimize_images.py   # create WebP versions of images listed in the script
```

Shared blocks on every page live between marker comments such as
`<!-- site-header:start -->` and `<!-- site-header:end -->`. Edit the templates
in `tools/site.py`, then run `sync`. Never edit the generated copies by hand.

## Adding a journal article

1. Copy an existing article (for example `journal/a-prime-suspect.html`) and
   replace the content. Keep the `<!-- site-head -->`, `<!-- site-header -->`
   and `<!-- site-footer -->` markers; add `<!-- site-math -->` only if the
   article contains LaTeX (`\( … \)` inline, `\[ … \]` display).
2. Update the title, description, canonical URL, Open Graph tags and the
   JSON-LD block in the `<head>`.
3. Add an entry to `journal/index.html` under **Articles** or **Field Notes**,
   newest first. To show it on the homepage, replace the oldest of the three
   recent entries in `index.html`.
4. Add an `<entry>` to `feed.xml` and a `<url>` to `sitemap.xml`.
5. Run `py tools/site.py sync` (fills in reading times) and
   `py tools/site.py check`.

Drafts and planned articles must not appear in the Journal directory,
`feed.xml` or `sitemap.xml`. Keep unfinished work out of the repository, or
mark the page with `<meta name="robots" content="noindex">`; the check fails if
such a page is listed in the sitemap or feed.

## Adding a research project

Add an `<li>` to the list in `research.html`, following the existing entries
(thumbnail, title, description, repository link). To feature it on the
homepage, add it to **Selected projects** in `index.html`.

## Adding a talk or activity

Add an `<li>` under the right year in `events.html`, newest first, with a role
label: Talk, Presenting, Participating or Attending. Put the original photo in
`images/`, add it to `tools/optimize_images.py`, and run the script. Add the
event to the homepage's **Selected talks & activities** only if it is a talk
or presentation, or otherwise significant.

## Deployment

GitHub Pages publishes the `main` branch to the custom domain in `CNAME`.
`_config.yml` keeps `README.md`, `CHANGELOG.md` and `tools/` off the website.
Run `py tools/site.py check` before pushing.
