import importlib.util
import sys
import unittest
from pathlib import Path


module_path = Path(__file__).with_name("Map project.py")
spec = importlib.util.spec_from_file_location("map_project", module_path)
map_project = importlib.util.module_from_spec(spec)
assert spec.loader is not None
sys.modules[spec.name] = map_project
spec.loader.exec_module(map_project)


class ColorTests(unittest.TestCase):
    def test_common_branch_color(self):
        answers = iter(("pink", "black", "white"))
        branch_color, _, _ = map_project.choose_colors(lambda _prompt: next(answers))
        self.assertEqual(branch_color, "pink")

    def test_common_arrow_color(self):
        answers = iter(("black", "red", "white"))
        _, arrow_color, _ = map_project.choose_colors(lambda _prompt: next(answers))
        self.assertEqual(arrow_color, "red")

    def test_arrow_hexcode(self):
        answers = iter(("black", "#123456", "white"))
        _, arrow_color, _ = map_project.choose_colors(lambda _prompt: next(answers))
        self.assertEqual(arrow_color, "#123456")

    def test_box_hexcode(self):
        answers = iter(("black", "black", "#abcdef"))
        _, _, box_color = map_project.choose_colors(lambda _prompt: next(answers))
        self.assertEqual(box_color, "#abcdef")

    def test_branch_hexcode(self):
        answers = iter(("#112233", "black", "white"))
        branch_color, _, _ = map_project.choose_colors(lambda _prompt: next(answers))
        self.assertEqual(branch_color, "#112233")


if __name__ == "__main__":
    unittest.main()