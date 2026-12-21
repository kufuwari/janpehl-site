# janpehl.de

Jan Pehl's personal website. Plain HTML pages, wrapped by a small Python
build script, styled with the Lightweaver design system, hosted on Uberspace.

## How changes go live

1. Claude (or Jan) changes files on a branch and opens a pull request.
2. GitHub builds the site and checks links (`Build and deploy` workflow).
3. Jan reviews and merges.
4. The workflow uploads `dist/` to Uberspace with rsync. A minute later it is live.

## Live site and test site

| | Address | Gets |
|---|---|---|
| Test site | https://pehloid.uber.space | always the full site, password protected, not in search engines |
| Live site | https://janpehl.de | the "coming soon" page, until the repo variable `SITE_LIVE` is `true` |

Both are updated on every merge to `main`. To go live: repo Settings > Secrets and
variables > Actions > Variables > `SITE_LIVE` = `true`, then Actions > Build and deploy >
Run workflow. To go back to "coming soon", set it to `false` and run it again.

The live build refuses open `[PLACEHOLDER]` text, the test build doesn't, so drafts can be
looked at on the test site.

One-time setup on Uberspace (SSH into the asteroid):

```
rm /var/www/virtual/pehloid/pehloid.uber.space     # removes only the link to html/
mkdir /var/www/virtual/pehloid/pehloid.uber.space
htpasswd -c ~/staging.htpasswd jan                 # asks for the test site password
```

The deploy refuses to upload the test site while that folder is still a link,
because it would overwrite the live site.

## Folders

```
pages/        one file per page: settings, a --- line, then the HTML
templates/    base.html: head, header, menu, footer shared by all pages
static/       copied as-is: css/, fonts/, img/, lightweaver/, .htaccess
build.py      builds everything into dist/ (--soon, --staging, --strict)
scripts/      sync_lightweaver.sh
```

A page file looks like this:

```
title: Projekte
nav: projekte          (which menu item is active; leave out for none)
description: Text for search engines.
---
<h1 class="page-h1">...</h1>
```

`pages/projekte.html` becomes `https://janpehl.de/projekte/`.

## Build and look at it locally

```
python3 build.py
python3 -m http.server -d dist 8000
```

Then open http://localhost:8000.

## Lightweaver

`static/lightweaver/` is a copy of the master in `kufuwari/cryptic/lightweaver/`.
Don't edit it here. Change Lightweaver in cryptic, then run
`scripts/sync_lightweaver.sh ../cryptic` and commit the result.
The script drops the Google Fonts import: the site self-hosts its fonts
(`static/fonts/`, SIL Open Font License) so no visitor data goes to Google.

## Deployment secrets (repo Settings > Secrets and variables > Actions)

| Secret | Value |
|---|---|
| `UBERSPACE_HOST` | server name, e.g. `xyz.uberspace.de` |
| `UBERSPACE_USER` | `pehloid` |
| `UBERSPACE_SSH_KEY` | private deploy key (whole file) |

The deploy job runs in the GitHub environment `production`. The server's host key
is not a secret: its fingerprint is pinned in the workflow (`HOST_FP`) and checked on every deploy.

## Domains

All hosts share one document root. `.htaccess` sends every host other than
`janpehl.de` (www, janpehl.com) to `https://janpehl.de` with a 301.
Uberspace itself redirects HTTP to HTTPS.
