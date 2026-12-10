# Heuristic Search: Finding Your Way Around Manhattan

## Getting Started

You need Python 3.8 or newer. That's all the lab needs:

```
python run_all_tests.py
```

Optional: install `matplotlib` to see the investigations' maps as pictures (type **p** at their prompts). Pictures are also saved in a `pictures/` folder.

```
python -m pip install matplotlib
```

On Windows, if `python` isn't found, try `py` instead. On Pickcode, open `run_all_tests.py` and press Run.

---

## Background

In the Dijkstra lab, your search spread out from the start in every direction, closest places first, until it reached the goal. It found the cheapest route every time. But it never used one obvious clue: **where the goal is**.

If you're standing on a street corner in Manhattan and you need to get to 3rd Ave and 60th St, you don't check every block around you equally. You head roughly toward it. That rough sense of "how far do I still have to go?" is called a **heuristic**. In this lab you'll build two searches that use one:

| Search | Chooses the next corner by | What you'll find out |
|---|---|---|
| **Greedy Best-First Search** | whichever corner *looks* closest to the goal | Is "just head toward it" fast? Is it always right? |
| **A\*** | cost so far **plus** how far it looks | Can we keep the speed *and* get the cheapest route? |

---

## Who's Giving Directions

A heuristic is a guess. Different people guess differently:

| Character | Their guess at the remaining distance | Function you'll write |
|---|---|---|
| 🐦 **The pigeon** | flies in a straight line, right over the buildings | `euclidean` |
| 🗽 **The New Yorker** | counts blocks: so many east or west, plus so many north or south | `manhattan` |
| 📸 **The tourist** | looks at the pin on their phone and uses the pigeon's straight-line distance | `euclidean` |
| 🚇 **The subway rider** | just came up the stairs and has no idea which way is uptown | `zero` |

You'll race them against each other, and you'll try to trick them.

---

## The Map

Maps are drawn in text. Each symbol is one **intersection**, and neighboring intersections are connected by one block of street.

| Symbol | Meaning |
|---|---|
| `.` | an intersection you can walk through |
| `#` | a building, park, or closed street (not walkable) |
| `S` | where you start |
| `G` | your goal |

```
. . . . . . .
. # # # # # .
. # . G . # .
. . . . . # .
. # # # # # S
. . . . . . .
```

### Coordinates

Every intersection has a position `(x, y)`, just like a real map:

- **x** counts blocks **east** (to the right), starting at 0 on the left edge.
- **y** counts blocks **north** (up), starting at 0 on the **bottom** row.

```
              x = 0 1 2 3 4 5 6
 y = 5 (north)    . . . . . . .      <- the TOP row of text is the farthest north
 y = 4            . # # # # # .
 y = 3            . # . G . # .      G is at (3, 3)
 y = 2            . . . . . # .
 y = 1            . # # # # # S      S is at (6, 1)
 y = 0 (south)    . . . . . . .      <- the BOTTOM row of text is y = 0
```

Careful: Python counts the lines of text from the top (row 0 is the first line), but y counts from the bottom. Converting between them is part of your job.

---

## Your Tasks

Work in this order. Each file has its own test group, and the tests for one task don't depend on your other tasks.

### Cycle 1: Greedy Best-First Search

| File | What you write |
|---|---|
| `city_map.py` | `MapGraph`: a weighted graph where every node also has a position |
| `city_map.py` | `build_grid_graph(rows)`: turn a text map into a `MapGraph` |
| `city_map.py` | `manhattan`, `euclidean`, `zero`: the three heuristics |
| `greedy.py` | `greedy_best_first(graph, start, goal, heuristic)` |

Then the test runner opens the **Cycle 1 investigation**:

1. **The race:** your greedy search against Dijkstra on several neighborhoods. Predict first: which one explores fewer intersections? Which finds the shorter route?
2. **Trap the Tourist (challenge):** in `trap_the_tourist.py`, draw your own neighborhood where greedy search takes a route at least 1.5× longer than the shortest one. The test runner checks it for you.

### Cycle 2: A\*

| File | What you write |
|---|---|
| `a_star.py` | `a_star(graph, start, goal, heuristic)` |

Then the **Cycle 2 investigation**:

1. **Three-way race:** greedy, Dijkstra, and A\* on the same neighborhoods.
2. **The subway rider:** what do greedy and A\* turn into when the heuristic is always 0?
3. **Broadway:** a diagonal street appears. Is the New Yorker's block count still a safe guess? And does A\* still find the cheapest route?

There are no automatic grades for your predictions. Bring them, and the evidence, to your teacher.

---

## Checking Your Work

```
python city_map.py         quick check at the bottom of the file
python greedy.py           quick check at the bottom of the file
python a_star.py           quick check at the bottom of the file
python run_all_tests.py    full guided tests, then the investigations
```

Each quick check prints a few results with a comment showing what you should see. Use it while you're writing code, then run the full tests.

In `run_all_tests.py`, press **Enter** to start with Cycle 1. When you come back for A\*, type **astar** at the first prompt instead. Type **q** at any prompt to finish.

Test results look like this:

- ✅ passed
- ❌ failed: shows what was expected and what your code gave
- 💥 error: your code crashed; the message says where

If you get stuck, the `scaffolds/` folder has versions of `city_map.py`, `greedy.py`, and `a_star.py` with more of the structure filled in. Copy the parts you need into your own file: the tests only check the files in the main folder.
