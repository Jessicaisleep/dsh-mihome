"""Consumable parsing must handle devices that report more than one consumable."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.service import MijiaService


class ConsumableTests(unittest.TestCase):
    def service(self, raw):
        svc = MijiaService.__new__(MijiaService)
        svc._api = SimpleNamespace(get_consumable_items=lambda: raw)
        return svc

    def test_multiple_details_on_one_device_are_each_listed(self):
        raw = [{
            "did": "123", "name": "Dishwasher", "model": "msj.dishwasher.v1",
            "is_ignore": False,
            "details": [
                {"description": "Rinse Aid", "value": "40", "type_name": "rinse",
                 "inadeq": '{"val":"10"}', "update_time": 100},
                {"description": "Salt", "value": "5", "type_name": "salt",
                 "inadeq": '{"val":"10"}', "update_time": 200},
            ],
        }]
        items = self.service(raw).consumable_items()
        self.assertEqual([item["description"] for item in items], ["Rinse Aid", "Salt"])
        self.assertEqual([item["value"] for item in items], [40.0, 5.0])
        self.assertEqual([item["low"] for item in items], [False, True])
        self.assertEqual([item["updated"] for item in items], [100, 200])
        self.assertEqual({item["did"] for item in items}, {"123"})

    def test_non_numeric_details_are_skipped_without_aborting_other_items(self):
        raw = [
            {"did": "dw", "name": "Dishwasher", "is_ignore": False,
             "details": [
                 {"description": "Rinse Aid", "value": "",
                  "inadeq": '{"val":"true","type":"boolean"}'},
                 {"description": "Salt", "value": "",
                  "inadeq": '{"val":"true","type":"boolean"}'},
             ]},
            {"did": "purifier", "name": "Purifier", "is_ignore": False,
             "details": {"description": "Filter", "value": "80", "inadeq": '{"val":"5"}'}},
        ]
        svc = self.service(raw)
        items = svc.consumable_items()
        self.assertEqual([(item["did"], item["description"]) for item in items],
                         [("purifier", "Filter")])
        self.assertEqual(svc.consumable_low_count(), (1, 0))

    def test_malformed_detail_entries_do_not_crash(self):
        raw = [{"did": "x", "details": [None, "bad", {"value": "5", "inadeq": "not-json"}]}]
        items = self.service(raw).consumable_items()
        self.assertEqual(len(items), 1)
        self.assertIsNone(items[0]["threshold"])
        self.assertFalse(items[0]["low"])


if __name__ == "__main__":
    unittest.main()
