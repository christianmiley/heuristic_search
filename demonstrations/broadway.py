"""Broadway: a diagonal street makes the New Yorker's block count guess too high.

Maps use one extra symbol:  B  an intersection on Broadway.
Each B is also connected diagonally (north-west and south-east, the way Broadway
runs) to the next intersection, and one diagonal block costs sqrt(2).
"""
import heapq
import math

from . import pictures
from .race import dijkstra, picture, side_by_side, _paint

DIAGONAL = math.sqrt(2)

BROADWAY_MAPS = {
    # Cross streets open: you can step onto Broadway anywhere along it.
    "Broadway through Midtown": [
        "G B . . . . . . . . . .",
        ". . B . . . . . . . . .",
        ". . . B . . . . . . . .",
        ". . . . B . . . . . . .",
        ". . . . . B . . . . . .",
        ". . . . . . B . . . . .",
        ". . . . . . . B . . . .",
        ". . . . . . . . B . . .",
        ". . . . . . . . . B S .",
    ],
    # A street fair closes the cross streets: Broadway only opens at its two ends.
    "Broadway street fair": [
        "G . . . . . . . . . . .",
        ". B # # # # # # # # # .",
        ". # B # # # # # # # # .",
        ". # # B # # # # # # # .",
        ". # # # B # # # # # # .",
        ". # # # # B # # # # # .",
        ". # # # # # B # # # # .",
        ". # # # # # # B # # # .",
        ". # # # # # # # B # # .",
        ". # # # # # # # # B # S",
        ". # # # # # # # # # B .",
        ". . . . . . . . . . . .",
    ],
}

LEGEND = (f"{_paint('*', '92;1')} route   {_paint('o', '96')} explored   "
          "\\ Broadway   # building   S start   G goal")


class BuilderSkippedBroadway(Exception):
    pass


def build_with_broadway(city, rows):
    """Build the grid with the student's code, then add Broadway's diagonal blocks."""
    graph, start, goal = city.build_grid_graph(list(rows))
    grid = [row.split() for row in rows]
    height = len(grid)
    spots = {(c, height - 1 - r) for r, line in enumerate(grid) for c, s in enumerate(line) if s != '#'}
    on_map = set(graph.get_nodes())
    if not spots <= on_map:
        raise BuilderSkippedBroadway(
            'Your build_grid_graph skipped the B intersections. Its docstring says every '
            'symbol except "#" is an intersection.')
    for r, line in enumerate(grid):
        for c, symbol in enumerate(line):
            if symbol == 'B':
                x, y = c, height - 1 - r
                for nxt in [(x - 1, y + 1), (x + 1, y - 1)]:
                    if nxt in spots:
                        graph.add_edge((x, y), nxt, DIAGONAL)
    return graph, start, goal


def route_cost(graph, path):
    if path is None:
        return math.inf
    return sum(dict(graph.get_neighbors(u))[v] for u, v in zip(path, path[1:]))


def distances_to(graph, goal):
    """The real cheapest cost from every intersection to goal (streets go both ways)."""
    best, heap = {goal: 0}, [(0, 0, goal)]
    counter = 0
    while heap:
        cost, _, node = heapq.heappop(heap)
        if cost > best[node]:
            continue
        for neighbor, weight in graph.get_neighbors(node):
            if cost + weight < best.get(neighbor, math.inf):
                best[neighbor] = cost + weight
                counter += 1
                heapq.heappush(heap, (cost + weight, counter, neighbor))
    return best


def show_map(rows):
    for line in picture(rows, None, []):
        print('    ' + line)


def guesses(city, graph, start, goal):
    """Compare both guesses from start with the real cost, then count too-high guesses."""
    real = distances_to(graph, goal)
    here, there = graph.get_position(start), graph.get_position(goal)
    print(f"  From S, the New Yorker guesses {city.manhattan(here, there):g} blocks, "
          f"the pigeon guesses {city.euclidean(here, there):.2f},")
    print(f"  and the real cheapest route costs {real[start]:.2f}.")
    too_high = {name: 0 for name in ('New Yorker', 'pigeon')}
    for node, cost in real.items():
        pos = graph.get_position(node)
        if city.manhattan(pos, there) > cost + 1e-9:
            too_high['New Yorker'] += 1
        if city.euclidean(pos, there) > cost + 1e-9:
            too_high['pigeon'] += 1
    print(f"  Across the map, the New Yorker guesses too high at {too_high['New Yorker']} of "
          f"{len(real)} intersections. The pigeon: {too_high['pigeon']}.")


