# Global Waste 2 Energy

[Open the website](https://palwasha050.github.io/gw2e-website/) · [Explore the 3D assembly](https://palwasha050.github.io/gw2e-website/#model) · [Compare machines](https://palwasha050.github.io/gw2e-website/machines/)

![Harris Multi-Jet product visual](static/media/share.jpg)

The English site presents the Harris Multi-Jet through a nine-view WebGL tour, a captioned film, sector guides and an interactive waste stream explorer. It includes a Flask application for staff and a static public preview for GitHub Pages.

## Publishing a change

Edit `content.py`, `templates/` or `static/`. Keep the Flask application as the source of truth. GitHub Pages serves the generated `docs/` folder from `main`. The review forms demonstrate the user experience without collecting personal details. Indexing is disabled during review.

From the project directory, with the requirements installed, rebuild and inspect the changes before committing.

```sh
python build_pages.py
git status --short
git diff --stat
```

Stage the edited source files and the rebuilt `docs/` together. Commit each meaningful change with a descriptive message and push to `origin main`. GitHub Pages will deploy the updated review automatically. For a different account or repository name, adjust `SITE` in the builder before rebuilding.

The builder creates a temporary database. It excludes local staff edits, uploaded files and saved enquiries. Make approved content changes in the source files to include them in the public preview.

## Review on Windows

Extract the entire folder and double-click **Open website.cmd**. The first run needs Python 3.14 and internet access to install the pinned packages. The site runs on this computer at http://127.0.0.1:8742/ and the browser opens automatically. Keep the console window open. Press Ctrl+C to stop the server. If another copy is already running on this port, the shortcut opens that copy.

Use /admin for staff access. The first run generates a random key in instance/GW_PASSWORD.txt. Keep that file private. The source archive deliberately excludes passwords, messages, the database and uploaded files.

## Review checklist

1. On the homepage, switch between the product, auger and electricity chapters. Watch the captioned film and scroll down through the four stages. The opening scene is AI-assisted. Site photographs and the original video clips appear throughout the site.
   Follow a hotspot to the interactive 3D assembly. Select Guided tour or choose one of nine views. Use the cutaway slider in Exterior, Cutaway or Energy recovery. The turbine and transport configuration are concepts. On systems without WebGL 2 the site offers recorded visuals.
2. Open Machines to compare both models. Check the Red Machine targets with the project team. Confirm Green Machine figures before adding numerical ratings. The new one-page PDF brochures are proposed copy for review.
3. Try a sector page and search Waste streams. Pick a material and follow Discuss your project to a prefilled quote form.
4. Send a local test with your own test details, then visit the staff inbox. Local forms record the request and do not send email. The Pages tab edits headings, body sections, descriptions and page titles. Use News to manage updates and Documents to replace the two brochures. The shared comparison table and layout are in content.py and templates/page.html.
5. The evidence page groups grant publications, regional filings and the UAE application separately. The field study uses project photographs. Non-public correspondence, financing documents, client data, later-phase features are excluded.

## Production handover

Run one app.py process with the requirements installed. Waitress listens on loopback at GW_PORT (8742 by default). For launch put it behind an HTTPS reverse proxy on the same host, with request limits and staff access restrictions. Route all requests to the app. Do not serve the project folder directly. Keep GW_DATA on persistent private storage. Back up the SQLite database and uploaded brochures. Set GW_KEY and GW_PASSWORD to independent strong secrets using the host's secret store. The preview launcher is for local review only.

- Set GW_ORIGIN to the approved HTTPS canonical origin. The working domain https://globalwaste2energy.co.uk comes from the presentation. Confirm DNS and redirects before launch.
- Set GW_VIDEO_DATE to the actual publication date of the film in ISO format. Approve imagery, claim wording, privacy text, contact details, reports and brochures before release.
- Configure GW_DEMO_WEBHOOK and GW_QUOTE_WEBHOOK or one shared GW_WEBHOOK for an HTTPS CRM receiver. Optional GW_BEARER supplies its token. GW_DEMO_TEAM and GW_QUOTE_TEAM override the team labels. Each request carries an Idempotency-Key and a JSON object with id, created (UTC), kind, name, email, company, country, project, source, campaign, team and status. The receiver should deduplicate by id and return a 2xx response. A vendor-specific field adapter may be needed. Delivery retries with backoff and failed items appear in the inbox. Local enquiries require explicit requeueing. Verify one request of each type with the CRM owner.
- Set GW_LIVE=1 only on the approved public deployment. The local site deliberately disallows crawling. The launch switch enables public indexing, secure session cookies, canonical sitemap references and public robots rules. Confirm that the proxy preserves the public Host header. Verify the domain with Search Console, submit /sitemap.xml and inspect page indexing and real-user performance after launch. No rankings or indexing dates are guaranteed.

## Checks performed

25 unique pages, 80 internal references, titles, descriptions, canonical URLs, machine-readable metadata, XML sitemap, preview and launch flags. Form and editing tests used a temporary database. The CRM test simulated a receiver and did not send real leads. Chrome checks covered the video, controls, navigation, waste search, prefilling, enquiry submission and admin inbox. Layout checks covered widths from 320 to 1920 pixels. See static/media/credits.txt for photo and video sources.

