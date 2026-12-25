# Goodbyte Studios portfolio

The independent software project portfolio for Goodbyte Studios. It distinguishes released applications, public source projects, experiments and upcoming project names without exposing private source.

**Canonical live portfolio:** https://goodbyte-studio.github.io/goodbyte-studio-site/

## Maintainer guide

- GitHub Pages serves the root of `main`. Review this branch locally before merging. The previous design remains accessible in Git history, and reverting a single review commit restores it.
- Keep the stable project IDs and absolute public links in `index.html`. Only promote an app to Released after a public stable release is confirmed. Public visibility is not equivalent to an open-source license.
- The directory is readable without JavaScript; filters and light/dark color choice are enhancements. No analytics, payment collection, or visitor-side GitHub API requests.
- `assets/brand-mark.png` and `assets/social-preview.png` are the existing studio artwork. `assets/novelforge-editor.png` is the actual published NovelForge 2.5.0 main editor screenshot, verified byte-identical to its official Pages asset and exact release source commit 1aae651b. Keep its versioned screenshot caption accurate; the download link always routes to the canonical download page, not a pinned asset.
- Canonical and social tags, JSON-LD, sitemap.xml and robots.txt retain the existing public address. The robots file is a subdirectory reference; crawler robot rules are defined by the host root.
- Run `python -m unittest discover -s tests -v` to check the directory, metadata and links.

Each application has its own license; public visibility alone does not mean the code is open-source licensed.
