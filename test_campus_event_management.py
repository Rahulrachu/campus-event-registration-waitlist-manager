import json
import tempfile
import unittest
from pathlib import Path

from campus_event_management import (
    cancel_participant,
    department_summary,
    empty_data,
    load_data,
    register_participant,
    save_data,
)


class CampusEventManagementTests(unittest.TestCase):
    def test_registration_and_duplicate_id_prevention(self):
        data = empty_data()
        self.assertEqual(
            register_participant(data, "S1", "Asha", "Science", "Tech"),
            "Registration successful.",
        )
        self.assertIn("already", register_participant(data, "S1", "Other", "Arts", "Music"))
        self.assertEqual(len(data["registered"]), 1)

    def test_capacity_is_per_event_and_waitlist_is_promoted(self):
        data = empty_data()
        for number in range(1, 4):
            self.assertEqual(
                register_participant(data, f"T{number}", f"Person {number}", "Engineering", "Tech"),
                "Registration successful.",
            )
        self.assertIn(
            "waitlist",
            register_participant(data, "T4", "Person 4", "Engineering", "Tech"),
        )
        # A separate event has its own capacity.
        self.assertEqual(
            register_participant(data, "M1", "Mina", "Arts", "Music"),
            "Registration successful.",
        )

        result = cancel_participant(data, "T2")
        self.assertIn("T4 was promoted", result)
        self.assertNotIn("T4", data["waitlist"])
        self.assertIn("T4", data["registered"])
        self.assertIn("M1", data["registered"])

    def test_cancelling_waitlisted_participant_does_not_promote(self):
        data = empty_data()
        for number in range(1, 5):
            register_participant(data, f"S{number}", f"Person {number}", "Science", "Talk")
        self.assertEqual(cancel_participant(data, "S4"), "Waitlist registration cancelled.")
        self.assertFalse(data["waitlist"])

    def test_department_summary_counts_confirmed_only(self):
        data = empty_data()
        register_participant(data, "A1", "Asha", "Science", "Talk")
        register_participant(data, "B1", "Ben", "Arts", "Talk")
        self.assertEqual(department_summary(data), {"Arts": 1, "Science": 1})

    def test_json_round_trip_and_legacy_reg_key(self):
        data = empty_data()
        register_participant(data, "A1", "Asha", "Science", "Talk")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "participants.json"
            save_data(data, path)
            self.assertEqual(load_data(path), data)
            path.write_text(json.dumps({"reg": data["registered"], "waitlist": {}}), encoding="utf-8")
            self.assertEqual(load_data(path)["registered"], data["registered"])


if __name__ == "__main__":
    unittest.main()
