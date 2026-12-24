# Emote Mono

A font that draws emoji shortcodes as color icons through an OpenType `rlig` ligature. The global rules in `~/.claude/CLAUDE.md` apply. The React and Tailwind rules do not apply, because the test page is one plain HTML file.

## Stack declaration

- Python 3.12 with uv. Pinned versions in `requirements.txt`: fontTools, picosvg, uharfbuzz.
- Test page: plain HTML, CSS and JS in `site/index.html`. Colors are tokens on `:root` with light and dark values. The one script dependency is torph 0.2.0 (MIT), which morphs the copy labels on the buttons and the shortcode tiles. The page imports it from jsdelivr in the background when it loads, and falls back to a plain text swap if the import fails.
- Combined check: `make check`. It rebuilds the font and shapes every shortcode and control with HarfBuzz. Run it before any commit.

## Layout

- `fetch.py` selects the emoji and downloads the gemoji list, the gitmoji list and one Twemoji SVG per emoji. It writes `source/shortcodes.json` and `source/svg/`.
- `source/` holds every build input, committed so the build needs no network. `GeistMono-Regular.ttf` is the base font, v1.10.0.
- `build.py` reads `source/` and writes `site/EmoteMono.ttf`, `site/EmoteMono.woff2`, `site/shortcodes.json` and `site/licenses/`. These outputs are committed, so `site/` deploys as a static folder with no build step. Run `make check` and commit them with the change that produced them.
- `check.py` shapes every shortcode and a list of controls with HarfBuzz.
- `licenses/` holds the OFL, CC BY 4.0 and MIT texts. The build copies them into `site/`.
- `video/` is the launch film. It is local only and gitignored, so it never goes into the repo. It is a Remotion project with its own `package.json` (Remotion 4.0.549). `src/Launch.tsx` holds the storyboard, the scene timing and one component per scene. `npm run render` copies `site/EmoteMono.woff2` into `video/public/` and writes `video/out/launch.mp4`. The soundtrack is `video/public/track.mp3`, "Trap Banger" by Alex Morgan, cut from 1:32.70 in `Launch.tsx`. It is third-party audio, so it is gitignored and must be placed there by hand. `scripts/sfx.mjs` synthesizes the sound effects from filtered noise, so none of them has a pitch. `EFFECTS` in `Launch.tsx` places them from the same timing constants as the animation. Keep them very quiet and keep tonal sounds out. Run `make build` first. The film draws every icon with the real font, so it never uses emoji images. Remotion is free for individuals and small companies. Larger companies need a licence.

## Conventions

- Every icon glyph is two cells wide (`CELLS` in `build.py`) with the icon centered in it. Two cells is the width terminals give emoji, so the icon sits tight with the text. The cost: a line gets shorter by `len(code) - 2` cells when the icon appears, so columns that contain shortcodes do not line up.
- Icon art is one set of layer outlines per emoji. Each shortcode gets composite glyphs that offset those layers, because COLRv0 layers have no offset of their own.
- `rlig` has two lookups. The first (`keep_context` in `build.py`) matches every pair of shortcode characters and substitutes nothing. It marks them unsafe to break, so Chrome reshapes the whole shortcode when you type the closing colon. Without it, typed shortcodes stay as text. `check.py` simulates this with `typed()`.
- Compare emoji with FE0F removed. gemoji and gitmoji disagree on the variation selector.
- The name table keeps Geist's copyright, designer and license records (IDs 0, 8, 9, 11 to 14). The project adds its own copyright line to ID 0 and its credits to ID 10. The OFL requires a new family name, so never use "Geist" in the family name.
- A new control case that must stay as text goes into `CONTROLS` in `check.py`.

## Logo

- The logo is a colon whose two dots melt into one glyph: two 17-unit circles on a 128 grid, joined by tangent cubic curves to a 12-unit waist. The same path is in `site/favicon.svg`, the `.mark` SVG in the nav and footer of `site/index.html`, and `MARK` in `video/src/Launch.tsx` (local only). Change all three together.

## Test page surfaces

- Borders are a 1px `box-shadow` ring in `--stroke`. A surface has one ring. Do not nest a ringed surface directly inside another ringed surface.
- Drop shadows use `--lift`, which sits fully below the ring. A small offset shadow or an inset highlight next to a 1px ring makes one edge read thicker.
- Focus uses `--focus` on every control.
- Rings and focus rings paint outside the element. Any ancestor with `overflow: hidden` or a mask needs padding of at least 4px around ringed children (see `.grid`), or the clip must move to an element that has no ringed children (see `.wordmark`).
- Any element the script hides with the `hidden` attribute relies on the global `[hidden]` rule, because class rules that set `display` would otherwise win.
