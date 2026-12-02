import logging
from pathlib import Path

from reinforcement_learning.prepare_data import MODEL_DIR, load_model


class QueueManager:
    def __init__(self, model_path: Path | None = None):
        self.model_path = model_path or MODEL_DIR / "queue_q_table.pkl"
        if self.model_path.is_file():
            self.q_table = load_model(self.model_path)["q_table"]
        else:
            logging.getLogger(__name__).warning(
                "Queue Q-table not found at %s; using FIFO fallback.",
                self.model_path,
            )
            self.q_table = {}

    def choose_vehicle(self, state: str, queue: list[dict]) -> dict:
        if not queue:
            raise ValueError("Cannot select a vehicle from an empty queue.")

        action_values = self.q_table.get(state, {})
        available = [vehicle for vehicle in queue if vehicle["vehicle_id"] in action_values]
        if available:
            return max(
                available,
                key=lambda vehicle: (
                    action_values[vehicle["vehicle_id"]],
                    vehicle["vehicle_id"],
                ),
            )
        return max(
            queue,
            key=lambda vehicle: (vehicle["wait_min"], vehicle["vehicle_id"]),
        )
