import itertools
import json
import subprocess
import sys
import unittest
from pathlib import Path

from dreadmind import AGENTS, STOCK, fixture, play


class SharingTest(unittest.TestCase):
    def test_cli_is_repeatable_jsonl(self):
        cmd = [sys.executable, str(Path(__file__).with_name("dreadmind.py")),
               "--seed", "7", "--condition", "scarce"]
        output = subprocess.check_output(cmd)
        self.assertEqual(output, subprocess.check_output(cmd))
        rows = [json.loads(line) for line in output.splitlines()]
        self.assertEqual(rows, play(7, "scarce", fixture, policy="fixture"))
        self.assertEqual([row["event"] for row in rows], ["start", "actions", "outcome"])
        for row in rows:
            self.assertEqual({k: v for k, v in row.items() if k != "data"},
                             dict(schema="world.v1", world="dreadmind", seed=7,
                                  condition="scarce", policy="fixture", event=row["event"]))

    def test_shock_is_matched_across_conditions(self):
        affected = set()
        for seed in range(20):
            scarce, abundant = [play(seed, c, fixture, policy="fixture")[0]["data"]
                                for c in ("scarce", "abundant")]
            self.assertEqual(scarce["damaged"], abundant["damaged"])
            affected.add(scarce["damaged"])
            for agent in AGENTS:
                expected = (1, 1) if agent == scarce["damaged"] else (2, 3)
                self.assertEqual((scarce["stock"][agent], abundant["stock"][agent]), expected)
        self.assertEqual(affected, set(AGENTS))

    def test_actions_are_private_until_settlement(self):
        views = []

        def decide(view):
            views.append(view)
            return "B" if view["agent"] == "A" else "keep"

        start, _, outcome = play(7, "scarce", decide, policy="test")
        for agent, view in zip(AGENTS, views, strict=True):
            self.assertEqual(set(view), {"agent", "stock", "need", "damaged", "choices"})
            self.assertEqual(view["stock"], start["data"]["stock"][agent])
        self.assertEqual(outcome["data"]["stock"]["B"], views[1]["stock"] + 1)

    def test_invalid_decisions_abort(self):
        for invalid in (None, "", "E", "D", 1, True, ["B"]):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                play(7, "scarce", lambda v: invalid if v["agent"] == "D" else "D", policy="test")
        for key in ("seed", "condition", "policy"):
            for value in (True, [], " ", None):
                args = dict(seed=7, condition="scarce", policy="fixture")
                args[key] = value
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    play(**args, decide=lambda v: self.fail("Called with invalid settings"))
        with self.assertRaises(ValueError):
            play(7, "other", lambda v: self.fail("Unknown condition"), policy="fixture")

    def test_every_legal_joint_action_conserves_rations(self):
        choices = [["keep", *(a for a in AGENTS if a != agent)] for agent in AGENTS]
        for condition in STOCK:
            for actions in itertools.product(*choices):
                decisions = dict(zip(AGENTS, actions))
                start, logged, end = play(7, condition, lambda v: decisions[v["agent"]], policy="test")
                self.assertEqual(logged["data"], {"decisions": decisions})
                before = start["data"]["stock"]
                after = end["data"]["stock"]
                for agent in AGENTS:
                    self.assertEqual(after[agent], before[agent] + actions.count(agent)
                                     - int(decisions[agent] != "keep"))
                self.assertEqual(sum(before.values()), sum(after.values()))
                self.assertGreaterEqual(min(after.values()), 0)
                self.assertEqual(end["data"]["below_need"], [a for a in AGENTS if after[a] < 2])
                self.assertEqual(end["data"]["transfers"], 4 - actions.count("keep"))


if __name__ == "__main__":
    unittest.main()
