import unittest
from datetime import datetime, timedelta

from data import Vehicle
from vehicle_pass import (
    build_vehicle_pass,
    generate_printable_vehicle_pass,
    generate_vehicle_pass_qr,
)


class VehiclePassTests(unittest.TestCase):
    def setUp(self):
        self.entry_time = datetime(2026, 12, 2, 8, 0)
        self.vehicle: Vehicle = {
            "pass_id": "ABC123",
            "vehicle": "TS09 AB 4821",
            "carrier": "BlueDart Logistics",
            "goods": "Packaged electronics",
            "arrival": "08:00 AM",
            "entry_time": self.entry_time.isoformat(),
            "exit_time": "",
            "status": "Waiting",
            "location": "queue",
            "slot": "",
            "dwell_minutes": 0,
            "turnaround_minutes": 0,
        }

    def test_pass_contains_visit_details_and_queue_analysis(self):
        pass_data = build_vehicle_pass(
            self.vehicle,
            as_of=self.entry_time + timedelta(minutes=45),
        )

        self.assertEqual(pass_data["vehicle_number"], "TS09 AB 4821")
        self.assertEqual(pass_data["carrier"], "BlueDart Logistics")
        self.assertEqual(pass_data["goods"], "Packaged electronics")
        self.assertEqual(pass_data["arrival_time"], self.entry_time.isoformat())
        self.assertEqual(pass_data["analysis"]["dwell_minutes"], 45)
        self.assertEqual(pass_data["analysis"]["assessment"], "Long queue wait")

    def test_yard_analysis_matches_detention_thresholds(self):
        self.vehicle["location"] = "yard"
        self.vehicle["status"] = "Inside"
        self.vehicle["slot"] = "A01"

        approaching = build_vehicle_pass(
            self.vehicle,
            as_of=self.entry_time + timedelta(minutes=150),
        )
        overdue = build_vehicle_pass(
            self.vehicle,
            as_of=self.entry_time + timedelta(minutes=181),
        )

        self.assertEqual(approaching["analysis"]["assessment"], "Detention risk")
        self.assertEqual(approaching["parking_slot"], "A01")
        self.assertEqual(overdue["analysis"]["assessment"], "Overdue")

    def test_qr_pass_is_a_png_image(self):
        pass_data = build_vehicle_pass(self.vehicle, as_of=self.entry_time)

        qr_image = generate_vehicle_pass_qr(pass_data)

        self.assertTrue(qr_image.startswith(b"\x89PNG\r\n\x1a\n"))

    def test_printable_pass_embeds_qr_and_escapes_vehicle_data(self):
        self.vehicle["goods"] = "Freight <&>"
        pass_data = build_vehicle_pass(self.vehicle, as_of=self.entry_time)
        qr_image = generate_vehicle_pass_qr(pass_data)

        printable_pass = generate_printable_vehicle_pass(pass_data, qr_image)

        self.assertIn("data:image/png;base64,", printable_pass)
        self.assertIn("Freight &lt;&amp;&gt;", printable_pass)


if __name__ == "__main__":
    unittest.main()
