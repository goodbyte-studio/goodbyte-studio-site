# Goodbyte Studio website

The official project directory for Goodbyte Studio, an independent software studio. It showcases public projects, links to their repositories and websites, and lists private project names as coming soon without exposing any source.

**Live portfolio:** [Goodbyte Studio](https://goodbyte-studio.github.io/goodbyte-studio-site/)

## Maintainer guide

- `index.html` is a self-contained responsive portfolio. Edit the project cards in `#directory` to add or update products. Keep private code and confidential project details out of its public source.
- Set `studio.donationUrl` in the script only when your verified payment link is ready. No payments are currently collected by this website.
- `sitemap.xml` provides a crawlable site entry; `robots.txt` is a root-host template (crawlers look for robots rules at the domain root, not this project's subdirectory). Update the canonical, structured data, social-preview URLs and sitemap if hosting changes.
- Stable project permalinks are each card's `id`, e.g. `#novelforge` and `#manim-studio`. Change the displayed project title rather than the `id` if a project is renamed.
- `assets/brand-mark.png` is the 512×512 studio icon; `assets/social-preview.png` is the 1200×630 share image. Both use the portfolio's forest-green and lime palette.
- GitHub Pages publishes the `main` branch root. To preview locally, open `index.html` in a modern browser.

Each application has its own license; public visibility alone does not mean the code is open-source licensed.
