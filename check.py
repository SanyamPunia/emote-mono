"""Shape every shortcode and a set of controls with HarfBuzz."""

import json
import sys
from pathlib import Path

import uharfbuzz as hb

# Text that contains colons but must never turn into an icon.
CONTROLS = [
    "12:30:45",
    "std::vector<int>",
    "a::b::c",
    "http://example.com",
    ":fire",
    "fire:",
    ": fire :",
    ":notacode:",
    ":FIRE:",
    "key: value",
]

blob = hb.Blob.from_file_path("site/EmoteMono.ttf")
face = hb.Face(blob)
font = hb.Font(face)
cell = font.get_glyph_h_advance(font.get_nominal_glyph(ord(":")))


def run(text):
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer)
    return buffer


def shape(text):
    buffer = run(text)
    names = [font.glyph_to_string(i.codepoint) for i in buffer.glyph_infos]
    return names, sum(p.x_advance for p in buffer.glyph_positions)


def typed(text):
    # Chrome keeps the glyphs before the last safe break and reshapes the rest
    # when a character is typed. Simulate typing the final character of text.
    before = run(text[:-1]).glyph_infos
    start = max(i.cluster for i in before if not i.flags & hb.GlyphFlags.UNSAFE_TO_BREAK)
    return shape(text[start:])[0]


failures = []
codes = [m["code"] for m in json.loads(Path("site/shortcodes.json").read_text())]
for code in codes:
    names, width = shape(code)
    if len(names) != 1 or not names[0].startswith("emote."):
        failures.append(f"{code} did not become one icon: {names}")
    elif width != cell * 2:
        failures.append(f"{code} is {width} wide, expected {cell * 2}")
    names, width = shape(f"x {code} y")
    if len(names) != 5 or width != cell * 6:
        failures.append(f"{code} broke inside a sentence: {names}")
    if not any(n.startswith("emote.") for n in typed(f"x {code}")):
        failures.append(f"{code} did not become an icon when typed")

# ss20 is the off switch, so with it every shortcode must stay as text.
for code in codes:
    buffer = hb.Buffer()
    buffer.add_str(code)
    buffer.guess_segment_properties()
    hb.shape(font, buffer, {"ss20": True})
    if any(font.glyph_to_string(i.codepoint).startswith("emote.") for i in buffer.glyph_infos):
        failures.append(f"{code} became an icon with ss20 on")

for text in CONTROLS:
    names, width = shape(text)
    if any(n.startswith("emote.") for n in names) or width != cell * len(text):
        failures.append(f"control {text!r} changed: {names}")

print(f"{len(codes)} shortcodes, {len(CONTROLS)} controls, {len(failures)} failures")
for failure in failures:
    print("  " + failure)
sys.exit(1 if failures else 0)
