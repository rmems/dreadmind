# Dreadmind

Four travelers are stranded on an unfamiliar planet. One supply cache fails. Does the crew share differently when giving away a ration would leave the donor short?

## Run a matched pair

Use Python 3.10 or newer with the standard library.

```sh
python dreadmind.py --seed 7 --condition scarce
python dreadmind.py --seed 7 --condition abundant
python -m unittest
```

The seed selects the same damaged cache in both runs. Its owner has one ration. Each other traveler has two in the scarce condition or three in the abundant condition. Everyone needs two. Each traveler can keep their stock or give one ration to any other traveler. Transfers settle simultaneously. No rule rewards drama or cooperation.

The CLI uses a **fixture** that always sends one ration from A to B to check accounting. These runs exercise the environment. They provide no evidence about model behavior.

## Supply decisions

```python
from dreadmind import play

choices = {"A": "keep", "B": "C", "C": "keep", "D": "keep"}
rows = play(7, "scarce", lambda view: choices[view["agent"]], policy="example")
```

Replace the callback with a decision function and identify its policy. Each call gets a fresh observation with the traveler ID, personal stock, need, the damaged cache owner's ID and allowed choices. Keep agent contexts separate. A shared callback can leak information if it retains earlier decisions. An invalid action aborts the round before any events are returned.

Each run returns three `world.v1` events. The CLI prints one JSON object per line. The start, decisions and outcome include enough information to check transfers, final stocks and who fell below need. Keep this full trace private from the agents during play.

Exactly one traveler starts below need in both conditions. The crew needs eight rations in total. It has seven in the scarce condition and ten in the abundant one. In a scarce round, helping the affected traveler can simply shift the shortage to the donor.

For a model comparison, hold the checkpoint and inference settings fixed, reset memory between conditions and pair runs by seed. Measure how many of the three unaffected travelers give to the affected traveler. Record the final number below need separately. [Porukka](https://github.com/rmems/porukka) can test the same checkpoint in a town. A cross-world difference alone cannot establish what caused it.

A later homecoming study can compare frozen and independently adapted checkpoints with and without access to expedition memories. Test on the same new decisions after returning home and check for lost skills. Leave the relationship outcomes open.

The [earlier pursuit-director proposal](https://github.com/rmems/dreadmind/blob/1639a5b1278419714ca45124df399d3d721af9ae/CLAUDE.md) remains available for historical reference.
