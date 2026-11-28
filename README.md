# Golden Eagle 4×4 Center — Digital Archive

AmirAbbas Yahyaeian's original Golden Eagle website, preserved from https://goldeneagle.ir on November 28, 2026.

Website: https://amiryah1124.github.io/goldeneagle.ir/

## Preserved content

- All five published WordPress pages and the one published post, retaining original text and captions.
- All 48 original media assets, stored locally without recompression.
- Original HTML responses and WordPress API exports in `archive/`.
- An image manifest recording source URL, local path, byte count and SHA-256.
- A complete photo gallery, including uploaded images not displayed on the original main pages.

Historical contact information and service descriptions are retained as archive material. The original website states the center has been temporarily closed since May 2022. The DO HV Laboratory page contains two external TeliportMe panorama embeds; these still depend on that provider. The archive does not include private WordPress drafts, server configuration, the database, or unpublished uploads.

## Maintenance

No build is needed to browse the site. To regenerate pages from the preserved API exports, run `python scripts/build.py`. Verify preservation with `python scripts/verify.py`.

The publishing workflow restores missing originals from the source URLs **only after validating their recorded SHA-256**, commits them into this repository, verifies every text entry and link, and deploys the static site to GitHub Pages. Once committed, the images remain available independently of the original host.

Original photographs and content remain the property of their respective owners. No reuse license is granted by this archive.
