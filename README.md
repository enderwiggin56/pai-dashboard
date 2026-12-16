# PAI Dashboard — regional news desk

A static public-information dashboard with free scheduled collection. No paid APIs, AI services, analytics or subscriptions are required by the site.

## What the pages do

- **Daily Brief:** reported military actions, organized across six AORs. A 24/72-hour selector, lead development, up to three readings per region, maximum two per publisher per region, and similar-headline suppression. Military activity is prioritized over commentary, speculation and routine personnel reporting.
- **AOR News:** the full chronological collection, including reporting, analysis and official releases. Search and filters cover region, publisher, topic and service.
- **Journals & Reports:** collected publications plus journal and research collections. Publisher links and archive collections are identified clearly.
- **Country Desk:** working country and military-domain news filters. Detailed reference profiles are still being developed.
- **U.S. Initiatives:** official source material about force structure, modernization, doctrine and training.
- **Sources & Library:** all requested publisher collections, labeled by collection availability, with a separate source-health panel.

The editorial requirements remain behind the scenes. They are not displayed, referenced, or exported in the public site's article data. The public brief focuses on military activity and geographic organization.

## Source coverage

The source-use review now enables 11 of the 42 configured endpoints. The remaining 31 are publisher links only, with saved headlines removed. All 55 library entries remain available. See TERMS-REVIEW.md for evidence, restrictions and unresolved findings; source-rights.json controls eligibility.

This configuration assumes independent noncommercial operation. RUSI and Atlantic Council depend on that condition. A zero operating budget does not by itself establish noncommercial use. Set operatingMode to commercial before any monetization; this disables noncommercial-only sources, but is not a substitute for reviewing all licenses.

Collection rejects unlisted/paused sources, including during archive retention. Headlines, dates, available bylines and original links are published; no summaries, PDFs or publisher media. Feed descriptions are screened for obvious third-party notices but are not used to classify stories or saved. Official-source and item-specific exceptions still require attention.

No publisher permissions have been requested or purchased. Several sources remain unresolved; this package is not a legal clearance opinion. The saved collection timestamp is unchanged by this review. The Army feed's earlier certificate failure remains unresolved.

## Free hosting setup

1. Create a free account at https://github.com/signup.
2. Create a public repository named `pai-dashboard`, with default branch `main`.
3. Upload this package's contents, preserving `site/`, `scripts/`, `catalogue.json`, `source-rights.json` and `.github/workflows/update.yml`. The hidden `.github` folder is essential.
4. In **Settings → Pages**, select **GitHub Actions** as the deployment source.
5. In **Actions**, run **Collect feeds and publish dashboard**. The completed deployment provides the preview URL.
6. Review the new site before changing your existing domain. Google Sites remains available during review.

No GitHub repository or public deployment has been created yet, and scheduled collection is not active locally. The user still needs a free GitHub account.

## Domain switch, after review

Add `www.pai-dashboard.com` in GitHub Pages settings, complete ownership verification and update the registrar's `www` CNAME to `YOUR-USERNAME.github.io` following GitHub's current instructions. Save the old DNS values for rollback. Do not alter email records. Keep Google Sites accessible until the replacement is confirmed.

## Operations

- Hourly runs are requested at minute 23; free scheduled workflows may be delayed or disabled. Check Actions and the collection timestamp when troubleshooting.
- GitHub can disable public-repository schedules after 60 days without activity. The workflow normally commits refreshed collections, but no uninterrupted-service guarantee is made.
- Failed sources retain prior entries. An all-source failure stops publication. The site warns when the saved collection is older than three hours.
- AOR and action classification is approximate. AOR News is broader than the brief. No selected item for an AOR means no matching collected report, not no activity.
- Publisher-index adapters are currently disabled by the source-use policy.
- All source code can be public. There are no credentials or secrets in this package.

## Local preview and tests

Run `python scripts/collect.py`, then `python -m http.server 8765 --directory site`. Open http://localhost:8765. Python 3.12 or later is recommended; there are no external dependencies.

Run `python scripts/test_editorial.py`, `python scripts/test_briefing.py` and `python scripts/test_rights.py`. The 18 checks cover the internal selection guidance, action relevance, speculation, unrelated attacks, and geographic assignment.

## Graphics

The PAI logo is an editable SVG. World and regional map graphics use public-domain Natural Earth geometry. They depict geographic context, not deployments, incidents or authoritative AOR boundaries. See MAP-CREDITS.md.

## Platform references

- https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
- https://docs.github.com/en/billing/concepts/product-billing/github-actions
- https://www.rusi.org/rusi-rss-feeds
- https://api.ap.org/media/v/docs/Getting_Started_API.htm
