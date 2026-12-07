import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import generate_josm_test_data as fixtures


class JosmTestDataTests(unittest.TestCase):
    def test_preset_cases_keep_fixed_tags_and_exercise_options_individually(self):
        source = """<presets xmlns="http://josm.openstreetmap.de/tagging-preset-1.0">
          <item name="Example" type="node,closedway">
            <key key="amenity" value="bench" />
            <combo key="material" values="wood,metal">
              <list_entry value="wood" />
            </combo>
            <check key="covered" />
            <check key="backrest" disable_off="true" />
            <text key="height" />
          </item>
        </presets>"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "preset.xml"
            path.write_text(source, encoding="utf-8")
            cases = fixtures.preset_cases(path)

        for geometry in ("node", "closedway"):
            self.assertCountEqual(
                [case.tags for case in cases if case.geometry == geometry],
                [
                    {"amenity": "bench"},
                    {"amenity": "bench", "material": "wood"},
                    {"amenity": "bench", "material": "metal"},
                    {"amenity": "bench", "covered": "yes"},
                    {"amenity": "bench", "covered": "no"},
                    {"amenity": "bench", "backrest": "yes"},
                    {"amenity": "bench", "height": "12"},
                ],
            )

    def test_dataset_is_deterministic_upload_blocked_and_self_contained(self):
        tree, totals = fixtures.generate()
        root = tree.getroot()
        second, _ = fixtures.generate()
        self.assertEqual(ET.tostring(root), ET.tostring(second.getroot()))
        self.assertEqual((root.get("upload"), root.get("download")), ("never", "never"))
        labels = [tag.attrib["v"] for tag in root.findall(f"*/tag[@k='{fixtures.CASE_KEY}']")]
        self.assertEqual(len(labels), len(set(labels)))
        self.assertEqual(Counter(label.split(" / ", 1)[0] for label in labels), totals)

        objects = {(element.tag, element.attrib["id"]) for element in root}
        self.assertEqual(len(objects), len(root))
        self.assertTrue(all(int(id_) < 0 for _, id_ in objects))
        for ref in root.findall("way/nd"):
            self.assertIn(("node", ref.attrib["ref"]), objects)
        for ref in root.findall("relation/member"):
            self.assertIn((ref.attrib["type"], ref.attrib["ref"]), objects)
