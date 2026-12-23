#!/usr/bin/env python3
"""Build the portable Sage Midnight exports with Python 3.11 or newer."""

import argparse
import json
from html import escape
from pathlib import Path

from sage_core import compile_system, read

SOURCE = Path(__file__).resolve().parents[1] / "design-system"


def palette_preview(colors, glyphs):
    """Draw the five families in palette-name order for the README."""
    palette = colors["palette"]
    groups = list(colors["palette_names"].items())
    if glyphs.keys() != colors["palette_names"].keys():
        raise ValueError("Palette glyphs must cover all color families.")
    width, height, padding, gap = 900, 172, 20, 14
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}"',
        f'     width="{width}" height="{height}" role="img" aria-labelledby="title description">',
        '  <title id="title">Sage Midnight palette</title>',
        '  <desc id="description">32 colors in five families: ' +
        escape(", ".join(family for family, _ in groups)) + '.</desc>',
        f'  <rect width="{width}" height="{height}" rx="10" fill="{palette["charcoal"]}"/>',
        f'  <g fill="{palette["text"]}" font-family="system-ui, sans-serif" font-size="16" font-weight="600">',
    ]
    for y, row in ((18, groups[:2]), (92, groups[2:])):
        # Share the available width proportionally, using an equal swatch
        # width within each row while retaining a gap between families.
        swatch_width = (width - 2 * padding - gap * (len(row) - 1)) / sum(
            len(names) for _, names in row
        )
        x = padding
        for family, names in row:
            parts.append(f'    <g aria-label="{escape(family, quote=True)}">')
            mark = glyphs[family]
            ink = palette[mark["ink"]]
            parts.extend([
                f'      <svg x="{x:.3f}" y="{y - 1}" width="20" height="20" viewBox="0 0 24 24"',
                f'           fill="none" stroke="{ink}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"',
                f'           aria-hidden="true"><path d="{escape(mark["path"], quote=True)}"/></svg>',
                f'      <text x="{x + 26:.3f}" y="{y + 13}" fill="{ink}">{escape(family)}</text>',
            ])
            for key, name in names.items():
                color = palette[key]
                parts.extend([
                    f'      <rect x="{x + .5:.3f}" y="{y + 23}" width="{swatch_width - 1:.3f}"',
                    f'            height="39" rx="2" fill="{color}" stroke="{palette["border"]}" stroke-opacity=".38">',
                    f'        <title>{escape(name)} {color}</title>',
                    '      </rect>',
                ])
                x += swatch_width
            x += gap
            parts.append('    </g>')
    parts.extend(['  </g>', '</svg>'])
    return "\n".join(parts) + "\n"


def exports(source):
    system = compile_system(source, "sage")
    # Adapter usage belongs to the integrating application.
    presentation = system.presentation.catalog()
    for token in presentation.values():
        del token["consumers"]
    tokens = {"theme": "sage", "symbols": "unicode",
              "presentation": presentation, "semantic_states": system.states}
    return {"colors.json": json.dumps(system.colors, indent=2) + "\n",
            "tokens.json": json.dumps(tokens, indent=2, ensure_ascii=False) + "\n",
            "palette.svg": palette_preview(system.colors, read(source / "palette-glyphs.toml"))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on missing or stale exports")
    args = parser.parse_args()
    directory = SOURCE / "generated"
    if not args.check:
        directory.mkdir(exist_ok=True)
    for name, content in exports(SOURCE).items():
        path = directory / name
        if args.check:
            if not path.is_file() or path.read_bytes() != content.encode():
                parser.exit(1, f"Stale {name}. Run python3 scripts/build.py.\n")
        else:
            path.write_bytes(content.encode())


if __name__ == "__main__":
    main()
