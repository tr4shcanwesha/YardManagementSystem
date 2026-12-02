import csv
import pickle
from collections import defaultdict
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
MODEL_DIR = PROJECT_ROOT / "models"

INTEGER_FIELDS = {
    "episode",
    "step",
    "queue_length",
    "wait_min",
    "expected_loading_min",
    "action_distance_m",
    "distance_to_dock_m",
    "queue_wait_min",
    "loading_duration_min",
    "slot_distance_to_dock_m",
    "total_dwell_min",
    "detention_threshold_min",
    "detention_min",
}
FLOAT_FIELDS = {
    "yard_congestion",
    "action_slot_congestion",
    "reward",
    "congestion_score",
}
BOOLEAN_FIELDS = {"done", "completed"}


def load_csv(filename: str) -> list[dict]:
    path = DATA_DIR / filename
    if not path.is_file():
        raise FileNotFoundError(f"Dataset not found: {path}")

    with path.open("r", encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))

    converted = []
    for line_number, row in enumerate(rows, start=2):
        try:
            converted.append({
                key: (
                    int(value)
                    if key in INTEGER_FIELDS
                    else float(value)
                    if key in FLOAT_FIELDS
                    else value.strip().lower() in {"true", "1", "yes"}
                    if key in BOOLEAN_FIELDS
                    else value
                )
                for key, value in row.items()
            })
        except (TypeError, ValueError) as error:
            raise ValueError(f"Invalid value in {path.name}, CSV line {line_number}: {error}") from error
    return converted


def split_by_episode(
    transitions: list[dict],
    train_fraction: float = 0.8,
) -> tuple[list[dict], list[dict]]:
    if not 0 < train_fraction < 1:
        raise ValueError("train_fraction must be between 0 and 1.")
    episodes = sorted({row["episode"] for row in transitions})
    if len(episodes) < 2:
        raise ValueError("At least two episodes are required for a train/validation split.")

    split_index = max(1, min(len(episodes) - 1, int(len(episodes) * train_fraction)))
    training_episodes = set(episodes[:split_index])
    train = [row for row in transitions if row["episode"] in training_episodes]
    validation = [row for row in transitions if row["episode"] not in training_episodes]
    return train, validation


def train_q_table(
    transitions: list[dict],
    state_field: str,
    action_field: str,
    epochs: int = 25,
    learning_rate: float = 0.1,
    discount_factor: float = 0.95,
) -> dict[str, dict[str, float]]:
    if epochs < 1:
        raise ValueError("epochs must be at least 1.")
    if not 0 < learning_rate <= 1:
        raise ValueError("learning_rate must be in (0, 1].")
    if not 0 <= discount_factor <= 1:
        raise ValueError("discount_factor must be in [0, 1].")

    q_table: dict[str, dict[str, float]] = defaultdict(dict)
    ordered = sorted(transitions, key=lambda row: (row["episode"], row["step"]))
    for _ in range(epochs):
        for row in ordered:
            state = str(row[state_field])
            action = str(row[action_field])
            next_state = str(row["next_state"])
            old_value = q_table[state].get(action, 0.0)
            future_value = max(q_table.get(next_state, {}).values(), default=0.0)
            target = row["reward"] + (
                0.0 if row["done"] else discount_factor * future_value
            )
            q_table[state][action] = old_value + learning_rate * (target - old_value)
    return {state: dict(actions) for state, actions in q_table.items()}


def save_model(path: Path, model: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    with temporary_path.open("wb") as target:
        pickle.dump(model, target, protocol=pickle.HIGHEST_PROTOCOL)
    temporary_path.replace(path)


def load_model(path: Path) -> dict:
    if not path.is_file():
        raise FileNotFoundError(f"Trained model not found: {path}")
    with path.open("rb") as source:
        model = pickle.load(source)
    if not isinstance(model, dict) or not isinstance(model.get("q_table"), dict):
        raise ValueError(f"Invalid Q-table model file: {path}")
    return model
