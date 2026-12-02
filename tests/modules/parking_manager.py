import logging
from pathlib import Path

from reinforcement_learning.prepare_data import MODEL_DIR, load_model
from reinforcement_learning.yard_environment import ParkingSlot, YardEnvironment


class ParkingManager:
    def __init__(self, environment: YardEnvironment, model_path: Path | None = None):
        self.environment = environment
        self.model_path = model_path or MODEL_DIR / "parking_q_table.pkl"
        if self.model_path.is_file():
            self.q_table = load_model(self.model_path)["q_table"]
        else:
            logging.getLogger(__name__).warning(
                "Parking Q-table not found at %s; using nearest-compatible-slot fallback.",
                self.model_path,
            )
            self.q_table = {}

    def choose_slot(self, state: str, vehicle_type: str, target_dock: str) -> ParkingSlot:
        available = self.environment.available_slots(vehicle_type, target_dock)
        if not available:
            raise ValueError(
                f"No available compatible slot for {vehicle_type!r} at {target_dock!r}."
            )

        action_values = self.q_table.get(state, {})
        learned_choices = [slot for slot in available if slot.slot_id in action_values]
        if learned_choices:
            return max(
                learned_choices,
                key=lambda slot: (action_values[slot.slot_id], slot.slot_id),
            )
        return min(
            available,
            key=lambda slot: (slot.distance_to_dock_m, slot.congestion_score, slot.slot_id),
        )

    def assign_slot(self, state: str, vehicle_type: str, target_dock: str) -> ParkingSlot:
        choice = self.choose_slot(state, vehicle_type, target_dock)
        return self.environment.reserve(choice.slot_id, vehicle_type, target_dock)
