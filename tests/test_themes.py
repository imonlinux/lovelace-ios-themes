# Regression tests for the generated themes/ios-themes.yaml.
# Run: python -m unittest discover -s tests
# These guard the generator output: theme count, mode declarations,
# semantic primary palette, state icon colors, and 2026.4 form variables.

import unittest
from pathlib import Path

import yaml

THEMES_FILE = Path(__file__).parent.parent / "themes" / "ios-themes.yaml"

PRIMARY_STEPS = ("05", "10", "20", "30", "40", "50", "60", "70", "80", "90", "95")

FORM_VARS = (
    "ha-color-form-background",
    "ha-color-form-background-hover",
    "ha-color-form-background-disabled",
    "ha-color-form-text",
    "ha-color-form-label",
    "ha-color-form-value",
    "ha-color-form-placeholder",
)


def theme_mode(name: str) -> str:
    """'ios-dark-mode-blue-red' -> 'dark' (name layout: ios-<mode>-mode-<color>)."""
    return name.split("-")[1]


class ThemeRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with THEMES_FILE.open() as f:
            cls.themes = yaml.safe_load(f)

    def test_28_themes_generated(self):
        self.assertEqual(len(self.themes), 28)

    def test_mode_declared_matches_name(self):
        for name, cfg in self.themes.items():
            with self.subTest(theme=name):
                modes = cfg.get("modes")
                self.assertIsInstance(modes, dict, "missing modes declaration")
                self.assertEqual(list(modes.keys()), [theme_mode(name)])

    def test_mode_declaration_is_empty_overlay(self):
        # Empty overlay: all real vars stay at top level, the declaration only
        # selects which HA base theme fills unoverridden semantic tokens.
        for name, cfg in self.themes.items():
            with self.subTest(theme=name):
                self.assertEqual(cfg["modes"][theme_mode(name)], {})

    def test_primary_palette_tokens_present(self):
        for name, cfg in self.themes.items():
            for step in PRIMARY_STEPS:
                with self.subTest(theme=name, token=step):
                    self.assertIn(f"ha-color-primary-{step}", cfg)

    def test_primary_palette_accent_matches_ios_orange(self):
        # 40 is the token semantic 'fill-primary-loud' and text-link build on.
        for name, cfg in self.themes.items():
            with self.subTest(theme=name):
                self.assertEqual(cfg["ha-color-primary-40"], "#ff9409")

    def test_state_icon_color_by_mode(self):
        for name, cfg in self.themes.items():
            with self.subTest(theme=name):
                expected = "#FFF" if theme_mode(name) == "dark" else "#333333"
                self.assertEqual(cfg["state-icon-color"], expected)

    def test_card_background_color_is_opaque(self):
        # HA's logbook sticky date header (2026.7+) paints itself with
        # --card-background-color and ghosts entries through translucent
        # values (issue #9); the token must stay opaque in both modes.
        for name, cfg in self.themes.items():
            with self.subTest(theme=name):
                expected = "#0a0a0a" if theme_mode(name) == "dark" else "#f5f5f5"
                self.assertEqual(cfg["card-background-color"], expected)

    def test_form_vars_present(self):
        for name, cfg in self.themes.items():
            for var in FORM_VARS:
                with self.subTest(theme=name, var=var):
                    self.assertIn(var, cfg)


if __name__ == "__main__":
    unittest.main()
