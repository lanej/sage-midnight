#!/usr/bin/env python3
"""Build the portable Sage Midnight exports with Python 3.11 or newer."""

import argparse
import json
from html import escape
from pathlib import Path

from sage_core import compile_system, read
from sage_native import render_native
from syntax_review import review_exports
from portable_formats import css_export, toml_export

SOURCE = Path(__file__).resolve().parents[1] / "design-system"


def palette_preview(colors, glyphs):
    """Draw the named swatch library in family order for the README."""
    palette = colors["palette"]
    groups = list(colors["palette_names"].items())
    if glyphs.keys() != colors["palette_names"].keys():
        raise ValueError("Palette glyphs must cover all color families.")
    width, padding = 800, 24
    column_gap, row_gap, family_gap = 14, 12, 26
    header_height, swatch_height, card_height = 40, 64, 105

    def columns(names):
        return min(4, len(names))

    def rows(names):
        count = columns(names)
        return (len(names) + count - 1) // count

    def section_height(names):
        count = rows(names)
        return header_height + count * card_height + (count - 1) * row_gap

    height = (2 * padding + sum(section_height(names) for _, names in groups)
              + family_gap * (len(groups) - 1))
    description = "; ".join(
        f"{family}: " + ", ".join(f"{name} {palette[key]}" for key, name in names.items())
        for family, names in groups
    )
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}"',
        f'     width="{width}" height="{height}" role="img" aria-labelledby="title description">',
        '  <title id="title">Headland color library</title>',
        f'  <desc id="description">{escape(description)}.</desc>',
        f'  <rect width="{width}" height="{height}" rx="12" fill="{palette["charcoal"]}"/>',
        f'  <g fill="{palette["text"]}" font-family="system-ui, sans-serif">',
    ]
    y = padding
    for family, names in groups:
        mark = glyphs[family]
        ink = palette[mark["ink"]]
        count = columns(names)
        swatch_width = (width - 2 * padding - (count - 1) * column_gap) / count
        parts.extend([
            f'    <g aria-label="{escape(family, quote=True)}">',
            f'      <svg x="{padding}" y="{y}" width="26" height="26" viewBox="0 0 24 24"',
            f'           fill="none" stroke="{ink}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"',
            f'           aria-hidden="true"><path d="{escape(mark["path"], quote=True)}"/></svg>',
            f'      <text x="{padding + 36}" y="{y + 20}" fill="{ink}" font-size="22" font-weight="650">{escape(family)}</text>',
            f'      <text x="{width - padding}" y="{y + 20}" text-anchor="end" fill="{palette["muted"]}" font-size="14">{escape(mark["usage"])}</text>',
        ])
        for index, (key, name) in enumerate(names.items()):
            color = palette[key]
            x = padding + (index % count) * (swatch_width + column_gap)
            top = y + header_height + (index // count) * (card_height + row_gap)
            parts.extend([
                '      <g>',
                f'        <rect x="{x:.3f}" y="{top}" width="{swatch_width:.3f}" height="{swatch_height}"',
                f'              rx="5" fill="{color}" stroke="{palette["border"]}" stroke-opacity=".55">',
                f'          <title>{escape(name)} {color}</title>',
                '        </rect>',
                f'        <text x="{x:.3f}" y="{top + swatch_height + 19}" fill="{palette["snow"]}" font-size="17" font-weight="600">{escape(name)}</text>',
                f'        <text x="{x:.3f}" y="{top + swatch_height + 37}" fill="{palette["muted"]}" font-family="ui-monospace, monospace" font-size="14">{color}</text>',
                '      </g>',
            ])
        parts.append('    </g>')
        y += section_height(names) + family_gap
    parts.extend(['  </g>', '</svg>'])
    return "\n".join(parts) + "\n"


def mobile_palette_preview(colors, glyphs):
    """Keep each label legible when GitHub displays a narrow README."""
    palette = colors["palette"]
    groups = colors["palette_names"]
    y = 12
    parts = []
    for family, names in groups.items():
        mark = glyphs[family]
        ink = palette[mark["ink"]]
        if parts:
            parts.append(f'  <path d="M12 {y + 2}H348" stroke="{palette["statusline_directory"]}"/>')
            y += 17
        parts.extend([
            f'  <g aria-label="{escape(family)}">',
            f'    <svg x="11" y="{y}" width="21" height="21" viewBox="0 0 24 24" fill="none" '
            f'stroke="{ink}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{escape(mark["path"])}"/></svg>',
            f'    <text x="38" y="{y+16}" fill="{ink}" font-size="16" font-weight="bold">{escape(family)}</text>',
            f'    <text x="348" y="{y+15}" text-anchor="end" fill="{palette["null_gray"]}" '
            f'font-size="12">{escape(mark["short_usage"])}</text>',
        ])
        y += 32
        entries = list(names.items())
        while entries:
            # Keep the Teal pair together and avoid a single orphan swatch.
            count = 3 if len(entries) == 6 else min(4, len(entries))
            row, entries = entries[:count], entries[count:]
            widths = [(336 - 6 * (count - 1)) / count] * count
            if [name for _, name in row] == ["Periwinkle", "Deep Periwinkle", "Cool Violet"]:
                widths = [96, 128, 100]
            x = 12
            for (key, name), width in zip(row, widths, strict=True):
                color = palette[key]
                parts.extend([
                    f'    <g aria-label="{escape(name)} {color}"><rect x="{x:g}" y="{y}" width="{width:g}" '
                    f'height="33" rx="3.5" stroke="{palette["border"]}" stroke-opacity=".55" fill="{color}"/>',
                    f'      <text x="{x:g}" y="{y+49}" fill="{palette["snow"]}" font-size="12.6" '
                    f'font-weight="bold" letter-spacing="-.28">{escape(name)}</text>',
                    f'      <text x="{x:g}" y="{y+64}" fill="{palette["null_gray"]}" font-family="monospace" '
                    f'font-size="11.75">{color}</text></g>',
                ])
                x += width + 6
            y += 77
        parts.append("  </g>")
    height = y + 2
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="360" height="{height}" viewBox="0 0 360 {height}" '
        'font-family="Arial,Helvetica,sans-serif" role="img" aria-labelledby="title">',
        '  <title id="title">Headland color library</title>',
        f'  <rect width="360" height="{height}" rx="6" fill="{palette["charcoal"]}"/>',
        *parts, '</svg>', '',
    ])


