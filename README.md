# janpehl.de

Jan Pehl's personal website. Plain HTML pages, wrapped by a small Python
build script, styled with the Lightweaver design system, hosted on Uberspace.

## How changes go live

1. Claude (or Jan) changes files on a branch and opens a pull request **into `staging`**.
2. GitHub builds the site and checks links.
3. Jan merges. A minute later the change is on the test site https://staging.janpehl.de
   (password protected, not in search engines). Look at it on phone and desktop.
4. When happy: open a pull request **from `staging` into `main`** and merge it.
   A minute later it is on https://janpehl.de.

| | Address | Branch | Gets |
|---|---|---|---|
| Test site | https://staging.janpehl.de | `staging` | always the full site, may still have `[PLACEHOLDER]` text |
| Live site | https://janpehl.de | `main` | the "coming soon" page until the repo variable `SITE_LIVE` is `true`, then the full site; refuses open placeholders |

Going live with the full site: repo Settings > Secrets and variables > Actions > Variables >
`SITE_LIVE` = `true`, then Actions > Build and deploy > Run workflow (branch `main`).
Set it to `false` and run again to go back to "coming soon".

## Test site: one-time setup

At INWX, janpehl.de: `staging` A `185.139.158.62` and `staging` AAAA `2a0b:20c0:2000:62:be24:11ff:fe0d:9d92`.
Then on Uberspace (SSH into the asteroid):

```
uberspace web domain add staging.janpehl.de
rm /var/www/virtual/pehloid/staging.janpehl.de      # removes only the link to html/
mkdir /var/www/virtual/pehloid/staging.janpehl.de
htpasswd -c /var/www/virtual/pehloid/staging.htpasswd jan   # asks for the test site password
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
draft: true            (only on the test site; delete this line to publish)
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

janpehl.de, www and janpehl.com share one document root (`html/`). `.htaccess` sends every
host other than `janpehl.de` (www, janpehl.com) to `https://janpehl.de` with a 301.
`staging.janpehl.de` has its own folder and is left alone.
Uberspace itself redirects HTTP to HTTPS.
