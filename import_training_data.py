import csv
import os
import sys
from pathlib import Path

from supabase import create_client
from dotenv import load_dotenv


ARCHIVE_DIR = Path(r"C:\Users\SANDEEP\Downloads\yardflow_training_data\yardflow_training_data")
BATCH_SIZE = 500


def env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"Missing {name}. Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY "
            "in the environment or in a local .env file."
        )
    return value


def read_csv(filename: str) -> list[dict]:
    with (ARCHIVE_DIR / filename).open("r", encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def integer(value: str) -> int:
    return int(value)


def number(value: str) -> float:
    return float(value)


def boolean(value: str) -> bool:
    return value.strip().lower() in {"1", "true", "t", "yes", "y"}


def transform(table: str, rows: list[dict]) -> list[dict]:
    integers = {
        "distance_to_dock_m",
        "queue_wait_min",
        "loading_duration_min",
        "slot_distance_to_dock_m",
        "total_dwell_min",
        "detention_threshold_min",
        "detention_min",
        "episode",
        "step",
        "queue_length",
        "wait_min",
        "expected_loading_min",
        "action_distance_m",
    }
    numbers = {
        "congestion_score",
        "yard_congestion",
        "action_slot_congestion",
        "reward",
    }
    booleans = {"completed", "done"}

    return [
        {
            key: (
                integer(value)
                if key in integers
                else number(value)
                if key in numbers
                else boolean(value)
                if key in booleans
                else value
            )
            for key, value in row.items()
        }
        for row in rows
    ]


def upsert(client, table: str, rows: list[dict], conflict_key: str) -> int:
    imported = 0
    for offset in range(0, len(rows), BATCH_SIZE):
        batch = transform(table, rows[offset:offset + BATCH_SIZE])
        client.table(table).upsert(
            batch,
            on_conflict=conflict_key,
            count="exact",
        ).execute()
        imported += len(batch)
        print(f"{table}: {imported}/{len(rows)}")
    return imported


def main() -> None:
    load_dotenv()
    if not ARCHIVE_DIR.exists():
        raise RuntimeError(f"Training data not found: {ARCHIVE_DIR}")

    client = create_client(env("SUPABASE_URL"), env("SUPABASE_SERVICE_ROLE_KEY"))

    jobs = [
        ("vehicles.csv", "vehicles", "vehicle_id"),
        ("parking_slots.csv", "parking_slots", "slot_id"),
        ("vehicle_visits.csv", "vehicle_visits", "visit_id"),
        ("parking_rl_experiences.csv", "parking_rl_experiences", "episode,step"),
        ("queue_rl_experiences.csv", "queue_rl_experiences", "episode,step"),
    ]

    total = 0
    for filename, table, conflict_key in jobs:
        rows = read_csv(filename)
        total += upsert(client, table, rows, conflict_key)

    print(f"Import complete: {total} records.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Import failed: {error}", file=sys.stderr)
        raise
