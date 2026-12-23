# Sage Midnight

Sage Midnight is a dark color system for code, terminals, and long-form reading. It takes its five color families from an evening on the Northern California coast.

![The 32 Sage Midnight color swatches arranged in five families, in the order listed below.](design-system/generated/palette.svg)

## Palette

| Family | Colors | Typical use |
| --- | --- | --- |
| Redwood Shade | Midnight, Shadow, Pine, Fir, Spruce, Juniper, Laurel, Moss | Surfaces, selections, borders |
| Bay Fog | Flint, Smoke, Stone, Silver, Ash, Mist, Snow | Comments, annotations, reading text |
| Understory | Teal, Deep Teal, Sage, Lichen, Fern | Members, numbers, keywords, strings, success |
| Pacific Dusk | Cyan, Deep Cyan, Blue, Deep Blue, Periwinkle, Deep Periwinkle, Slate, Lavender | Calls, constants, types, modules, focus |
| Campfire | Amber, Copper, Rose, Blush | Warnings, attention, errors, search |

[Explore the swatches](https://lanej.io/sage-midnight/) · [Find a role](https://lanej.io/dotfiles/design-system/tokens/)

A swatch has a name. A role says where to use it. For example, **Deep Blue** is `#6FA3DC` and `syntax.constant` uses it. Use names when discussing color and roles when building an interface.

## How the colors work

The [preset](design-system/themes/sage.toml) defines 28 base colors. Redwood Shade and Bay Fog progress from dark to light. Four chromatic colors each have a Deep companion.

| Base | Deep companion | Role |
| --- | --- | --- |
| Teal | Deep Teal `#52B096` | `syntax.number` |
| Cyan | Deep Cyan `#44B9CC` | `syntax.function.imported` |
| Blue | Deep Blue `#6FA3DC` | `syntax.constant` |
| Periwinkle | Deep Periwinkle `#A4A5EB` | `syntax.variant` |

The [generator](scripts/theme_palette_variants.py) converts each base to OKLCH, subtracts 0.0589 from lightness, adds 0.0463 to chroma, and rotates hue by 5°. It raises lightness in 0.0005 steps when needed to fit sRGB and maintain at least 4.5∶1 contrast against Midnight, Pine, and Spruce. The [semantic matrix](design-system/semantic-matrix.toml) checks which roles should share a color and which must stay distinguishable.

## Use a release

Pin a [release](https://github.com/lanej/sage-midnight/releases) and consume the checked-in JSON. Applications can build and run offline. The first release is `v0.1.0`.

- [colors.json](design-system/generated/colors.json) contains the 32 swatches, ordered names, semantic roles, component styles, and a separate 16-slot ANSI mapping.
- [tokens.json](design-system/generated/tokens.json) contains presentation tokens and semantic states with their glyphs, ASCII fallbacks, emphasis, and color roles.

For example, read the color of a constant from the release checkout with `jq -r '.roles["syntax.constant"]' design-system/generated/colors.json`.

[Dotfiles](https://github.com/lanej/dotfiles) uses the compiler and definitions to build native themes. [Charmed](https://github.com/lanej/charmed) generates Go bindings. [lanej.io](https://github.com/lanej/lanej.github.com) generates CSS and the palette page. Each project owns its rendering and integration tests.

## Develop

Use Python 3.11 or later. The compiler uses only the standard library. Edit the TOML definitions or compiler here, then regenerate the exports and README palette preview and run the checks.

```sh
python3 scripts/build.py
python3 scripts/build.py --check
python3 -m unittest discover -s scripts
```

Commit generated files alongside their inputs. To publish, add release notes in `releases/vX.Y.Z.md` and use the commit subject `release: vX.Y.Z` on `main`. After the checks pass, GitHub Actions tags the verified commit and publishes both JSON exports. Then update the pinned version in each consumer. Keep source keys stable when changing a display name. Renaming a role or removing a key requires a consumer migration.

The initial definitions and compiler come from [lanej/dotfiles at f5341fa](https://github.com/lanej/dotfiles/tree/f5341fa29fd60c9af3d0b6e3128beee595cbb664/design-system).
