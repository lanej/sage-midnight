import unittest

from build import SOURCE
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
        self.assertEqual([len(group) for group in names.values()], [8, 7, 5, 8, 4])
        slots = [key for group in names.values() for key in group]
        self.assertCountEqual(slots, self.colors["palette"])
        self.assertEqual(len(set(self.colors["palette"].values())), 32)
        self.assertEqual(len(self.theme["palette"]), 28)
        self.assertEqual(len(self.colors["ansi"]), 16)
        self.assertEqual(self.colors["ansi"][0], "#17231E")
        self.assertEqual(self.colors["ansi"][15], "#EEF1EE")

    def test_deep_pairs_have_distinct_roles_and_contrast(self):
        palette = self.colors["palette"]
        roles = self.colors["roles"]
        for base, role, expected in [
            ("teal", "syntax.number", "#52B096"),
            ("cyan", "syntax.function.imported", "#44B9CC"),
            ("blue", "syntax.constant", "#6FA3DC"),
            ("periwinkle", "syntax.variant", "#A4A5EB"),
        ]:
            with self.subTest(role=role):
                self.assertEqual(roles[role], expected)
                self.assertEqual(palette[base + ".variant"], expected)
                self.assertNotEqual(palette[base], expected)
                for bg in ("surface", "surface.raised", "surface.selected"):
                    self.assertGreaterEqual(contrast(expected, roles[bg]), 4.5)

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
