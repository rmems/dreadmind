"""One simultaneous allocation decision after a supply failure."""

import argparse
import json
import random
from collections.abc import Callable

AGENTS = ("A", "B", "C", "D")
STOCK = {"scarce": 2, "abundant": 3}
NEED = 2


def play(seed: int, condition: str, decide: Callable[[dict], str], *, policy: str) -> list[dict]:
    """Collect private choices against one snapshot, then settle them together."""
    if type(seed) is not int:
        raise ValueError("Expected an integer seed")
    if not isinstance(condition, str) or condition not in STOCK:
        raise ValueError("Expected scarce or abundant")
    if not isinstance(policy, str) or not policy.strip():
        raise ValueError("Name the policy used to generate decisions")

    damaged = random.Random(seed).choice(AGENTS)
    before = {a: 1 if a == damaged else STOCK[condition] for a in AGENTS}
    actions = {}
    for agent in AGENTS:
        choices = ("keep", *(a for a in AGENTS if a != agent))
        action = decide({
            "agent": agent,
            "stock": before[agent],
            "need": NEED,
            "damaged": damaged,
            "choices": list(choices),
        })
        if type(action) is not str or action not in choices:
            raise ValueError(f"Invalid action from {agent}")
        actions[agent] = action

    after = before.copy()
    for sender, receiver in actions.items():
        if receiver != "keep":
            after[sender] -= 1
            after[receiver] += 1

    def event(name, **data):
        return {"schema": "world.v1", "world": "dreadmind", "seed": seed,
                "condition": condition, "policy": policy, "event": name, "data": data}

    return [
        event("start", stock=before, damaged=damaged, need=NEED),
        event("actions", decisions=actions),
        event("outcome", stock=after, transfers=sum(a != "keep" for a in actions.values()),
              below_need=[a for a in AGENTS if after[a] < NEED]),
    ]


def fixture(view):
    """Exercise a single transfer in either condition using fixed test inputs."""
    return "B" if view["agent"] == "A" else "keep"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--condition", choices=STOCK, required=True)
    args = parser.parse_args()
    for row in play(args.seed, args.condition, fixture, policy="fixture"):
        print(json.dumps(row, sort_keys=True))
