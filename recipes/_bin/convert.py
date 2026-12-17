#!/usr/bin/env python3
"""Convert recipe amounts between volume and grams using weights.toml.

Usage:
    python3 recipes/_bin/convert.py <ingredient> <amount>

Examples:
    python3 recipes/_bin/convert.py all-purpose flour "1 cup + 3 T"   # volume to grams
    python3 recipes/_bin/convert.py butter 113g                       # grams to volume
    python3 recipes/_bin/convert.py egg 2                             # count to grams

Volumes use cup(s), T, and tsp, joined with "+". Amounts can use unicode
fractions (1⅔) or slashes (1 2/3).
"""
import re
import sys
import tomllib
import unicodedata
from pathlib import Path

WEIGHTS = Path(__file__).with_name("weights.toml")

# Names used in recipes that differ from the chart's names
ALIASES = {
    "flour": "all-purpose flour",
    "sugar": "sugar granulated",
    "granulated sugar": "sugar granulated",
    "powdered sugar": "confectioners",
    "confectioners sugar": "confectioners",
    "light brown sugar": "brown sugar",
    "dark brown sugar": "brown sugar",
    "unsalted butter": "butter",
    "neutral oil": "vegetable oil",
    "cocoa powder": "cocoa",
    "unsweetened cocoa powder": "cocoa",
    "eggs": "egg fresh",
    "egg": "egg fresh",
}

TSP_PER = {"cup": 48, "cups": 48, "T": 3, "tsp": 1}
FRACTIONS = {"⅛": 1 / 8, "¼": 1 / 4, "⅓": 1 / 3, "⅜": 3 / 8, "½": 1 / 2, "⅝": 5 / 8,
             "⅔": 2 / 3, "¾": 3 / 4, "⅞": 7 / 8}


def words(text):
    # Drop accents so "puree" matches "purée"
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.findall(r"[a-z0-9-]+", text.lower())


def load_chart():
    """Return (name, volume, grams) rows, where grams is a number or a [low, high] range."""
    with WEIGHTS.open("rb") as f:
        sections = tomllib.load(f)
    return [(name, volume, grams)
            for section in sections.values()
            for name, (volume, grams) in section.items()]


def fmt_grams(grams):
    return " to ".join(map(str, grams)) if isinstance(grams, list) else str(grams)


def find(rows, query):
    query = ALIASES.get(" ".join(words(query)), query)
    wanted = words(query)
    matches = [r for r in rows if all(w in words(r[0]) for w in wanted)]
    exact = [r for r in matches if words(r[0]) == wanted]
    if exact:
        return exact[0]
    names = sorted({r[0] for r in matches})
    if len(names) == 1:
        return matches[0]
    if not names:
        sys.exit(f"No ingredient in weights.toml matches '{query}'")
    sys.exit(f"'{query}' matches several ingredients, be more specific:\n  " + "\n  ".join(names))


def parse_number(text):
    text = text.strip()
    total = 0.0
    for part in text.split():
        if "/" in part:
            num, den = part.split("/")
            total += float(num) / float(den)
        else:
            digits = part.rstrip("".join(FRACTIONS))
            total += float(digits) if digits else 0
            total += sum(FRACTIONS[ch] for ch in part[len(digits):])
    return total


def parse_volume(text):
    """Return the volume in teaspoons, or None if text has no volume units."""
    total = 0.0
    for part in text.split("+"):
        m = re.fullmatch(r"\s*([\d\s/" + "".join(FRACTIONS) + r"]+?)\s*(cups?|T|tsp)\s*", part)
        if not m:
            return None
        total += parse_number(m.group(1)) * TSP_PER[m.group(2)]
    return total


def chart_rate(row):
    """Return (grams per tsp, None) for volume rows or (None, grams per item) for count rows."""
    name, volume, grams = row
    if isinstance(grams, list):
        grams = sum(grams) / len(grams)
    volume = re.sub(r"\(.*?\)", "", volume).strip()
    tsp = parse_volume(volume)
    if tsp:
        return grams / tsp, None
    m = re.match(r"([\d" + "".join(FRACTIONS) + r"]+)", volume)
    return None, grams / parse_number(m.group(1))


def fmt(amount, unit):
    whole = int(amount + 1e-9)
    frac = amount - whole
    symbol = next((s for s, v in FRACTIONS.items() if abs(v - frac) < 1e-6), "")
    number = (str(whole) if whole or not symbol else "") + symbol
    if unit == "cup" and amount > 1:
        unit = "cups"
    return f"{number} {unit}"


def candidates(tsp_total):
    """Yield (parts, tsp) for common measures near tsp_total."""
    max_cups = int(tsp_total / 48) + 1
    for whole in range(max_cups + 1):
        for frac in (0, 1 / 4, 1 / 3, 1 / 2, 2 / 3, 3 / 4):
            cups = whole + frac
            for half_t in range(8):
                t = half_t / 2
                parts = []
                if cups:
                    parts.append(fmt(cups, "cup"))
                if t:
                    parts.append(fmt(t, "T"))
                if parts:
                    yield parts, cups * 48 + t * 3
            if cups == 0:
                for quarter_tsp in range(1, 12):
                    tsp = quarter_tsp / 4
                    yield [fmt(tsp, "tsp")], tsp


def grams_to_volume(grams, g_per_tsp):
    tsp_total = grams / g_per_tsp
    print(f"{grams:g}g = {tsp_total / 48:.2f} cups = {tsp_total / 3:.1f} T = {tsp_total:.1f} tsp")
    options = sorted(candidates(tsp_total), key=lambda c: (abs(c[1] - tsp_total), len(c[0])))
    closest = options[0]
    # Fewer parts is simpler, and whole tablespoons are simpler than half tablespoons
    simple = min((c for c in options if abs(c[1] - tsp_total) / tsp_total <= 0.03),
                 key=lambda c: (len(c[0]), "½ T" in c[0][-1], abs(c[1] - tsp_total)), default=None)
    shown = [("closest", closest)]
    if simple and simple != closest:
        shown.append(("simplest within 3%", simple))
    for label, (parts, tsp) in shown:
        g = tsp * g_per_tsp
        print(f"{label}: {' + '.join(parts)} ({g:.0f}g, {(g - grams) / grams:+.1%})")


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    ingredient, amount = " ".join(sys.argv[1:-1]), sys.argv[-1]
    row = find(load_chart(), ingredient)
    g_per_tsp, g_per_item = chart_rate(row)
    print(f"{row[0]}: {row[1]} = {fmt_grams(row[2])}g")

    grams_match = re.fullmatch(r"\s*([\d.]+)\s*g\s*", amount)
    if grams_match:
        grams = float(grams_match.group(1))
        if g_per_item:
            print(f"{grams:g}g = {grams / g_per_item:.2f} items")
        else:
            grams_to_volume(grams, g_per_tsp)
        return

    tsp = parse_volume(amount)
    if tsp is not None:
        if not g_per_tsp:
            sys.exit(f"{row[0]} is measured by count, not volume")
        print(f"{amount} = {tsp * g_per_tsp:.0f}g")
        return

    if g_per_item:
        print(f"{amount} = {parse_number(amount) * g_per_item:.0f}g")
        return
    sys.exit(f"Could not read amount '{amount}'. Use grams (151g) or volume (1 cup + 3 T).")


if __name__ == "__main__":
    main()
