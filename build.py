"""Compile Geist Mono and the Twemoji SVGs in source/ into Emote Mono."""

import json
import shutil
from pathlib import Path

from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.misc.transform import Transform
from fontTools.otlLib.builder import buildCoverage, buildLigatureSubstSubtable, buildLookup
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from picosvg.svg import SVG

VERSION = 1.0
COPYRIGHT = "Copyright 2026 The Emote Mono Project Authors."
DESCRIPTION = (
    "Based on Geist Mono. Icons from Twemoji by Twitter, Inc. and contributors, CC BY 4.0, "
    "converted to color glyphs. Shortcodes from gemoji by GitHub, MIT, and gitmoji by Carlos Cuesta, MIT."
)
# The icon is a square centered on the cap height so it sits on the text line.
SIZE = 860
BOTTOM = -75
# Every icon takes two cells, the width terminals give emoji, so it sits tight with the text.
CELLS = 2

source = Path("source")
site = Path("site")


def color(value, opacity):
    # Twemoji uses hex colors plus a few named ones.
    value = {"black": "000000", "white": "ffffff"}.get(value, value).lstrip("#")
    if len(value) == 3:
        value = "".join(c * 2 for c in value)
    r, g, b = (int(value[i : i + 2], 16) / 255 for i in (0, 2, 4))
    return (round(r, 4), round(g, 4), round(b, 4), round(opacity, 4))


def layers(svg_path, glyf):
    picture = SVG.parse(str(svg_path)).topicosvg()
    box = picture.view_box()
    scale = SIZE / box.w
    # SVG grows downward and fonts grow upward, so flip y around the icon's top edge.
    flip = Transform(scale, 0, 0, -scale, -box.x * scale, BOTTOM + SIZE + box.y * scale)
    result = []
    for i, shape in enumerate(picture.shapes()):
        if shape.fill == "none" or not shape.d:
            continue
        pen = TTGlyphPen(None)
        parse_path(shape.d, TransformPen(Cu2QuPen(pen, 1, reverse_direction=True), flip))
        name = f"emote.{svg_path.stem.replace('-', '_')}.{i}"
        glyf[name] = pen.glyph()
        glyf[name].recalcBounds(glyf)
        result.append((name, color(shape.fill, shape.opacity * shape.fill_opacity)))
    return result


def glyph_name(code):
    return "emote." + code.replace("+", "plus").replace("-", "minus")


def composite(glyf, parts, offset):
    pen = TTGlyphPen(glyf)
    for part in parts:
        pen.addComponent(part, (1, 0, 0, 1, offset, 0))
    return pen.glyph()


def keep_context(font, ligatures):
    # Chrome reuses glyphs up to the last safe-to-break point when text is typed.
    # A matching context rule marks each pair of shortcode characters unsafe to break,
    # so typing the closing colon reshapes the whole shortcode. It substitutes nothing.
    glyphs = buildCoverage({g for sequence in ligatures for g in sequence}, font.getReverseGlyphMap())
    subtable = ot.ChainContextSubst()
    subtable.Format = 3
    subtable.BacktrackCoverage = [glyphs]
    subtable.InputCoverage = [glyphs]
    subtable.LookAheadCoverage = []
    subtable.SubstLookupRecord = []
    return buildLookup([subtable], table="GSUB")


def add_rlig(font, ligatures):
    gsub = font["GSUB"].table
    lookups = gsub.LookupList.Lookup
    first = len(lookups)
    lookups.append(keep_context(font, ligatures))
    lookups.append(buildLookup([buildLigatureSubstSubtable(ligatures)], table="GSUB"))
    gsub.LookupList.LookupCount = len(lookups)

    record = ot.FeatureRecord()
    record.FeatureTag = "rlig"
    record.Feature = ot.Feature()
    record.Feature.FeatureParams = None
    record.Feature.LookupListIndex = [first, first + 1]
    record.Feature.LookupCount = 2
    features = gsub.FeatureList.FeatureRecord
    # FeatureList must stay sorted by tag, so shift every index past the new record.
    index = next((i for i, r in enumerate(features) if r.FeatureTag > "rlig"), len(features))
    features.insert(index, record)
    gsub.FeatureList.FeatureCount = len(features)
    for script in gsub.ScriptList.ScriptRecord:
        systems = [script.Script.DefaultLangSys] + [r.LangSys for r in script.Script.LangSysRecord]
        for system in filter(None, systems):
            shifted = [i + 1 if i >= index else i for i in system.FeatureIndex]
            system.FeatureIndex = sorted(shifted + [index])
            system.FeatureCount = len(system.FeatureIndex)


