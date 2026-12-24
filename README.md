# Emote Mono

A monospace font that draws emoji shortcodes like `:fire:` as color icons. The text stays plain, so copy and paste still gives the shortcode. No JavaScript or extra markup.

Type `Deploy done :rocket:` and the font draws a rocket after the closing colon. Copy the line and you get `Deploy done :rocket:` again.

## Install

**On your computer**, run `make build`, open `site/EmoteMono.ttf` and choose **Install**. Select Emote Mono in your terminal or editor.

**On the web**, put `EmoteMono.woff2` next to your stylesheet.

```css
@font-face {
  font-family: "Emote Mono";
  src: url("./EmoteMono.woff2") format("woff2");
}

pre, code, textarea {
  font-family: "Emote Mono", monospace;
  font-kerning: none;
}
```

## How it works

The font has one OpenType ligature per shortcode. The ligature replaces the characters `: f i r e :` with one color glyph. The rule is in the required ligatures feature (`rlig`), so apps rarely turn it off.

- **Width.** Each icon takes two cells, like an emoji in a terminal. The line gets shorter when the icon appears, so text after a shortcode moves left.
- **Color.** Each icon is a COLRv0 color glyph with layers from a Twemoji SVG. Apps without color font support draw the icon in one color.
- **Text.** The font changes only what you see. Screen readers, search and copy use the shortcode text.
- **Controls.** Partial or uppercase shortcodes (`:fire`, `:FIRE:`) and colons in times or code (`12:30:45`, `std::map`) stay as text.

v1 has 304 shortcodes for 290 emoji. They include all gitmoji, the gemoji "Smileys & Emotion" category, hand gestures, status symbols, and four short aliases: `:check:`, `:cross:`, `:wip:` and `:info:`.

## Build

You need Python 3.12 and uv.

```sh
make setup   # create .venv and install the requirements
make check   # build the font, then shape every shortcode with HarfBuzz
make serve   # build, then serve the test page at localhost:8765 (change it with PORT=9000)
```

`make fetch` downloads the shortcode lists and Twemoji SVGs again. The fetched files are in `source/`, so the build does not need the network.

To add a shortcode, change the selection rules in `fetch.py`, then run `make fetch check`.

## Credits

- Glyphs from [Geist Mono](https://github.com/vercel/geist-font) by Vercel and basement.studio, licensed under the [SIL Open Font License 1.1](licenses/OFL.txt). Emote Mono is a modified version under the same license.
- Icons from [Twemoji](https://github.com/jdecked/twemoji) by Twitter, Inc. and contributors, licensed under [CC BY 4.0](licenses/LICENSE-twemoji.txt). The SVGs are converted to COLRv0 color glyphs and scaled.
- Shortcodes from [gemoji](https://github.com/github/gemoji) by GitHub, Inc., [MIT](licenses/LICENSE-gemoji.txt), and [gitmoji](https://github.com/carloscuesta/gitmoji) by Carlos Cuesta, [MIT](licenses/LICENSE-gitmoji.txt).

Keep the files in `licenses/` with any copy of the font.
