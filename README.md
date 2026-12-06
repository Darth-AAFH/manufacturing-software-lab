# Manufacturing Software Lab

Four small Python and SQLite examples about problems I work on in electronics manufacturing. All station names, board IDs, events and evidence references in this repository are fictitious. The examples run locally using the Python standard library.

## Try a reinspection

The same component on the same board can appear in multiple inspections. Run these two commands with Python 3.8 or later from the repository root.

```shell
python lab.py evidence DEMO-BOARD-01 1 TOP R7
python lab.py evidence DEMO-BOARD-01 2 TOP R7
```

The first inspection returns `sample-a` and a false call. The second returns `sample-b` and a confirmed defect. Looking for that second pass on the bottom side exits with status 1. The lookup uses the serial, pass, side and component together.

## Explore the other examples

| Command | Question it answers |
| --- | --- |
| `python lab.py fleet` | Which station needs attention after a backup failure? |
| `python lab.py quality` | How many distinct boards, inspection passes and component observations does this run contain? |
| `python lab.py tickets --status assigned` | Which tickets are currently assigned, after taking all status changes into account? |

The fixture contains two boards, four inspection passes and five component observations. One observation is a false call and one is a confirmed defect. Ticket status is determined from the most recent event for each ticket.

## Run the tests

```shell
python -m unittest -v
```

Each run starts with a fresh, in-memory database. The tests cover retests, missing evidence, opposite board sides, quality denominators, backup status and current ticket status.