def set_names(font):
    names = font["name"]
    copyright = names.getDebugName(0)
    for record in list(names.names):
        if record.nameID in (1, 2, 3, 4, 5, 6, 16, 17):
            names.removeNames(nameID=record.nameID)
    for i, value in {
        0: f"{copyright}. {COPYRIGHT}",
        1: "Emote Mono",
        2: "Regular",
        3: f"{VERSION:.3f};EmoteMono-Regular",
        4: "Emote Mono Regular",
        5: f"Version {VERSION:.3f}",
        6: "EmoteMono-Regular",
        10: DESCRIPTION,
    }.items():
        names.setName(value, i, 3, 1, 0x409)
    font["OS/2"].achVendID = "NONE"
    font["head"].fontRevision = VERSION


def main():
    font = TTFont(source / "GeistMono-Regular.ttf", recalcTimestamp=False)
    glyf, hmtx = font["glyf"], font["hmtx"]
    cmap = font.getBestCmap()
    cell = hmtx["colon"][0]
    entries = json.loads((source / "shortcodes.json").read_text())
    width = cell * CELLS
    offset = (width - SIZE) // 2

    palette, colr, ligatures, manifest = [], {}, {}, []
    for entry in entries:
        parts = layers(source / "svg" / entry["svg"], glyf)
        for name, _ in parts:
            hmtx[name] = (SIZE, glyf[name].xMin if glyf[name].numberOfContours else 0)
        for code in entry["shortcodes"]:
            text = f":{code}:"
            base = glyph_name(code)
            glyf[base] = composite(glyf, [n for n, _ in parts], offset)
            colr[base] = []
            for i, (name, rgba) in enumerate(parts):
                layer = f"{base}.{i}"
                glyf[layer] = composite(glyf, [name], offset)
                if rgba not in palette:
                    palette.append(rgba)
                colr[base].append((layer, palette.index(rgba)))
            for name in [base] + [layer for layer, _ in colr[base]]:
                glyf[name].recalcBounds(glyf)
                hmtx[name] = (width, glyf[name].xMin)
            ligatures[tuple(cmap[ord(c)] for c in text)] = base
            manifest.append({"code": text, "emoji": entry["emoji"], "description": entry["description"], "category": entry["category"], "gitmoji": entry["gitmoji"]})

    order = font.getGlyphOrder()
    font.setGlyphOrder(order + [n for n in glyf.keys() if n not in set(order)])
    gdef = font["GDEF"].table.GlyphClassDef.classDefs
    for name in colr:
        gdef[name] = 1
    font["COLR"] = buildCOLR(colr, version=0)
    font["CPAL"] = buildCPAL([palette])
    add_rlig(font, ligatures)
    set_names(font)

    site.mkdir(exist_ok=True)
    font.save(site / "EmoteMono.ttf")
    font.flavor = "woff2"
    font.save(site / "EmoteMono.woff2")
    manifest.sort(key=lambda m: m["code"])
    (site / "shortcodes.json").write_text(json.dumps(manifest, ensure_ascii=False) + "\n")
    shutil.copytree("licenses", site / "licenses", dirs_exist_ok=True)
    print(len(ligatures), "shortcodes,", len(palette), "colors,", len(font.getGlyphOrder()), "glyphs")


if __name__ == "__main__":
    main()
