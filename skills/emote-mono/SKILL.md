---
name: emote-mono
description: Add the Emote Mono font to a project, so emoji shortcodes like :fire: in code blocks, logs, textareas and commit lists draw as color icons while the text stays plain. Covers plain HTML (CDN), any bundler through npm, Vite with Tailwind CSS v4, Next.js with next/font, desktop install, Open Graph images, turning icons off, verification and the license credit. Use when someone asks to add Emote Mono, render emoji shortcodes as icons with a font, or make gitmoji or :shortcode: text show emoji without JavaScript.
---

# Add Emote Mono to a project

Emote Mono is a monospace font based on Geist Mono. It has one OpenType ligature per shortcode, so the text `:fire:` draws as a color flame. The text in the document does not change, so copy, search and screen readers get `:fire:`. No JavaScript is needed.

- Family name: `"Emote Mono"`. One weight (400), one style (normal).
- Version: 1.0.0. CDN base: `https://cdn.jsdelivr.net/gh/SanyamPunia/emote-mono@v1.0.0/site/`
- npm package: `emote-mono`
- Shortcode list: https://github.com/SanyamPunia/emote-mono/blob/main/SHORTCODES.md (304 shortcodes, lowercase only). Data: `emote-mono/shortcodes.json`, an array of `{ code, emoji, description, category, gitmoji }`.

## 1. Pick the setup that matches the project

Look at the project files first.

| The project has | Use |
| --- | --- |
| `next` in `package.json` | Section 2C |
| `vite` and `tailwindcss` v4 in `package.json` | Section 2B |
| Another bundler (webpack, Parcel, Astro, SvelteKit, Remix) | Section 2A, then import the CSS in the app entry |
| No `package.json`, only HTML files | Section 2D |

Apply the font only where icons are wanted, usually `pre`, `code`, `textarea`, log views and commit lists. Do not set it on the whole `body` unless the user asks, because it is a monospace font.

## 2A. Any bundler (npm)

```sh
npm install emote-mono
```

Import the stylesheet once, in the app entry or the global CSS:

```js
import "emote-mono/css";
```

or, in CSS:

```css
@import "emote-mono/css";
```

Then use the family:

```css
pre, code, textarea { font-family: "Emote Mono", ui-monospace, monospace; }
```

The stylesheet points to `EmoteMono.woff2` and `EmoteMono.ttf` next to it. Bundlers copy and hash both files.

## 2B. Vite with Tailwind CSS v4

```sh
npm install emote-mono
```

```css
/* src/index.css, after the Tailwind import */
@import "tailwindcss";
@import "emote-mono/css";

@theme {
  --font-mono: "Emote Mono", ui-monospace, monospace;
}
```

Every `font-mono` element now draws icons. If the project already has a mono font that it must keep, define `--font-emote: "Emote Mono", ui-monospace, monospace;` instead and use the `font-emote` class where icons are wanted.

## 2C. Next.js (App Router)

```sh
npm install emote-mono
```

```tsx
// app/layout.tsx
import localFont from "next/font/local";

const emoteMono = localFont({
  src: "../node_modules/emote-mono/site/EmoteMono.woff2",
  variable: "--font-emote-mono",
  display: "swap",
  // Required. The default fallback is Arial scaled to match, which draws large proportional text while the font loads.
  adjustFontFallback: false,
  fallback: ["ui-monospace", "monospace"],
});
```

Add `emoteMono.variable` to the `className` of `<html>`, next to the classes that are already there. Then map the variable in `app/globals.css`:

```css
@theme inline {
  --font-mono: var(--font-emote-mono);
}
```

`src` is relative to the file that calls `localFont`. With a `src/app/` folder, use `"../../node_modules/emote-mono/site/EmoteMono.woff2"`.

## 2D. Plain HTML (CDN)

Add this to the `<head>` of each page:

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/SanyamPunia/emote-mono@v1.0.0/site/emote-mono.css">
```

Then use the family in the site's CSS:

```css
pre, code, textarea { font-family: "Emote Mono", ui-monospace, monospace; }
```

To self-host instead, download `EmoteMono.woff2`, `EmoteMono.ttf` and `emote-mono.css` from the CDN base into one folder and link the local `emote-mono.css`.

## 2E. Desktop

Download `EmoteMono.ttf` from https://github.com/SanyamPunia/emote-mono/releases/latest and install it. Terminals and code editors are not tested.

## 3. Avoid these mistakes

- **Uppercase.** `text-transform: uppercase` or the Tailwind `uppercase` class turns `:fire:` into `:FIRE:`, which stays as text. Do not put shortcodes in uppercase elements.
- **Markup inside a shortcode.** `:<b>fire</b>:` stays as text. Keep each shortcode in one element. A split that changes only the color, as syntax highlighters do, still works.
- **Showing the raw text.** To show `:fire:` as text inside Emote Mono, set `font-feature-settings: "ss20" 1` on that element. Do not use `"rlig" 0`, because Safari ignores it. `font-variant-ligatures: none` and `"liga" 0` do not turn icons off.
- **Unknown shortcodes.** Only the codes in `SHORTCODES.md` draw icons. Others stay as text. Check the list before you promise an icon.
- **Open Graph images.** Satori (`next/og`, `@vercel/og`) does not apply ligatures. In an OG image, replace each shortcode with its emoji from `shortcodes.json`, and pass `emoji: "twemoji"` to `ImageResponse`:

  ```ts
  import shortcodes from "emote-mono/shortcodes.json";

  const toEmoji = new Map(shortcodes.map((s) => [s.code, s.emoji]));
  const withEmoji = (text: string) => text.replace(/:[a-z0-9_+-]+:/g, (code) => toEmoji.get(code) ?? code);
  ```

- **Editable fields.** In a textarea, the arrow keys move through the hidden characters of an icon one at a time. Tell the user if they plan a code editor on top of it.

## 4. Verify

1. Start the app and open a page with `:sparkles: :bug: 12:30:45` in an Emote Mono element.
2. Check that `:sparkles:` and `:bug:` draw as color icons and `12:30:45` stays as text.
3. In the browser console, `document.fonts.check('16px "Emote Mono"')` must return `true`.
4. Each icon is two characters wide. A `:sparkles:` element measures the same width as `xx` in the same font.
5. For a production build, run the build and the preview, and check the same page again.

## 5. Add the credit

The font is licensed under the SIL Open Font License 1.1, so any project can use it, including commercial ones. The icons come from Twemoji under CC BY 4.0, which requires credit. Add this line where the project credits other assets, for example the footer, an about page or the README:

> Emoji icons from Twemoji by Twitter, Inc. and contributors, licensed under CC BY 4.0.

If the project redistributes the font files themselves, it must include the license texts from https://github.com/SanyamPunia/emote-mono/tree/main/licenses. The npm package already contains them.

## 6. Report to the user

Say which setup you used, which elements now use Emote Mono, the result of the checks in section 4, and where you added the credit.
