"""Download the shortcode lists and Twemoji SVGs into source/."""

import json
import urllib.request
from pathlib import Path

GEMOJI = "https://raw.githubusercontent.com/github/gemoji/master/db/emoji.json"
GITMOJI = "https://raw.githubusercontent.com/carloscuesta/gitmoji/master/packages/gitmojis/src/gitmojis.json"
TWEMOJI = "https://cdn.jsdelivr.net/gh/jdecked/twemoji@17.0.3/assets/svg/{}.svg"

HANDS = ("thumbs", "hand", "clapping", "flexed", "fingers", "eyes", "brain", "pointing")
STATUS = ("check mark", "cross mark", "circle", "warning", "no entry", "question", "exclamation", "information")
# Plain status words that gemoji spells differently.
EXTRA = {"check": "✅", "cross": "❌", "wip": "🚧", "info": "ℹ️"}

source = Path("source")


def get(url):
    with urllib.request.urlopen(url) as response:
        return response.read()


def bare(emoji):
    # gitmoji and gemoji disagree on the FE0F variation selector, so compare without it.
    return emoji.replace("\ufe0f", "")


def wanted(entry, gitmoji):
    category, description = entry["category"], entry["description"]
    if bare(entry["emoji"]) in gitmoji or category == "Smileys & Emotion":
        return True
    if category == "People & Body":
        if description.startswith(("man ", "woman ", "men ", "women ", "person ", "people ")):
            return False
        return any(word in description for word in HANDS)
    return category == "Symbols" and any(word in description for word in STATUS)


def codepoints(emoji):
    # Twemoji drops FE0F from file names except in ZWJ sequences.
    points = [f"{ord(c):x}" for c in emoji]
    stripped = [p for p in points if p != "fe0f"]
    return ["-".join(stripped), "-".join(points)]


def main():
    gemoji = json.loads(get(GEMOJI))
    gitmoji = {bare(g["emoji"]) for g in json.loads(get(GITMOJI))["gitmojis"]}
    selected = {}
    for entry in gemoji:
        if wanted(entry, gitmoji):
            selected[entry["emoji"]] = {
                "emoji": entry["emoji"],
                "description": entry["description"],
                "category": entry["category"],
                "shortcodes": list(entry["aliases"]),
                "gitmoji": bare(entry["emoji"]) in gitmoji,
            }
    by_emoji = {e["emoji"]: e for e in gemoji}
    for code, emoji in EXTRA.items():
        if emoji not in selected:
            entry = by_emoji[emoji]
            selected[emoji] = {
                "emoji": emoji,
                "description": entry["description"],
                "category": entry["category"],
                "shortcodes": list(entry["aliases"]),
                "gitmoji": False,
            }
        selected[emoji]["shortcodes"].append(code)

    (source / "svg").mkdir(parents=True, exist_ok=True)
    entries = []
    for item in selected.values():
        for name in codepoints(item["emoji"]):
            path = source / "svg" / f"{name}.svg"
            if not path.exists():
                try:
                    path.write_bytes(get(TWEMOJI.format(name)))
                except urllib.error.HTTPError:
                    continue
            item["svg"] = path.name
            entries.append(item)
            break
        else:
            print("no Twemoji art for", item["description"])
    (source / "shortcodes.json").write_text(json.dumps(entries, ensure_ascii=False, indent=1) + "\n")
    print(len(entries), "emoji,", sum(len(e["shortcodes"]) for e in entries), "shortcodes")


if __name__ == "__main__":
    main()
