# Emote Mono

A monospace font that uses OpenType ligatures to draw emoji shortcodes like `:fire:` as color icons, without JavaScript. The text stays plain, so copy, search and screen readers still get `:fire:`.

To try it, clone the repo, run `python3 -m http.server 8765 -d site` and open `localhost:8765`. The test page has a playground and a searchable list of every shortcode.

To have an AI coding agent set it up, tell it: "Read https://github.com/SanyamPunia/emote-mono/blob/main/skills/emote-mono/SKILL.md and add Emote Mono to this project." You can also install the file as an agent skill with `npx skills add SanyamPunia/emote-mono`.

## Quick start

All files are on the jsDelivr CDN, pinned to the release: `https://cdn.jsdelivr.net/gh/SanyamPunia/emote-mono@v1.0.0/site/`

| File | Use |
| --- | --- |
| `emote-mono.css` | One `@font-face` rule for the family `"Emote Mono"` |
| `EmoteMono.woff2` | The web font, 119 KB |
| `EmoteMono.ttf` | Desktop install and image renderers |
| `shortcodes.json` | Every shortcode with its emoji, description and category |

### Any HTML page

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/SanyamPunia/emote-mono@v1.0.0/site/emote-mono.css">

<style>
  pre, code, textarea { font-family: "Emote Mono", ui-monospace, monospace; }
</style>
```

To self-host, download `emote-mono.css`, `EmoteMono.woff2` and `EmoteMono.ttf` into one folder and link your copy of the stylesheet.

### Vite with Tailwind CSS v4

Add the stylesheet to `index.html`:

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/SanyamPunia/emote-mono@v1.0.0/site/emote-mono.css">
```

Then map the family in your CSS:

```css
/* src/index.css */
@import "tailwindcss";

@theme {
  --font-mono: "Emote Mono", ui-monospace, monospace;
}
```

Every `font-mono` element now draws icons. To keep your current mono font, add `--font-emote: "Emote Mono", ui-monospace, monospace;` instead and use `font-emote`.

### Next.js (App Router)

Download the font into the app:

```sh
mkdir -p app/fonts
curl -L -o app/fonts/EmoteMono.woff2 https://cdn.jsdelivr.net/gh/SanyamPunia/emote-mono@v1.0.0/site/EmoteMono.woff2
```

```tsx
// app/layout.tsx
import localFont from "next/font/local";

const emoteMono = localFont({
  src: "./fonts/EmoteMono.woff2",
  variable: "--font-emote-mono",
  display: "swap",
  // The default fallback is Arial scaled to match. That draws large proportional text with raw shortcodes while the font loads.
  adjustFontFallback: false,
  fallback: ["ui-monospace", "monospace"],
});

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={emoteMono.variable}>
      <body>{children}</body>
    </html>
  );
}
```

```css
/* app/globals.css */
@theme inline {
  --font-mono: var(--font-emote-mono);
}
```

### Desktop

