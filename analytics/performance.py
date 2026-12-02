from collections import defaultdict
from collections.abc import Callable


def summarize_rewards(transitions: list[dict]) -> dict:
    rewards = [row["reward"] for row in transitions]
    if not rewards:
        raise ValueError("Cannot summarize an empty transition set.")
    return {
        "transitions": len(rewards),
        "mean_reward": sum(rewards) / len(rewards),
        "min_reward": min(rewards),
        "max_reward": max(rewards),
    }


def evaluate_q_policy(
    transitions: list[dict],
    q_table: dict[str, dict[str, float]],
    state_field: str,
    action_field: str,
    baseline_action: Callable[[str, dict[str, float], dict], str],
    policy_action: Callable[[str, dict[str, float]], str] | None = None,
) -> dict:
    """Compare selected actions using logged holdout rewards for repeated state/action pairs."""
    rewards_by_pair = defaultdict(list)
    wait_by_pair = {}
    for row in transitions:
        state = str(row[state_field])
        action = str(row[action_field])
        rewards_by_pair[(state, action)].append(row["reward"])
        wait_by_pair[(state, action)] = max(
            row.get("wait_min", 0),
            wait_by_pair.get((state, action), 0),
        )

    rewards_by_state = defaultdict(dict)
    for (state, action), rewards in rewards_by_pair.items():
        rewards_by_state[state][action] = sum(rewards) / len(rewards)

    policy_rewards = []
    baseline_rewards = []
    evaluated_states = 0
    for state, observed in rewards_by_state.items():
        known_actions = q_table.get(state, {})
        if not known_actions:
            continue
        selected_action = (
            policy_action(state, known_actions)
            if policy_action
            else max(known_actions, key=lambda action: (known_actions[action], action))
        )
        fallback_action = baseline_action(state, observed, wait_by_pair)
        if selected_action not in observed or fallback_action not in observed:
            continue
        policy_rewards.append(observed[selected_action])
        baseline_rewards.append(observed[fallback_action])
        evaluated_states += 1

    return {
        "validation_states": len(rewards_by_state),
        "evaluated_states": evaluated_states,
        "state_coverage": evaluated_states / len(rewards_by_state) if rewards_by_state else 0.0,
        "q_policy_mean_logged_reward": (
            sum(policy_rewards) / len(policy_rewards) if policy_rewards else None
        ),
        "baseline_mean_logged_reward": (
            sum(baseline_rewards) / len(baseline_rewards) if baseline_rewards else None
        ),
    }