def draw(graph, rows, start, goal, runs, name):
    titled = [(f'{title}: cost {route_cost(graph, path):.2f}, {len(explored)} explored', path, explored)
              for title, path, explored in runs]
    return lambda: pictures.show_runs(graph, rows, start, goal, titled, name, name)


def race(city, a_star, graph, start, goal, rows):
    runs = [('A* New Yorker', *a_star(graph, start, goal, city.manhattan)),
            ('A* pigeon', *a_star(graph, start, goal, city.euclidean)),
            ('Dijkstra', *dijkstra(graph, start, goal))]
    side_by_side(rows, runs)
    print(LEGEND + '\n')
    print(f"  {'Search':<16}{'route cost':>12}{'explored':>10}")
    for title, path, explored in runs:
        print(f"  {title:<16}{route_cost(graph, path):>12.2f}{len(explored):>10}")
    return runs


def why(city, graph, start, goal, runs):
    """Point at the spot on the cheapest route that A* (New Yorker) never finished."""
    (_, ny_path, ny_explored), _, (_, best_path, _) = runs
    ny_cost, best_cost = route_cost(graph, ny_path), route_cost(graph, best_path)
    if ny_cost <= best_cost + 1e-9:
        return
    finished = set(ny_explored)
    there = graph.get_position(goal)
    for i, node in enumerate(best_path):
        if node not in finished:
            so_far = route_cost(graph, best_path[:i + 1])
            guess = city.manhattan(graph.get_position(node), there)
            print(f"\n  Why? The cheapest route goes through {node}. Getting there costs {so_far:g},")
            print(f"  and from there the New Yorker guessed {guess:g} more: priority {so_far + guess:g}.")
            print(f"  A* had already finished G at a cost of {ny_cost:g}, so it never looked.")
            print(f"  The real cost from {node} was only {best_cost - so_far:.2f}, for {best_cost:.2f} in all.")
            return


def run_broadway(city, a_star, *, prompt):
    print('Broadway is the one big street that cuts across the Manhattan grid at a slant.')
    print('One diagonal block of Broadway costs about 1.41 (the square root of 2), less')
    print('than going 1 block west and then 1 block north.')
    print('Is the New Yorker\'s block count still a safe guess?\n')
    try:
        maps = [(name, rows, *build_with_broadway(city, rows)) for name, rows in BROADWAY_MAPS.items()]
    except BuilderSkippedBroadway as exc:
        print('❌ ' + str(exc))
        return

    (name, rows, graph, start, goal), (fair_name, fair_rows, fair_graph, fair_start, fair_goal) = maps
    print(_paint(f'── {name} ──', '96'))
    show_map(rows)
    guesses(city, graph, start, goal)
    print('\nA* promises the cheapest route. Predict: using the New Yorker\'s too-high')
    print('guesses, will A* still find it? Using the pigeon\'s? Which explores less?')
    prompt('Write down your predictions, then press Enter: ')
    runs = race(city, a_star, graph, start, goal, rows)
    pictures.offer(prompt, '\nPress Enter for the street fair: ', draw(graph, rows, start, goal, runs, name))
    print(_paint(f'\n── {fair_name} ──', '96'))
    print('A street fair has closed the cross streets, so you can only get onto Broadway')
    print('at its two ends.')
    show_map(fair_rows)
    guesses(city, fair_graph, fair_start, fair_goal)
    print('\nPredict again: will A* with the New Yorker\'s guesses find the cheapest route here?')
    prompt('Press Enter to race: ')
    runs = race(city, a_star, fair_graph, fair_start, fair_goal, fair_rows)
    why(city, fair_graph, fair_start, fair_goal, runs)
    pictures.offer(prompt, '\nPress Enter to go on: ',
                   draw(fair_graph, fair_rows, fair_start, fair_goal, runs, fair_name))

    print('\nA guess that is never too high is called ADMISSIBLE. A* is guaranteed to find')
    print('the cheapest route only when its heuristic is admissible.')
    print('\nDiscuss with your teacher:')
    print('  - Why is the pigeon\'s guess never too high, even with Broadway?')
    print('  - In Midtown, the New Yorker\'s too-high guesses still found the cheapest route,')
    print('    and explored less. So should A* use them? What would you be giving up?')
    print('  - On a plain grid the New Yorker\'s guess was perfect. What did Broadway change?')
    print('  - Challenge: invent a guess that is never too high on these maps but closer')
    print('    than the pigeon\'s. Hint: pretend EVERY street could run like Broadway.')
