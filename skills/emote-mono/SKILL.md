---
name: emote-mono
description: Add the Emote Mono font to a project, so emoji shortcodes like :fire: in code blocks, logs, textareas and commit lists draw as color icons while the text stays plain. Covers plain HTML, Vite with Tailwind CSS v4, Next.js with next/font, any other web project, desktop install, Open Graph images, turning icons off, verification and the license credit. Use when someone asks to add Emote Mono, render emoji shortcodes as icons with a font, or make gitmoji or :shortcode: text show emoji without JavaScript.
---

# Add Emote Mono to a project

Emote Mono is a monospace font based on Geist Mono. It has one OpenType ligature per shortcode, so the text `:fire:` draws as a color flame. The text in the document does not change, so copy, search and screen readers get `:fire:`. No JavaScript and no package are needed. It is one font file.

- Family name: `"Emote Mono"`. One weight (400), one style (normal).
- Version: 1.0.0. Every file is on the CDN at `https://cdn.jsdelivr.net/gh/SanyamPunia/emote-mono@v1.0.0/site/`:
  - `emote-mono.css`: one `@font-face` rule for the family
  - `EmoteMono.woff2`: the web font
  - `EmoteMono.ttf`: desktop install and image renderers
  - `shortcodes.json`: an array of `{ code, emoji, description, category, gitmoji }`
- Shortcode list: https://github.com/SanyamPunia/emote-mono/blob/main/SHORTCODES.md (304 shortcodes, lowercase only)
- Live demo with a searchable list: https://emote-mono.vercel.app

## 1. Pick the setup that matches the project

Look at the project files first.

| The project has | Use |
| --- | --- |
| `next` in `package.json` | Section 2C |
| `vite` and `tailwindcss` v4 in `package.json` | Section 2B |
| Any other web project, or only HTML files | Section 2A |

Apply the font only where icons are wanted, usually `pre`, `code`, `textarea`, log views and commit lists. Do not set it on the whole `body` unless the user asks, because it is a monospace font.

## 2A. Any web page

Add this link anywhere in the `<head>` of each page. Its order relative to other stylesheets does not matter, because it only defines the font:

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/SanyamPunia/emote-mono@v1.0.0/site/emote-mono.css">
```

Then use the family in the project's CSS:

```css
pre, code, textarea { font-family: "Emote Mono", ui-monospace, monospace; }
```

To self-host instead, download `emote-mono.css`, `EmoteMono.woff2` and `EmoteMono.ttf` from the CDN into one folder that the site serves, and link that copy of `emote-mono.css`.

## 2B. Vite with Tailwind CSS v4

Add the link from section 2A to the `<head>` of `index.html`. Then map the family in the main CSS file, after the Tailwind import:

```css
@import "tailwindcss";

@theme {
  --font-mono: "Emote Mono", ui-monospace, monospace;
}
```

Every `font-mono` element now draws icons. If the project already has a mono font that it must keep, define `--font-emote: "Emote Mono", ui-monospace, monospace;` instead and use the `font-emote` class where icons are wanted.

## 2C. Next.js (App Router)

Download the font into the app folder:

```sh
mkdir -p app/fonts
curl -L -o app/fonts/EmoteMono.woff2 https://cdn.jsdelivr.net/gh/SanyamPunia/emote-mono@v1.0.0/site/EmoteMono.woff2
```

With a `src/app/` folder, use `src/app/fonts` in both commands.

```tsx
// app/layout.tsx
import localFont from "next/font/local";

const emoteMono = localFont({
  src: "./fonts/EmoteMono.woff2",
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

## 2D. Desktop

Download `EmoteMono.ttf` from https://github.com/SanyamPunia/emote-mono/releases/latest and install it. Terminals and code editors are not tested.

## 3. Avoid these mistakes

- **Uppercase.** `text-transform: uppercase` or the Tailwind `uppercase` class turns `:fire:` into `:FIRE:`, which stays as text. Do not put shortcodes in uppercase elements.
- **Markup inside a shortcode.** `:<b>fire</b>:` stays as text. Keep each shortcode in one element. A split that changes only the color, as syntax highlighters do, still works.
- **Showing the raw text.** To show `:fire:` as text inside Emote Mono, set `font-feature-settings: "ss20" 1` on that element. Do not use `"rlig" 0`, because Safari ignores it. `font-variant-ligatures: none` and `"liga" 0` do not turn icons off.
- **Unknown shortcodes.** Only the codes in `SHORTCODES.md` draw icons. Others stay as text. Check the list before you promise an icon.
- **Open Graph images.** Satori (`next/og`, `@vercel/og`) does not apply ligatures. In an OG image, replace each shortcode with its emoji, and pass `emoji: "twemoji"` to `ImageResponse`:

  ```ts
  const shortcodes: { code: string; emoji: string }[] = await fetch(
    "https://cdn.jsdelivr.net/gh/SanyamPunia/emote-mono@v1.0.0/site/shortcodes.json",
  ).then((r) => r.json());

  const toEmoji = new Map(shortcodes.map((s) => [s.code, s.emoji]));
  const withEmoji = (text: string) => text.replace(/:[a-z0-9_+-]+:/g, (code) => toEmoji.get(code) ?? code);
  ```

- **Editable fields.** In a textarea or input, the arrow keys move through the hidden characters of an icon one at a time, and typing in the middle of an icon breaks its shortcode. Mention this in your report when you apply the font to an editable field.

## 4. Verify

Do these checks in the browser without changing the project's files. Add test elements from the console and remove them after.

1. Start the app and open a page that loads the font.
2. In the console, add a test element: `const t = Object.assign(document.createElement("pre"), { textContent: ":sparkles: :bug: 12:30:45" }); t.style.fontFamily = '"Emote Mono"'; document.body.append(t);`
3. Check that `:sparkles:` and `:bug:` draw as color icons and `12:30:45` stays as text.
4. `document.fonts.check('16px "Emote Mono"')` must return `true`.
5. Width: each icon is two characters wide. Put `:sparkles:` and `xx` in two `<span>` elements with `font-family: "Emote Mono"` and `white-space: pre`. Their `getBoundingClientRect().width` values must be equal.
6. Remove the test elements. For a production build, run the build and the preview, and repeat steps 2 to 5.

## 5. Add the credit

The font is licensed under the SIL Open Font License 1.1, so any project can use it, including commercial ones. The icons come from Twemoji under CC BY 4.0, which requires credit. Add this line where the project credits other assets. If the project has no credits yet, add it to the footer, or to the README for a project without a footer:

> Emoji icons from Twemoji by Twitter, Inc. and contributors, licensed under CC BY 4.0.

If the project ships the font files themselves (self-hosting or Next.js), also add the license texts from https://github.com/SanyamPunia/emote-mono/tree/main/licenses next to the font files.

## 6. Report to the user

Say which setup you used, which elements now use Emote Mono, the result of the checks in section 4, where you added the credit, and the editable-field note if it applies.