def exports(source):
    system = compile_system(source, "sage")
    # Adapter usage belongs to the integrating application.
    presentation = system.presentation.catalog()
    for token in presentation.values():
        del token["consumers"]
    tokens = {"theme": "sage", "symbols": "unicode",
              "presentation": presentation, "semantic_states": system.states}
    glyphs = read(source / "palette-glyphs.toml")
    outputs = {"colors.json": json.dumps(system.colors, indent=2) + "\n",
               "tokens.json": json.dumps(tokens, indent=2, ensure_ascii=False) + "\n",
               "colors.toml": toml_export(system.colors),
               "sage-midnight.css": css_export(system.colors),
               "palette.svg": palette_preview(system.colors, glyphs),
               "palette-mobile.svg": mobile_palette_preview(system.colors, glyphs)}
    outputs.update(review_exports(source, system.colors))
    # The public profile uses portable Sage names; the legacy profile preserves
    # existing dotfiles identifiers and byte-for-byte native compatibility.
    for prefix, profile in (("native", "sage-midnight"), ("compat/dotfiles", "dotfiles")):
        native = render_native(source, compile_system(source, "sage"), profile=profile)
        outputs.update({f"{prefix}/{name}": content for name, content in native.items()})
    return outputs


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
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content.encode())


if __name__ == "__main__":
    main()
