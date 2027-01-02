"""Publish the same measured relationships and annotated examples to GitHub and Hugo."""
from html import escape
import json
import re

from sage_core import read
from theme_palette_variants import contrast
from theme_semantic_matrix import validate_matrix


def tokens(line, roles):
    cursor = 0
    for match in re.finditer(r"\[([a-z.]+)\|([^\]]+)\]", line):
        if match.start() > cursor:
            yield ["variable", line[cursor:match.start()]]
        role, text = match.groups()
        if "syntax." + role not in roles:
            raise ValueError(f"Unknown syntax role {role}")
        yield [role, text]
        cursor = match.end()
    if cursor < len(line):
        yield ["variable", line[cursor:]]


def svg(width, height, content, roles, title):
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f'<title>{title}</title>',
        f'<rect width="100%" height="100%" fill="{roles["surface"]}"/>',
        f'<g font-family="monospace" font-size="14" fill="{roles["text"]}">',
        *content, '</g></svg>', '',
    ])


def specimens(group, roles):
    content = []
    width = max(400, 36 + 9 * max(sum(len(text) for _, text in line)
                                for lines in group.values() for line in lines))
    for col, (lang, lines) in enumerate(group.items()):
        x = 16 + col * width
        content.append(f'<text x="{x}" y="28" fill="{roles["accent"]}" font-weight="bold">{lang}</text>')
        for i, line in enumerate(lines):
            spans = []
            for role, text in line:
                style = ' font-style="italic"' if role in ("lifetime", "null") else ""
                ink = roles["syntax." + role]
                spans.append(f'<tspan fill="{ink}"{style}>{escape(text)}</tspan>')
            content.append(f'<text x="{x}" y="{58+i*20}" xml:space="preserve">{"".join(spans)}</text>')
    return svg(width * len(group), 66 + 20 * max(map(len, group.values())), content, roles,
               "Headland syntax in Rust, Go and TypeScript")


def heatmap(rows, roles):
    content = []
    for x, label in zip((18, 226, 446, 610), ["From", "To", "OKLab target", "Measured"], strict=True):
        content.append(f'<text x="{x}" y="28" font-weight="bold">{label}</text>')
    for i, row in enumerate(rows):
        y = 58 + 26 * i
        for x, key in [(18, "from"), (226, "to")]:
            role = row[key]
            label = role.removeprefix("syntax.")
            content.append(f'<text x="{x}" y="{y}" fill="{roles[role]}">{label}</text>')
        content.append(f'<text x="446" y="{y}">{row["target"]}</text>')
        ink = roles["status.success"]
        content.append(f'<rect x="604" y="{y-16}" width="132" height="23" fill="{ink}" opacity=".13"/>')
        content.append(f'<text x="610" y="{y}" fill="{ink}">✓ {row["oklab_distance"]:.4f}</text>')
    return svg(752, 52 + len(rows) * 26, content, roles, "Headland · OKLab distances")


def review_exports(source, colors):
    roles, palette = colors["roles"], colors["palette"]
    matrix = validate_matrix(read(source / "semantic-matrix.toml"), roles, palette, "sage")
    rows = []
    for row in matrix["relations"]:
        if not all(row[k].startswith("syntax.") for k in ("from", "to")):
            continue
        lo, hi = row["minimum_oklab"], row["maximum_oklab"]
        row["target"] = "Same" if lo is None else f"≥ {lo:.3f}" if hi is None else f"{lo:.3f}–{hi:.3f}"
        rows.append(row)
    samples = json.loads((source / "syntax-samples.json").read_text())
    groups = {key: {lang: [list(tokens(line, roles)) for line in lines] for lang, lines in group.items()}
              for key, group in samples.items()}
    floors = {name: min(contrast(ink, roles[surface]) for role, ink in roles.items() if role.startswith("syntax."))
              for name, surface in zip(("Midnight", "Pine", "Spruce"), ("surface", "surface.raised", "surface.selected"))}
    review = dict(rows=rows, samples=groups,
                  contrast={name: f"{ratio:.2f}" for name, ratio in floors.items()})
    return {"syntax-review.json": json.dumps(review, ensure_ascii=False, indent=2) + "\n",
            "syntax-matrix.svg": heatmap(rows, roles),
            "syntax-retry.svg": specimens(groups["Retry policy"], roles),
            "syntax-delivery.svg": specimens(groups["Delivery"], roles)}

