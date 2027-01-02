import json
import plistlib
import re
import tomllib
import unittest
import xml.etree.ElementTree as ET

from build import SOURCE, exports, palette_preview
from sage_core import compile_system, read, resolve
from theme_palette_variants import contrast, expand_palette_variants, palette_names
from theme_semantic_matrix import validate_matrix


class SageMidnightTests(unittest.TestCase):
    def setUp(self):
        self.theme = read(SOURCE / "themes/sage.toml")
        self.system = compile_system(SOURCE, "sage")
        self.colors = self.system.colors

    def test_every_color_has_one_name(self):
        names = self.colors["palette_names"]
        self.assertEqual(list(names), ["Redwood Shade", "Bay Fog", "Understory", "Pacific Dusk", "Campfire"])
        self.assertEqual([len(group) for group in names.values()], [8, 7, 8, 10, 4])
        slots = [key for group in names.values() for key in group]
        self.assertCountEqual(slots, self.colors["palette"])
        self.assertEqual(len(set(self.colors["palette"].values())), 37)
        self.assertEqual(len(self.theme["palette"]), 31)
        self.assertEqual(len(self.colors["ansi"]), 16)
        self.assertEqual(self.colors["ansi"][0], "#17231E")
        self.assertEqual(self.colors["ansi"][15], "#EEF1EE")

    def test_readme_preview_preserves_family_order_and_swatches(self):
        ns = {"svg": "http://www.w3.org/2000/svg"}
        glyphs = read(SOURCE / "palette-glyphs.toml")
        svg = ET.fromstring(palette_preview(self.colors, glyphs))
        groups = svg.findall("./svg:g/svg:g", ns)
        self.assertEqual([g.find("svg:text", ns).text for g in groups],
                         list(self.colors["palette_names"]))
        for group, (family, names) in zip(groups, self.colors["palette_names"].items()):
            mark = glyphs[family]
            ink = self.colors["palette"][mark["ink"]]
            icon = group.find("svg:svg", ns)
            self.assertEqual(icon.attrib["stroke"], ink)
            self.assertEqual(icon.find("svg:path", ns).attrib["d"], mark["path"])
            self.assertEqual(group.find("svg:text", ns).attrib["fill"], ink)
            self.assertEqual(group.findall("svg:text", ns)[1].text, mark["usage"])
            cards = group.findall("svg:g", ns)
            self.assertEqual(len(cards), len(names))
            for card, (key, name) in zip(cards, names.items()):
                color = self.colors["palette"][key]
                swatch = card.find("svg:rect", ns)
                self.assertEqual(swatch.attrib["fill"], color)
                self.assertEqual(swatch.find("svg:title", ns).text, f"{name} {color}")
                self.assertEqual([label.text for label in card.findall("svg:text", ns)], [name, color])

    def test_mobile_gallery_and_brand_glyphs_match_the_palette(self):
        ns = {"svg": "http://www.w3.org/2000/svg"}
        glyphs = read(SOURCE / "palette-glyphs.toml")
        gallery = ET.fromstring(exports(SOURCE)["palette-mobile.svg"])
        groups = gallery.findall("svg:g", ns)
        for group, (family, names) in zip(groups, self.colors["palette_names"].items(), strict=True):
            mark = glyphs[family]
            self.assertEqual(group.attrib["aria-label"], family)
            slug = family.lower().replace(" ", "-")
            icon = ET.parse(SOURCE.parent / "brand/families" / f"{slug}.svg").getroot()
            for symbol in (icon, group.find("svg:svg", ns)):
                self.assertEqual(symbol.attrib["stroke"], self.colors["palette"][mark["ink"]])
                self.assertEqual(symbol.find("svg:path", ns).attrib["d"], mark["path"])
            for card, (key, name) in zip(group.findall("svg:g", ns), names.items(), strict=True):
                color = self.colors["palette"][key]
                self.assertEqual(card.find("svg:rect", ns).attrib["fill"], color)
                self.assertEqual([label.text for label in card.findall("svg:text", ns)], [name, color])

    def test_portable_formats_agree_with_resolved_json(self):
        files = exports(SOURCE)
        self.assertEqual(tomllib.loads(files["colors.toml"]), json.loads(files["colors.json"]))
        properties = dict(re.findall(r"^  (--sage-[a-z0-9-]+): (.+);$", files["sage-midnight.css"], re.M))
        for key, value in self.colors["roles"].items():
            self.assertEqual(properties["--sage-role-" + key.replace(".", "-").replace("_", "-")], value)
        for names in self.colors["palette_names"].values():
            for key, name in names.items():
                alias = properties["--sage-color-" + name.lower().replace(" ", "-")]
                self.assertEqual(properties[alias.removeprefix("var(").removesuffix(")")],
                                 self.colors["palette"][key])

    def test_native_artifacts_use_same_palette_and_compatible_names(self):
        files = exports(SOURCE)
        for path, name in (("native/", "sage-midnight"), ("compat/dotfiles/", "dotfiles")):
            kitty = dict(line.split(maxsplit=1) for line in files[path + "kitty.conf"].splitlines()
                         if line and not line.startswith("#"))
            self.assertEqual(kitty["background"], self.colors["roles"]["surface"])
            self.assertEqual([kitty[f"color{i}"] for i in range(16)], self.colors["ansi"])
            self.assertEqual(tomllib.loads(files[path + "atuin.toml"])["theme"]["name"], name)
            self.assertEqual(json.loads(files[path + "pi.json"])["name"], name)
            self.assertIn(f"    {name} {{", files[path + "zellij.kdl"])
            self.assertEqual(json.loads(files[path + "terminal-ui.json"])["roles"], self.colors["roles"])
        self.assertIn("vim.g.colors_name", files["native/colors/sage-midnight.lua"])

    def test_vim_colorscheme_uses_resolved_roles_without_neovim_groups(self):
        files = exports(SOURCE)
        vim, roles = files["native/colors/sage-midnight.vim"], self.colors["roles"]
        self.assertIn("let g:colors_name = 'sage-midnight'", vim)
        self.assertIn("let g:terminal_ansi_colors = [" + ", ".join(f"'{c}'" for c in self.colors["ansi"]) + "]", vim)
        # GUI Vim paints its own background unless Normal sets one; terminals keep theirs.
        self.assertIn(f"highlight Normal guifg={roles['text']} ctermfg=253 guibg={roles['surface']} ctermbg=NONE", vim)
        # A link to a Neovim-only capture is replaced by that capture's style.
        self.assertIn(f"highlight markdownH1 guifg={roles['heading']}", vim)
        self.assertNotRegex(vim, r"@|Dotfiles|Diagnostic|GitSigns|highlight! link \w+ @")
        for index in re.findall(r"cterm[fb]g=(\d+)", vim):
            self.assertTrue(16 <= int(index) <= 255)
        self.assertNotIn("compat/dotfiles/colors/sage-midnight.vim", files)

    def test_itermcolors_matches_the_terminal_palette(self):
        files = exports(SOURCE)
        preset, roles = plistlib.loads(files["native/sage-midnight.itermcolors"].encode()), self.colors["roles"]

        def hex_color(key):
            parts = (preset[key][f"{channel} Component"] for channel in ("Red", "Green", "Blue"))
            return "#%02X%02X%02X" % tuple(round(part * 255) for part in parts)

        self.assertEqual([hex_color(f"Ansi {i} Color") for i in range(16)], self.colors["ansi"])
        for key, role in {"Background Color": "surface", "Foreground Color": "text", "Cursor Color": "accent",
                          "Selection Color": "selection.solid.bg", "Selected Text Color": "selection.solid.fg"}.items():
            self.assertEqual(hex_color(key), roles[role])
        self.assertTrue(all(color["Color Space"] == "sRGB" and color["Alpha Component"] == 1.0
                            for color in preset.values()))
        self.assertNotIn("compat/dotfiles/sage-midnight.itermcolors", files)

    def test_deep_pairs_have_distinct_roles_and_contrast(self):
        palette = self.colors["palette"]
        roles = self.colors["roles"]
        for base, role, expected in [
            ("teal", "syntax.number", "#52B096"),
            ("green", "syntax.function.imported", "#14B05C"),
            ("lichen", "syntax.string", "#97BF64"),
            ("periwinkle", "syntax.primitive", "#A4A5EB"),
        ]:
            with self.subTest(role=role):
                self.assertEqual(roles[role], expected)
                self.assertEqual(palette[base + ".variant"], expected)
                self.assertNotEqual(palette[base], expected)
                for bg in ("surface", "surface.raised", "surface.selected"):
                    self.assertGreaterEqual(contrast(expected, roles[bg]), 4.5)

    def test_field_and_call_palette(self):
        roles = self.colors["roles"]
        for role, ink in {"member": "#8CC5CC", "variable.reference": "#8CC5CC",
                          "function": "#6AB774", "annotation": "#6AB774",
                          "constant": "#A491C8", "comment": "#909F95"}.items():
            self.assertEqual(roles["syntax." + role], ink)
        for key, ink in {"blue.variant": "#6FA3DC", "cyan.variant": "#44B9CC"}.items():
            self.assertEqual(self.colors["palette"][key], ink)
        matrix = read(SOURCE / "semantic-matrix.toml")
        for role in ("member", "parameter", "variable", "constant", "function", "function.imported"):
            row = next(r for r in matrix["relations"] if r["from"] == "syntax.comment"
                       and r["to"] == "syntax." + role)
            self.assertEqual(row["minimum_oklab"], .10)
        stone = roles | {"syntax.member": "#A3B1A7", "syntax.variable.reference": "#A3B1A7"}
        with self.assertRaisesRegex(ValueError, "comment-vs-member .*below"):
            validate_matrix(matrix, stone, self.colors["palette"], "sage")

    def test_ascii_retains_state_meaning(self):
        ascii_system = compile_system(SOURCE, "sage", "ascii")
        self.assertEqual(self.colors["roles"], ascii_system.colors["roles"])
        self.assertEqual(len(self.system.states), 39)
        for key, state in self.system.states.items():
            self.assertEqual(self.colors["roles"][state["color_role"].removeprefix("@")], state["fg"])
            self.assertEqual(ascii_system.states[key], {**state, "symbol": state["ascii"]})

    def test_reject_missing_or_ambiguous_names(self):
        names = self.theme["palette_names"]["Bay Fog"]
        names["snow"] = "Mist"
        with self.assertRaises(ValueError):
            palette_names(self.theme, self.colors["palette"])
        del names["snow"]
        with self.assertRaises(ValueError):
            palette_names(self.theme, self.colors["palette"])

    def test_reject_unreachable_contrast_and_cyclic_roles(self):
        self.theme["palette_variants"]["minimum_text_contrast"] = 21
        with self.assertRaises(ValueError):
            expand_palette_variants(self.theme)
        with self.assertRaisesRegex(ValueError, "cyclic role"):
            resolve({"palette": {"base": "#000000"}, "roles": {"a": "@b", "b": "@a"}})

    def test_matrix_rejects_collapsed_semantics(self):
        roles = self.colors["roles"].copy()
        roles["syntax.function.imported"] = roles["syntax.function"]
        with self.assertRaises(ValueError):
            validate_matrix(read(SOURCE / "semantic-matrix.toml"), roles, self.colors["palette"], "sage")

    def test_review_bounds_and_aliases_fail_independently(self):
        roles, palette = self.colors["roles"], self.colors["palette"]
        for name, key, value, error in [
            ("type-to-variant", "maximum_oklab", .025, "above"),
            ("type-to-variant", "minimum_oklab", .05, "below"),
            ("type-to-variant", "maximum_oklab", .01, "invalid upper bound"),
            ("true-vs-false", "maximum_oklab", .08, "alias"),
        ]:
            matrix = read(SOURCE / "semantic-matrix.toml")
            row = next(row for row in matrix["relations"] if row["id"] == name)
            row[key] = value
            with self.subTest(name=name, key=key), self.assertRaisesRegex(ValueError, error):
                validate_matrix(matrix, roles, palette, "sage")

    def test_discrete_values_and_published_measurements(self):
        roles = self.colors["roles"]
        for name in ("variant", "boolean.true", "boolean.false"):
            self.assertEqual(roles["syntax." + name], self.colors["palette"]["lavender"])
        review = json.loads(exports(SOURCE)["syntax-review.json"])
        self.assertEqual(len(review["rows"]), 51)
        self.assertTrue(all(row["supported"] for row in review["rows"]))
        self.assertNotIn("labels", review)
        self.assertFalse(any("scores" in row for row in review["rows"]))
