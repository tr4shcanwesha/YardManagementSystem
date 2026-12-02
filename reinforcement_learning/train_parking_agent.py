import argparse
from datetime import datetime, timezone

from reinforcement_learning.prepare_data import (
    DATA_DIR,
    MODEL_DIR,
    load_csv,
    save_model,
    split_by_episode,
    train_q_table,
)


def train(epochs: int = 25, train_fraction: float = 0.8) -> dict:
    transitions = load_csv("parking_rl_experiences.csv")
    train_rows, validation_rows = split_by_episode(transitions, train_fraction)
    q_table = train_q_table(
        train_rows,
        state_field="state",
        action_field="action_slot_id",
        epochs=epochs,
    )
    model = {
        "kind": "parking_q_learning",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "train_transitions": len(train_rows),
        "validation_transitions": len(validation_rows),
        "epochs": epochs,
        "q_table": q_table,
    }
    save_model(MODEL_DIR / "parking_q_table.pkl", model)
    return model


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the offline parking Q-learning agent.")
    parser.add_argument("--epochs", type=int, default=25)
    parser.add_argument("--train-fraction", type=float, default=0.8)
    args = parser.parse_args()
    model = train(args.epochs, args.train_fraction)
    print(
        f"Trained parking Q-table: {len(model['q_table'])} states from "
        f"{model['train_transitions']} transitions; "
        f"model saved to {MODEL_DIR / 'parking_q_table.pkl'} "
        f"(data: {DATA_DIR})."
    )


if __name__ == "__main__":
    main()
