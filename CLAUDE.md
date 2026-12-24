# Emote Mono

A font that draws emoji shortcodes as color icons through an OpenType `rlig` ligature.

## Stack

- Python 3.12 with uv. Pinned versions in `requirements.txt`: fontTools, picosvg, uharfbuzz.
- Test page: plain HTML, CSS and JS in `site/index.html`. Colors are tokens on `:root` with light and dark values. The one script dependency is torph 0.2.0 (MIT), which morphs the copy labels on the buttons and the shortcode tiles. The page imports it from jsDelivr in the background and falls back to a plain text swap if the import fails.
- Combined check: `make check`. It rebuilds the font and shapes every shortcode and control with HarfBuzz. Run it before any commit.

## Layout

- `fetch.py` selects the emoji and downloads the gemoji list, the gitmoji list and one Twemoji SVG per emoji. It writes `source/shortcodes.json` and `source/svg/`.
- `source/` holds every build input, committed so the build needs no network. `GeistMono-Regular.ttf` is the base font, v1.10.0.
- `build.py` reads `source/` and writes `site/EmoteMono.ttf`, `site/EmoteMono.woff2`, `site/shortcodes.json`, `site/licenses/` and `SHORTCODES.md`. These outputs are committed, so `site/` deploys as a static folder with no build step. Commit them with the change that produced them.
- `site/emote-mono.css` is the `@font-face` stylesheet that the CDN serves. It is written by hand.
- `check.py` shapes every shortcode, the `ss20` off switch and a list of controls with HarfBuzz.
- `licenses/` holds the OFL, CC BY 4.0 and MIT texts. The build copies them into `site/`. The root `LICENSE` is the OFL with the Geist and Emote Mono copyright lines, so GitHub detects the license.
- `skills/emote-mono/SKILL.md` is the setup guide for AI agents. It must work on its own, so it repeats the README's setup snippets. Change the snippets in both files together.
- `site/` is deployed to Vercel as a static site at https://emote-mono.sanyam.sh (project `emote-mono`, also https://emote-mono.vercel.app). The domain's CNAME lives in Namecheap DNS. Deploy with `npx vercel@69.10.0 deploy --prod` from `site/`. The CLI writes `.vercel/`, which is gitignored.
- `video/` is a local launch film. It is gitignored and has its own `CLAUDE.md`.

## Conventions

- Every icon glyph is two cells wide (`CELLS` in `build.py`) with the icon centered in it. Two cells is the width terminals give emoji. The cost: a line gets shorter by `len(code) - 2` cells when the icon appears, so columns that contain shortcodes do not line up.
- Each emoji has one set of layer outlines with the centering offset baked in, and one base glyph. All aliases of an emoji ligate to the same base glyph.
- An emoji drawn only in near-black uses palette index `0xFFFF`, the text color, so it stays readable on dark backgrounds.
- GSUB lookups run in list order, so their order matters. First the `ss20` lookup, which swaps the colon for `colon.plain` so no shortcode matches. Then `keep_context`, which matches every pair of shortcode characters and substitutes nothing. It marks them unsafe to break, so Chrome reshapes the whole shortcode when you type the closing colon. Then the ligatures. `check.py` simulates typing with `typed()`.
- To show the raw shortcode text, use `font-feature-settings: "ss20" 1`. WebKit ignores `"rlig" 0`.
- Compare emoji with FE0F removed. gemoji and gitmoji disagree on the variation selector.
- The name table keeps Geist's copyright, designer and license records (IDs 0, 8, 9, 11 to 14). The project adds its own copyright line to ID 0 and its credits to ID 10. The OFL requires a new family name, so never use "Geist" in the family name.
- A new control case that must stay as text goes into `CONTROLS` in `check.py`.

## Releases

There is no package. The font is distributed as files through GitHub releases and the jsDelivr CDN. A release changes the version in `build.py` (`VERSION`), the header of `site/emote-mono.css`, and the `@v1.0.0` CDN URLs in `README.md`, `skills/emote-mono/SKILL.md` and `site/index.html`. Run `make check`, commit, tag `vX.Y.Z`, and publish a GitHub release with the woff2, the TTF, the stylesheet and `licenses/`.

## Logo

- The logo is a colon whose two dots melt into one glyph: two 17-unit circles on a 128 grid, joined by tangent cubic curves to a 12-unit waist. The same path is in `site/favicon.svg` and in the `.mark` SVG in the nav and footer of `site/index.html`. Change them together.

## Test page surfaces

- Borders are a 1px `box-shadow` ring in `--stroke`. A surface has one ring. Do not nest a ringed surface directly inside another ringed surface.
- Drop shadows use `--lift`, which sits fully below the ring. A small offset shadow or an inset highlight next to a 1px ring makes one edge read thicker.
- Focus uses `--focus` on every control.
- Rings and focus rings paint outside the element. Any ancestor with `overflow: hidden` or a mask needs padding of at least 4px around ringed children (see `.grid`), or the clip must move to an element that has no ringed children (see `.wordmark`).
- Any element the script hides with the `hidden` attribute relies on the global `[hidden]` rule, because class rules that set `display` would otherwise win.
