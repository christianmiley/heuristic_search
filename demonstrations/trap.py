"""Checks the student's Trap the Tourist map (trap_the_tourist.py)."""
import importlib
import sys

from . import pictures
from .race import dijkstra, side_by_side, LEGEND

TARGET = 1.5
LIMIT = 12


def problems_with(rows):
    if not isinstance(rows, list) or not rows or not all(isinstance(r, str) for r in rows):
        return 'MY_MAP should be a list of strings, one per line of the map.'
    grid = [r.split() for r in rows]
    if len(grid) > LIMIT or any(len(line) > LIMIT for line in grid):
        return f'Keep the map to at most {LIMIT} lines of at most {LIMIT} symbols.'
    if len({len(line) for line in grid}) != 1:
        return 'Every line needs the same number of symbols.'
    symbols = [s for line in grid for s in line]
    odd = sorted(set(symbols) - set('.#SG'))
    if odd:
        return f'Use only . # S G (with spaces between). Found: {odd}'
    if symbols.count('S') != 1 or symbols.count('G') != 1:
        return 'The map needs exactly one S and one G.'
    return None


def check_trap(city, greedy_best_first, rows, prompt=None):
    """Print the result for one map. Returns True if the tourist is trapped."""
    problem = problems_with(rows)
    if problem:
        print('❌ ' + problem)
        return False
    graph, start, goal = city.build_grid_graph(list(rows))
    shortest, _ = dijkstra(graph, start, goal)
    if shortest is None:
        print('❌ There is no route from S to G. The tourist needs a way to get there!')
        return False
    tourist = greedy_best_first(graph, start, goal, city.euclidean)
    new_yorker = greedy_best_first(graph, start, goal, city.manhattan)
    best = len(shortest) - 1
    side_by_side(rows, [('Tourist', *tourist), ('Shortest', shortest, [])])
    print(LEGEND)
    trapped = True
    for who, (path, _) in [('tourist', tourist), ('New Yorker', new_yorker)]:
        walked = len(path) - 1
        ratio = walked / best if best else 1
        hit = ratio >= TARGET
        if who == 'tourist':
            trapped = hit
        label = '✅' if hit else ('⬜' if who == 'New Yorker' else '❌')
        extra = ' (bonus)' if who == 'New Yorker' else ''
        print(f'{label} The {who}{extra} walks {walked} blocks; the shortest route is {best}: {ratio:.2f}x')
    if not trapped:
        print(f'   Goal: at least {TARGET}x. What would tempt the tourist down the wrong street?')
    if prompt is not None and pictures.available():
        runs = [(f'Tourist: {len(tourist[0]) - 1} blocks', *tourist),
                (f'Shortest: {best} blocks', shortest, [])]
        pictures.offer(prompt, 'Press Enter to go on',
                       lambda: pictures.show_runs(graph, rows, start, goal, runs, 'Trap the Tourist',
                                                  'trap the tourist'))
    return trapped


def run_trap(city, greedy_best_first, *, prompt):
    print('Edit MY_MAP in trap_the_tourist.py, save it, then check it here.')
    while True:
        answer = prompt('Press Enter to check your map, or type s to skip the challenge for now: ', ('', 's'))
        if answer == 's':
            return False
        try:
            if 'trap_the_tourist' in sys.modules:
                importlib.reload(sys.modules['trap_the_tourist'])
            module = importlib.import_module('trap_the_tourist')
            rows = module.MY_MAP
        except Exception as exc:
            print(f'💥 trap_the_tourist.py could not load: {type(exc).__name__}: {exc}')
            continue
        print()
        if check_trap(city, greedy_best_first, rows, prompt):
            print('🎉 Tourist trapped! Explain to your teacher why your map fools greedy.')
            return True
