import unittest
from unittest.mock import patch

from data import Vehicle
from database import _describe_api_error, _from_database_row, save_vehicle_entry
from postgrest.exceptions import APIError


class FakeInsertQuery:
    def __init__(self, table):
        self.table = table

    def execute(self):
        return None


class FakeTable:
    def __init__(self):
        self.inserted_row = None

    def insert(self, row):
        self.inserted_row = row
        return FakeInsertQuery(self)


class FakeClient:
    def __init__(self):
        self.vehicle_entries = FakeTable()

    def table(self, name):
        if name != "vehicle_entries":
            raise AssertionError(f"Unexpected table: {name}")
        return self.vehicle_entries


class VehicleDatabaseTests(unittest.TestCase):
    def setUp(self):
        self.vehicle: Vehicle = {
            "pass_id": "ABC123",
            "vehicle": "TS09 AB 4821",
            "carrier": "BlueDart Logistics",
            "goods": "Packaged electronics",
            "arrival": "08:00 AM",
            "entry_time": "2026-12-02T08:00:00",
            "exit_time": "",
            "status": "Waiting",
            "location": "queue",
            "slot": "",
            "dwell_minutes": 0,
            "turnaround_minutes": 0,
        }

    def test_saves_vehicle_entry_to_supabase_table(self):
        client = FakeClient()
        with patch("database._supabase_client", return_value=client):
            save_vehicle_entry(self.vehicle)

        row = client.vehicle_entries.inserted_row
        self.assertEqual(row["pass_id"], "ABC123")
        self.assertEqual(row["vehicle_number"], "TS09 AB 4821")
        self.assertEqual(row["goods"], "Packaged electronics")
        self.assertIsNone(row["exit_time"])

    def test_maps_saved_row_back_to_vehicle_record(self):
        vehicle = {
            "pass_id": "ABC123",
            "vehicle_number": "TS09 AB 4821",
            "carrier": "BlueDart Logistics",
            "goods": "Packaged electronics",
            "arrival_time": "2026-12-02T08:00:00+00:00",
            "exit_time": None,
            "status": "Waiting",
            "location": "queue",
            "parking_slot": None,
            "dwell_minutes": 0,
            "turnaround_minutes": 0,
        }

        restored = _from_database_row(vehicle)

        self.assertEqual(restored["pass_id"], "ABC123")
        self.assertEqual(restored["vehicle"], "TS09 AB 4821")
        self.assertEqual(restored["goods"], "Packaged electronics")
        self.assertEqual(restored["location"], "queue")

    def test_missing_table_error_explains_schema_setup(self):
        error = APIError({
            "code": "PGRST205",
            "message": "Could not find the table",
        })

        message = _describe_api_error("load vehicle entries", error)

        self.assertIn("public.vehicle_entries", message)
        self.assertIn("supabase_schema.sql", message)


if __name__ == "__main__":
    unittest.main()
