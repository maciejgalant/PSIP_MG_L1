"""Regresje potrzebne do wydania: dane demo, SHP, logowanie i granice klas."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gui"))
import auth
from crs import PUWG1992
from layers import Feature, load_demo_layer, load_shapefile, new_point_layer, save_point_layer
from psip_common import iop_class


class ReleaseTests(unittest.TestCase):
    def test_demo_has_real_h3_and_normalized_values(self):
        layer = load_demo_layer()
        self.assertEqual(len(layer.features), 236)
        self.assertEqual(layer.meta["resolution"], 7)
        self.assertEqual(len({f.attrs["h3_id"] for f in layer.features}), 236)
        self.assertTrue(all(0 <= f.attrs["iop_norm"] <= 1 for f in layer.features))
        self.assertTrue(all(len(f.attrs["h3_id"]) == 15 for f in layer.features))
        self.assertEqual(sum(layer.legend()[i][3].endswith('(0)') for i in range(5)), 0)

    def test_demo_iop_can_be_recomputed_from_criteria(self):
        from psip_common import read_weights
        layer = load_demo_layer()
        weights = read_weights()
        sums = [sum(float(f.attrs.get(row["kryterium"] + "_norm", 0)) * float(row["waga"])
                    for row in weights) for f in layer.features]
        lo, hi = min(sums), max(sums)
        for feat, value in zip(layer.features, sums):
            self.assertAlmostEqual((value - lo) / (hi - lo), feat.attrs["iop_norm"], places=7)

    def test_county_is_transformed_to_map_crs(self):
        layer = load_shapefile(ROOT / "data" / "powiat.shp")
        self.assertGreater(len(layer.features), 0)
        self.assertTrue(100000 < layer.bbox[0] < layer.bbox[2] < 900000)
        self.assertTrue(100000 < layer.bbox[1] < layer.bbox[3] < 900000)

    def test_points_shapefile_roundtrip(self):
        layer = new_point_layer("Próba")
        layer.features.append(Feature(1, [[(500000.0, 470000.0)]], {"id": 1, "nazwa": "Łódź"}))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "punkty.shp"
            save_point_layer(layer, path)
            read = load_shapefile(path)
            self.assertEqual(read.features[0].attrs["nazwa"], "Łódź")
            self.assertAlmostEqual(read.features[0].geom[0][0][0], 500000, places=2)

    def test_crs_roundtrip(self):
        for lon, lat in [(19.0, 52.0), (19.36, 52.23), (14.5, 50.2), (23.5, 53.8)]:
            result = PUWG1992.inverse(*PUWG1992.forward(lon, lat))
            self.assertAlmostEqual(result[0], lon, places=7)
            self.assertAlmostEqual(result[1], lat, places=7)

    def test_iop_class_edges(self):
        self.assertEqual([iop_class(x) for x in [0, .199, .2, .4, .6, .8, 1]], [1, 1, 2, 3, 4, 5, 5])

    def test_user_roundtrip_and_duplicate(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(auth, 'USERS_FILE', Path(folder) / 'sub' / 'users.json'):
            auth.create_user('TestStudent', 'test-only-password')
            self.assertTrue(auth.verify('teststudent', 'test-only-password'))
            self.assertFalse(auth.verify('TestStudent', 'wrong'))
            self.assertNotIn('test-only-password', auth.USERS_FILE.read_text())
            with self.assertRaises(ValueError):
                auth.create_user('teststudent', 'another-password')


if __name__ == '__main__':
    unittest.main()
