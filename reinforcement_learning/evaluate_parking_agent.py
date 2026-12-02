import json

from analytics.performance import evaluate_q_policy, summarize_rewards
from reinforcement_learning.prepare_data import (
    MODEL_DIR,
    load_csv,
    load_model,
    split_by_episode,
)
from reinforcement_learning.yard_environment import is_compatible


def evaluate_parking() -> dict:
    transitions = load_csv("parking_rl_experiences.csv")
    _, validation = split_by_episode(transitions)
    model = load_model(MODEL_DIR / "parking_q_table.pkl")
    slots = load_csv("parking_slots.csv")

    def feasible_slots(state: str) -> list[dict]:
        state_rows = [row for row in validation if row["state"] == state]
        vehicle_type = state_rows[0]["vehicle_type"]
        target_dock = state_rows[0]["target_dock"]
        return [
            slot for slot in slots
            if slot["status"] == "available"
            and slot["nearest_dock"] == target_dock
            and is_compatible(vehicle_type, slot["max_vehicle_type"])
        ]

    def learned_action(state: str, action_values: dict[str, float]) -> str:
        feasible = feasible_slots(state)
        choices = [slot["slot_id"] for slot in feasible if slot["slot_id"] in action_values]
        if not choices:
            return ""
        return max(choices, key=lambda action: (action_values[action], action))

    def nearest_slot_action(state: str, observed: dict[str, float], wait_by_pair: dict) -> str:
        feasible = feasible_slots(state)
        if not feasible:
            return ""
        nearest = min(
            feasible,
            key=lambda slot: (
                slot["distance_to_dock_m"],
                slot["congestion_score"],
                slot["slot_id"],
            ),
        )
        return nearest["slot_id"]

    comparison = evaluate_q_policy(
        validation,
        model["q_table"],
        state_field="state",
        action_field="action_slot_id",
        baseline_action=nearest_slot_action,
        policy_action=learned_action,
    )
    return {
        "holdout_logged_rewards": summarize_rewards(validation),
        "policy_vs_nearest_compatible_slot": comparison,
        "evaluation_note": (
            "Offline comparison uses logged holdout rewards only when both the selected "
            "and baseline actions have observed outcomes for the same abstract state. "
            "It is not a live-yard performance guarantee."
        ),
    }


if __name__ == "__main__":
    print(json.dumps(evaluate_parking(), indent=2))
