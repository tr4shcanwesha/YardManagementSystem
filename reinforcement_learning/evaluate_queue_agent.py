import json

from analytics.performance import evaluate_q_policy, summarize_rewards
from reinforcement_learning.prepare_data import (
    MODEL_DIR,
    load_csv,
    load_model,
    split_by_episode,
)


def evaluate_queue() -> dict:
    transitions = load_csv("queue_rl_experiences.csv")
    _, validation = split_by_episode(transitions)
    model = load_model(MODEL_DIR / "queue_q_table.pkl")

    def fifo_action(state: str, observed: dict[str, float], wait_by_pair: dict) -> str:
        return max(
            observed,
            key=lambda action: (wait_by_pair[(state, action)], action),
        )

    comparison = evaluate_q_policy(
        validation,
        model["q_table"],
        state_field="queue_state",
        action_field="action_vehicle_id",
        baseline_action=fifo_action,
    )
    return {
        "holdout_logged_rewards": summarize_rewards(validation),
        "policy_vs_fifo": comparison,
        "evaluation_note": (
            "This offline comparison uses logged outcomes for repeated abstract "
            "state/action pairs; it is not a live-yard performance guarantee."
        ),
    }


if __name__ == "__main__":
    print(json.dumps(evaluate_queue(), indent=2))
