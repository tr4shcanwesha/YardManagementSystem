import pickle
import tempfile
import unittest
from pathlib import Path

from modules.parking_manager import ParkingManager
from modules.queue_manager import QueueManager
from analytics.performance import evaluate_q_policy
from reinforcement_learning.prepare_data import split_by_episode, train_q_table
from reinforcement_learning.yard_environment import YardEnvironment


class ReinforcementLearningTests(unittest.TestCase):
    def test_episode_split_keeps_episodes_separate(self):
        transitions = [
            {"episode": episode, "step": 1}
            for episode in range(1, 6)
        ]

        training, validation = split_by_episode(transitions, train_fraction=0.6)

        training_episodes = {row["episode"] for row in training}
        validation_episodes = {row["episode"] for row in validation}
        self.assertEqual(training_episodes, {1, 2, 3})
        self.assertEqual(validation_episodes, {4, 5})
        self.assertFalse(training_episodes & validation_episodes)

    def test_q_learning_updates_logged_action(self):
        transitions = [
            {
                "episode": 1,
                "step": 1,
                "state": "low_wait",
                "action": "vehicle_1",
                "reward": 1.0,
                "next_state": "terminal",
                "done": True,
            }
        ]

        q_table = train_q_table(
            transitions,
            state_field="state",
            action_field="action",
            epochs=1,
            learning_rate=0.5,
        )

        self.assertEqual(q_table["low_wait"]["vehicle_1"], 0.5)

    def test_holdout_evaluation_does_not_choose_policy_from_logged_actions(self):
        transitions = [
            {"episode": 1, "state": "same", "action": "a", "reward": 1.0},
            {"episode": 2, "state": "same", "action": "b", "reward": 5.0},
        ]

        result = evaluate_q_policy(
            transitions,
            {"same": {"a": 2.0, "b": 1.0, "unobserved": 99.0}},
            state_field="state",
            action_field="action",
            baseline_action=lambda state, observed, waits: "b",
        )

        self.assertEqual(result["evaluated_states"], 0)

    def test_environment_enforces_vehicle_and_slot_constraints(self):
        environment = YardEnvironment([
            {
                "slot_id": "S1",
                "nearest_dock": "D1",
                "distance_to_dock_m": 30,
                "max_vehicle_type": "truck",
                "status": "available",
                "congestion_score": 0.1,
            },
            {
                "slot_id": "S2",
                "nearest_dock": "D1",
                "distance_to_dock_m": 20,
                "max_vehicle_type": "trailer",
                "status": "available",
                "congestion_score": 0.1,
            },
        ])

        compatible = environment.available_slots("container_truck", "D1")
        self.assertEqual([slot.slot_id for slot in compatible], ["S1"])
        environment.reserve("S1", "container_truck", "D1")
        self.assertEqual(environment.available_slots("container_truck", "D1"), [])
        with self.assertRaises(ValueError):
            environment.reserve("S2", "container_truck", "D1")

    def test_parking_manager_never_uses_incompatible_learned_action(self):
        environment = YardEnvironment([
            {
                "slot_id": "S1",
                "nearest_dock": "D1",
                "distance_to_dock_m": 30,
                "max_vehicle_type": "truck",
                "status": "available",
                "congestion_score": 0.1,
            },
            {
                "slot_id": "S2",
                "nearest_dock": "D1",
                "distance_to_dock_m": 20,
                "max_vehicle_type": "trailer",
                "status": "available",
                "congestion_score": 0.1,
            },
        ])
        with tempfile.TemporaryDirectory() as directory:
            model_path = Path(directory) / "parking.pkl"
            with model_path.open("wb") as target:
                pickle.dump({"q_table": {"state": {"S1": 1.0, "S2": 100.0}}}, target)
            manager = ParkingManager(environment, model_path)
            assigned = manager.assign_slot("state", "container_truck", "D1")

        self.assertEqual(assigned.slot_id, "S1")
        self.assertEqual(assigned.status, "occupied")

    def test_queue_manager_only_selects_a_queued_vehicle(self):
        with tempfile.TemporaryDirectory() as directory:
            model_path = Path(directory) / "queue.pkl"
            with model_path.open("wb") as target:
                pickle.dump({"q_table": {"state": {"queued": 2.0, "absent": 99.0}}}, target)
            manager = QueueManager(model_path)
            selected = manager.choose_vehicle("state", [
                {"vehicle_id": "queued", "wait_min": 1},
                {"vehicle_id": "other", "wait_min": 100},
            ])

        self.assertEqual(selected["vehicle_id"], "queued")


if __name__ == "__main__":
    unittest.main()
