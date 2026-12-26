# Headland — brand kit
**Natural color. Deliberate contrast.**

Headland is a dark color system for code, terminals, interfaces, and long-form reading, inspired by the Northern California coast. The name describes the landscape rather than one color. The system preserves the existing Sage Midnight foundation and semantic definitions.

## Identity
- **Primary mark (Coastal Dusk):** the lighthouse, bluff, Pacific, and dusk sky use the existing colors from all five palette families. Use at 32 px and larger, preferably at 48 px or larger when space permits.
- **Compact mark:** the simplified, pixel-oriented icon is purpose-built for 16–24 px. Do not use the full-color primary artwork at those sizes.
- **Beacon:** the open seven-color silhouette is useful when a solid tile is not desirable.
- **Single ink:** use Snow on dark surfaces, Midnight on light surfaces, or the `currentColor` SVG for inherited text colors. The monochrome mark is the open Beacon silhouette.
- **Wordmark:** Headland, in outlined DM Sans Bold. The marks and wordmarks require no font installation. Use the horizontal lockup when width permits; otherwise use the mark alone.

## Usage
Use Midnight (#0D1513) as the default brand background; Snow (#EEF1EE) for wordmark and strong text. Leave approximately one quarter of the mark width as clear space around standalone marks and lockups. Use the dark lockup on dark surfaces and the light lockup on light surfaces. Avoid stretching, recoloring the landscape, adding shadows or outlines, or compressing the mark into a narrow column. Retain the original landscape proportions when displaying it in full; the mobile banner is a deliberate centered crop.

## Palette and accessibility
The 32 original Sage Midnight swatches and the five existing families are retained. Use named swatches when discussing color and semantic roles when building interfaces. The existing 4.5:1 contrast checks apply to intended syntax roles against the tested backgrounds; do not assume every brand color pair satisfies 4.5:1. The brand mark is illustrative, not a semantic role mapping. Keep the current generated palette and role identifiers stable until a coordinated consumer migration. The supplemental Headland CSS exposes named swatches only.

## Assets
| Path | Contents |
| --- | --- |
| `marks/` | Primary, compact, open Beacon, Snow, Midnight, currentColor, outlined wordmarks and horizontal lockups |
| `icons/` | PNG icons (16–512 px), multi-size favicon ICO, favicon SVG, apple-touch icon |
| `artwork/` | Original landscape, wide and mobile README banners, social preview; PNG/WebP plus standalone SVG banner sources |
| `families/` | Five existing palette-family glyphs |
| `palette/` | Exact current source colors.json with existing role keys, grouped swatches, and supplemental CSS |
| `Headland-Brand-Sheet.svg/png` | Visual identity reference |
| `licenses/` | DM Sans license |

## Source and migration
- Original source: [lanej/sage-midnight](https://github.com/lanej/sage-midnight), `design-system/generated/colors.json` (blob SHA `619a7d4147530edd6a4ecba2b1569a2c2bab0637`).
- The original AI-generated Northern California artwork is preserved as `artwork/northern-coast.webp` from the existing project.
- This kit defines the new visual identity; no repository rename, release, CSS/native theme API change, redirect, or consumer update has been performed. The existing `sage` keys in colors.json are intentionally unchanged. Check name availability before public launch.