Download `EmoteMono.ttf` from the [latest release](https://github.com/SanyamPunia/emote-mono/releases/latest), open it and choose **Install**.

## Shortcodes

There are 304 shortcodes for 290 emoji: every [gitmoji](https://gitmoji.dev), the gemoji "Smileys & Emotion" category, hand gestures, status symbols, and four short aliases (`:check:`, `:cross:`, `:wip:` and `:info:`). The full list is in [SHORTCODES.md](SHORTCODES.md), and the same data is at `https://cdn.jsdelivr.net/gh/SanyamPunia/emote-mono@v1.0.0/site/shortcodes.json`.

Shortcodes match in lowercase only. A shortcode that is not in the list stays as text.

## How it works

Each shortcode is one ligature in the required ligatures feature (`rlig`). The ligature replaces the characters `: f i r e :` with one COLRv0 color glyph that is two cells wide. Browsers keep `rlig` on with `letter-spacing` and when other ligatures are off. The stylistic set `ss20` is the off switch.

When you type a shortcode, the icon appears on the closing colon. The line then gets shorter by the shortcode length minus two cells, so text after it moves left.

## Known limits

- **Uppercase.** `text-transform: uppercase` and the Tailwind `uppercase` class turn `:fire:` into `:FIRE:`, which stays as text.
- **Markup inside a shortcode.** `:<b>fire</b>:` stays as text, because the font only sees one style run at a time. A split that changes only the color, as syntax highlighters do, still draws the icon.
- **Turning icons off.** Set `font-feature-settings: "ss20" 1` to show the shortcode text. It works in Chromium, Firefox and WebKit. `"rlig" 0` does not work in WebKit, and `font-variant-ligatures: none` and `"liga" 0` do not work anywhere.
- **Caret.** In an editable field, the arrow keys move through the hidden characters of an icon one at a time. Typing in the middle of an icon breaks its shortcode.
- **Fixed colors.** Icons keep their Twemoji colors on every background. Icons made only of black, such as `:black_heart:` and `:heavy_check_mark:`, draw in the text color instead.
- **One weight.** There is only a Regular. Bold and italic text uses synthetic styles from the browser.
- **Open Graph images.** Satori, which `next/og` uses, does not apply ligatures, so OG images show the raw shortcodes. Replace each shortcode with its emoji from `shortcodes.json`, and pass `emoji: "twemoji"` to `ImageResponse`. `SKILL.md` has the code.
- **Font loading.** Until the font loads, the fallback font shows the raw shortcodes. When the font arrives, each line gets shorter.

## Support

| Where | Result |
| --- | --- |
| Chromium (Chrome, Edge, Arc) | Tested. Color icons, in dev and production builds of Vite and Next.js. |
| Firefox 144 | Tested. Color icons. |
| WebKit 26 (the Safari engine) | Tested. Color icons. |
| `next/og` (Satori) | Tested. No ligatures, see Known limits. |
| Terminals and code editors | Not tested. |
| Screen readers | Not tested. The text is plain, so they read the shortcode. |

## License

The font is licensed under the [SIL Open Font License 1.1](LICENSE). You can use it in any project, including commercial ones, and you can embed it in websites and apps.

The icons come from Twemoji under [CC BY 4.0](licenses/LICENSE-twemoji.txt). When you ship the font, credit Twemoji where you credit other assets, for example in your site footer or about page:

> Emoji icons from Twemoji by Twitter, Inc. and contributors, licensed under CC BY 4.0.

If you redistribute the font files, include the [`licenses/`](licenses) folder.

## Build from source

You need Python 3.12 and uv. The built fonts are committed in `site/`, so you only need this to change the font.

```sh
make setup   # create .venv and install the requirements
make check   # build the font, then shape every shortcode with HarfBuzz
make serve   # build, then serve the test page at localhost:8765 (PORT=9000 changes it)
```

`make fetch` downloads the shortcode lists and the Twemoji SVGs again. The fetched files are in `source/`, so the build needs no network. To add a shortcode, change the selection rules in `fetch.py`, then run `make fetch check`.

## Credits

- Glyphs from [Geist Mono](https://github.com/vercel/geist-font) by Vercel and basement.studio, [SIL Open Font License 1.1](licenses/OFL.txt). Emote Mono is a modified version under the same license.
- Icons from [Twemoji](https://github.com/jdecked/twemoji) by Twitter, Inc. and contributors, [CC BY 4.0](licenses/LICENSE-twemoji.txt). The SVGs are converted to COLRv0 color glyphs and scaled.
- Shortcodes from [gemoji](https://github.com/github/gemoji) by GitHub, Inc., [MIT](licenses/LICENSE-gemoji.txt), and [gitmoji](https://github.com/carloscuesta/gitmoji) by Carlos Cuesta, [MIT](licenses/LICENSE-gitmoji.txt).
