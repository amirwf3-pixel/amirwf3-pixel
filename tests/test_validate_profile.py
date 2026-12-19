"""Unit tests for the profile validator."""

from pathlib import Path
import tempfile
import unittest

from scripts.validate_profile import validate_profile


class ValidateProfileTests(unittest.TestCase):
    def make_profile(self, root: Path) -> None:
        (root / "assets").mkdir()
        (root / "README.md").write_text(
            "[فارسی](README.fa.md)\n<img src=\"assets/header.svg\">\n",
            encoding="utf-8",
        )
        (root / "README.fa.md").write_text(
            "[English](README.md)\n<img src=\"assets/header-fa.svg\">\n",
            encoding="utf-8",
        )
        svg = '<svg xmlns="http://www.w3.org/2000/svg"></svg>'
        (root / "assets/header.svg").write_text(svg, encoding="utf-8")
        (root / "assets/header-fa.svg").write_text(svg, encoding="utf-8")

    def test_valid_bilingual_profile_passes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_profile(root)
            self.assertEqual(validate_profile(root), [])

    def test_missing_readme_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            errors = validate_profile(Path(directory))
            self.assertIn("missing README.md", errors)
            self.assertIn("missing README.fa.md", errors)

    def test_empty_readme_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_profile(root)
            (root / "README.md").write_text("  ", encoding="utf-8")
            self.assertTrue(any("README.md is empty" in error for error in validate_profile(root)))

    def test_missing_local_asset_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_profile(root)
            (root / "assets/header.svg").unlink()
            errors = validate_profile(root)
            self.assertTrue(any("missing or unsafe local path" in error for error in errors))
            self.assertTrue(any("assets/header.svg" in error for error in errors))

    def test_parent_directory_traversal_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_profile(root)
            (root / "README.md").write_text(
                "[outside](../outside.txt)\n[فارسی](README.fa.md)\n",
                encoding="utf-8",
            )
            errors = validate_profile(root)
            self.assertTrue(any("unsafe local path" in error for error in errors))

    def test_missing_language_navigation_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_profile(root)
            (root / "README.fa.md").write_text("متن فارسی", encoding="utf-8")
            errors = validate_profile(root)
            self.assertIn("Persian README is missing English navigation", errors)

    def test_invalid_svg_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_profile(root)
            (root / "assets/header-fa.svg").write_text("<svg>", encoding="utf-8")
            errors = validate_profile(root)
            self.assertTrue(any("not valid SVG/XML" in error for error in errors))

    def test_non_svg_xml_root_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_profile(root)
            (root / "assets/header.svg").write_text("<html />", encoding="utf-8")
            errors = validate_profile(root)
            self.assertIn("assets/header.svg does not have an SVG root element", errors)


if __name__ == "__main__":
    unittest.main()
