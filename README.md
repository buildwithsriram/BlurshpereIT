# BLUESPHERE IT website

A custom-coded static site. No WordPress, no framework, nothing loaded from other companies' servers.

| Folder | What it is |
|---|---|
| `content/` | The website wording, copied from the original pages. Edit text here. |
| `build/` | `build.py` turns the wording into pages. `config.json` holds the web address and contact email. |
| `site/` | The finished website. Pages here are generated; `assets/` holds the styles, script, font and images. |
| `worker/` | Receives the enquiry form and emails it on. |
| `source-html/` | The original pages, kept for reference. |

## Change something

```bash
python3 build/build.py
```

## Live preview site

https://bluesphereit.pages.dev is a Cloudflare Pages project that republishes on every push to `claude/confident-newton-wr5klm`. Build command: empty. Build output directory: `site`. If Cloudflare says the project is disconnected from Git, check that the "Cloudflare Workers and Pages" app at https://github.com/settings/installations can access this repository, then push again. Pages serves the site only; the enquiry form needs the Worker setup below.

## Put it online (Cloudflare)

```bash
npx wrangler deploy
```

Before launch:

1. Set `url` in `build/config.json` to the final address (for example `https://www.example.com`) and rebuild. This lets search engines in (they are kept out until then) and switches on the sitemap, canonical links and share previews.
2. Set `email` in `build/config.json` if the address should be shown on the Contact page.
3. Set up the sending domain in Cloudflare Email Service, then fill in `ENQUIRY_TO` and `ENQUIRY_FROM` in `wrangler.jsonc` and uncomment the `send_email` line. Until then the form tells visitors their enquiry could not be sent.
4. Add `content/privacy-policy.md` and `content/terms-conditions.md` and rebuild. The footer links appear on their own.
