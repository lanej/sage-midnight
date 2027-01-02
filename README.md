<a href="https://lanej.io/headland/">
  <picture>
    <source media="(max-width: 580px)" srcset="brand/headland/artwork/readme-mobile.webp">
    <img src="brand/headland/artwork/readme-banner.webp" alt="Headland — a lighthouse on the Northern California coast at dusk">
  </picture>
</a>

**Headland** (formerly Sage Midnight) — natural color, deliberate contrast. A dark color system for code, terminals, interfaces, and long-form reading. Its 37 colors take their names from the Northern California coast.

<picture>
  <source media="(max-width: 580px)" srcset="design-system/generated/palette-mobile.svg">
  <img src="design-system/generated/palette.svg" width="800" alt="All 37 Headland colors with names and hex values, grouped into Redwood Shade, Bay Fog, Understory, Pacific Dusk, and Campfire.">
</picture>

[Explore the swatches](https://lanej.io/headland/) · [Find a role](https://lanej.io/dotfiles/design-system/tokens/) · [Brand kit](brand/)

A swatch has a name. A role says where to use it. For example, **Cool Violet** is `#A491C8` and `syntax.constant` uses it. Use names when discussing color and roles when building an interface.

## How the colors work

The [preset](design-system/themes/sage.toml) defines 31 base colors. Redwood Shade and Bay Fog progress from dark to light. Six chromatic colors each have a Deep companion.

| Base | Deep companion | Role |
| --- | --- | --- |
| Teal | Deep Teal `#52B096` | `syntax.number` |
| Green | Deep Green `#14B05C` | `syntax.function.imported` |
| Cyan | Deep Cyan `#44B9CC` | Available to adapters |
| Blue | Deep Blue `#6FA3DC` | Available to adapters |
| Periwinkle | Deep Periwinkle `#A4A5EB` | `syntax.primitive` |
| Lichen | Deep Lichen `#97BF64` | `syntax.string` |

The [generator](scripts/theme_palette_variants.py) converts each base to OKLCH, subtracts 0.0589 from lightness, adds 0.0463 to chroma, and rotates hue by 5°. It raises lightness in 0.0005 steps when needed to fit sRGB and maintain at least 4.5∶1 contrast against Midnight, Pine, and Spruce. The [semantic matrix](design-system/semantic-matrix.toml) checks which roles should share a color and which must stay distinguishable.

## Reading code

Follow a field from its definition through an initializer to a read. All three use Cyan. Green identifies function definitions, local calls and methods. Deep Green marks imported calls. Cool Violet marks constants. Parameters stay Ash from binding to use, while locals use Mist. Named types use Periwinkle and primitives use Deep Periwinkle. Lavender identifies a particular enum variant or Boolean value. Spelling carries the difference between true and false. Rust lifetimes use italic Slate.

![Matched Rust, Go and TypeScript retry policies on Midnight](design-system/generated/syntax-retry.svg)

[Compare the delivery handlers](design-system/generated/syntax-delivery.svg) · [Inspect the measured relationships](design-system/generated/syntax-matrix.svg) · [Explore the code gallery](https://lanej.io/headland/code/)

Blue marks a branch, Copper a return, and Blush a panic, throw or raise. Deep Lichen keeps strings apart from Amber interpolation boundaries. These annotated specimens show the intended roles. An editor needs the corresponding parser or language server captures to distinguish a parameter from a local, or an imported call from a local one.

### What would disprove a choice?

The [matrix](design-system/semantic-matrix.toml) specifies an exact match, a bounded interval for related roles, or a minimum separation. Compare Euclidean distances in OKLab before rounding. Bounds are inclusive. For example, a named type and variant must be 0.020–0.060 apart, a primitive and a Boolean 0.000–0.080 apart, and each Boolean at least 0.060 from both branches and strings. These are Headland design targets. They do not guarantee that every reader can distinguish two colors.

Flint comments must stay at least 0.100 from fields, parameters, locals, constants and both kinds of calls. Cyan measures 0.1100. Local and imported calls must stay 0.030–0.080 apart and share a generated family.

The [matrix graphic](design-system/generated/syntax-matrix.svg) shows each target alongside its measured distance. Every syntax foreground must reach 4.5∶1 relative luminance contrast on each of Midnight, Pine and Spruce. The build also rejects undeclared shared syntax colors, broken companion lineage, and assignments that disagree with their named slots.

Run `python3 scripts/build.py --check` and `python3 -m unittest discover -s scripts` with Python 3.11 or later. Edit the [annotated samples](design-system/syntax-samples.json) and the role definitions, then regenerate with `python3 scripts/build.py`. The [review data](design-system/generated/syntax-review.json) feeds both the website and the visual comparison.

## Use a release

The rebrand preserves the palette values, semantic roles, `--sage-*` CSS variables, `data-sage-midnight` attribute, existing artifact names, native identifiers, and historical release tags. The new release also provides `headland.css` and `headland-native.zip` aliases.

Pin a [release](https://github.com/lanej/headland/releases) and consume its generated files. Applications can build and run offline.

- [sage-midnight.css](design-system/generated/sage-midnight.css) exposes CSS variables for every swatch, semantic role and ANSI slot. An opt-in HTML theme supplies basic surface, text, link, selection and focus styles.
- [colors.toml](design-system/generated/colors.toml) and [colors.json](design-system/generated/colors.json) contain the same resolved palette, ordered names, semantic roles, component styles and ANSI mapping.
- [tokens.json](design-system/generated/tokens.json) contains presentation tokens and semantic states with their glyphs, ASCII fallbacks, emphasis and color roles.
- [Native themes](design-system/generated/native) include Kitty, Vim, Neovim, iTerm2, Zellij, Atuin, btop, eza, fzf, Skim, Glow, Delta, bat, Pi, Lumis, Mermaid, Chrome, Claude Code and Codex CLI. Download the native ZIP from the release or copy individual files. See [native usage](docs/native.md).

### Neovim

Install this repository with your plugin manager (for example, lazy.nvim):

```lua
{
  "lanej/headland",
  lazy = false,
  priority = 1000,
  config = function()
    vim.opt.termguicolors = true
    vim.cmd.colorscheme("headland")
  end,
}
```

Pin v0.3.0 or a later release to use the Headland name. The legacy `sage-midnight` colorscheme remains supported. The colorscheme
uses the generated Neovim artifact; no dotfiles installation or build is required.
It preserves a transparent normal background: use Midnight (`#0D1513`) in your
terminal for the intended appearance. See [native usage](docs/native.md#neovim)
for a standalone installation.

### HTML

Save the released stylesheet alongside your page. Use the optional `data-sage-midnight` attribute for base colors, or import the variables and retain your own presentation.

```html
<link rel="stylesheet" href="sage-midnight.css">
<main data-sage-midnight>
  <p style="color: var(--sage-role-text-strong)">Headland</p>
  <code style="color: var(--sage-role-syntax-constant)">42</code>
</main>
```

Use `--sage-color-deep-blue` to address the named swatch, `--sage-palette-blue-variant` for its stable source key, and `--sage-role-syntax-constant` for its semantic use.

### TOML

```toml
[roles]
"syntax.constant" = "#6FA3DC"
```

The generated TOML preserves literal dotted role keys. For example, parse with Python's `tomllib` and access `data["roles"]["syntax.constant"]`.

[Dotfiles](https://github.com/lanej/dotfiles) pins the native artifact compatibility profile and retains installation and personal configuration. [Charmed](https://github.com/lanej/charmed) generates Go bindings. [lanej.io](https://github.com/lanej/lanej.github.com) consumes the CSS and palette metadata. Each project owns its integration tests.

## Develop

Use Python 3.11 or later. The compiler uses only the standard library. Edit the TOML definitions or compiler here, then regenerate the exports and README palette gallery and run the checks.

```sh
python3 scripts/build.py
python3 scripts/build.py --check
python3 -m unittest discover -s scripts
```

Commit generated files alongside their inputs. To publish, add release notes in `releases/vX.Y.Z.md` and use the commit subject `release: vX.Y.Z` on `main`. After the checks pass, GitHub Actions tags the verified commit and publishes the JSON, TOML, CSS, palette graphic and native ZIP. Then update the pinned version in each consumer. Keep source keys stable when changing a display name. Renaming a role or removing a key requires a consumer migration.

The initial definitions and compiler come from [lanej/dotfiles at f5341fa](https://github.com/lanej/dotfiles/tree/f5341fa29fd60c9af3d0b6e3128beee595cbb664/design-system).
