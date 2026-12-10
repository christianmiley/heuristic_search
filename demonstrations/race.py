"""The races: your searches against provided BFS and Dijkstra on the same maps.

Pictures are plain text so they work in any console. Colors are optional.
"""
import heapq
import os

from . import pictures
from .neighborhoods import NEIGHBORHOODS

USE_COLOR = 'NO_COLOR' not in os.environ


def _paint(text, code):
    return f'\033[{code}m{text}\033[0m' if USE_COLOR else text


# ── Provided searches (the ones you already know) ────────────────────────────
# They follow the same rules as your files (counter for ties, goal checked when
# popped), so the races compare the algorithms, not small differences in style.

def bfs(graph, start, goal):
    """Breadth-first search: explore by number of blocks, ignoring the goal."""
    queue, parent, explored = [start], {start: None}, []
    while queue:
        node = queue.pop(0)
        explored.append(node)
        if node == goal:
            return follow(parent, goal), explored
        for neighbor, _ in graph.get_neighbors(node):
            if neighbor not in parent:
                parent[neighbor] = node
                queue.append(neighbor)
    return None, explored


def dijkstra(graph, start, goal):
    """Dijkstra with a heap, stopping when the goal is finished."""
    counter, best, parent = 0, {start: 0}, {start: None}
    heap, finished, explored = [(0, counter, start)], set(), []
    while heap:
        cost, _, node = heapq.heappop(heap)
        if node in finished:
            continue
        finished.add(node)
        explored.append(node)
        if node == goal:
            return follow(parent, goal), explored
        for neighbor, weight in graph.get_neighbors(node):
            if cost + weight < best.get(neighbor, float('inf')):
                best[neighbor] = cost + weight
                parent[neighbor] = node
                counter += 1
                heapq.heappush(heap, (cost + weight, counter, neighbor))
    return None, explored


def follow(parent, goal):
    path, node = [], goal
    while node is not None:
        path.append(node)
        node = parent[node]
    return path[::-1]


# ── Text pictures ────────────────────────────────────────────────────────────

LEGEND = (f"{_paint('*', '92;1')} route   {_paint('o', '96')} explored   "
          f". never explored   # building   S start   G goal")


def picture(rows, path, explored):
    """The map as lines of text, with the route and explored corners marked."""
    grid = [row.split() for row in rows]
    height = len(grid)
    on_route, seen = set(path or []), set(explored)
    lines = []
    for r, cells in enumerate(grid):
        marks = []
        for c, symbol in enumerate(cells):
            spot = (c, height - 1 - r)
            if symbol in 'SG':
                marks.append(_paint(symbol, '1'))
            elif spot in on_route:
                marks.append(_paint('*', '92;1'))
            elif spot in seen:
                marks.append(_paint('o', '96'))
            else:
                marks.append('\\' if symbol == 'B' else symbol)  # B: Broadway
        lines.append(' '.join(marks))
    return lines


def side_by_side(rows, runs):
    """Print several pictures of one map next to each other, with titles."""
    width = len(rows[0].split()) * 2 + 3
    pictures = [picture(rows, path, explored) for _, path, explored in runs]
    print('    ' + ''.join(title[:width - 1].ljust(width) for title, _, _ in runs))
    for i in range(len(rows)):
        # Pad by visible width: color codes don't take up space on screen.
        line = ''
        for pic in pictures:
            line += pic[i] + ' ' * (width - len(rows[i].split()) * 2 + 1)
        print('    ' + line)


def blocks(path):
    return '-' if path is None else str(len(path) - 1)


# ── The races ────────────────────────────────────────────────────────────────

def run_race(city, greedy_best_first, a_star=None, *, prompt):
    """Cycle 1: greedy vs Dijkstra. Cycle 2 (a_star given): greedy vs Dijkstra vs A*."""
    if a_star is None:
        print('Greedy (the New Yorker\'s guesses) races Dijkstra on four neighborhoods.')
        print('Predict before you look:')
        print('  1. Which search will explore fewer intersections?')
        print('  2. Will both always find the shortest route?')
    else:
        print('Now A* joins the race, using the same New Yorker\'s guesses as greedy.')
        print('Predict: how many intersections will A* explore compared with the other two?')
        print('Will A* ever take a longer route than Dijkstra?')
    prompt('Write down your predictions, then press Enter to race: ')
    table = []
    for name, rows in NEIGHBORHOODS.items():
        graph, start, goal = city.build_grid_graph(list(rows))
        runs = [('Greedy', *greedy_best_first(graph, start, goal, city.manhattan)),
                ('Dijkstra', *dijkstra(graph, start, goal))]
        if a_star is not None:
            runs.append(('A*', *a_star(graph, start, goal, city.manhattan)))
        print(_paint(f'\n── {name} ──', '96'))
        side_by_side(rows, runs)
        table.append((name, runs))
        titled = [(f'{title}: {blocks(path)} blocks, {len(explored)} explored', path, explored)
                  for title, path, explored in runs]
        pictures.offer(prompt, 'Press Enter for the next neighborhood: ' if name != list(NEIGHBORHOODS)[-1]
                       else 'Press Enter for the results table: ',
                       lambda: pictures.show_runs(graph, rows, start, goal, titled, name,
                                                  f'race {len(runs)} {name}'))
    print('\n' + LEGEND + '\n')
    titles = [title for title, _, _ in table[0][1]]
    print(f"{'Neighborhood':<18}" + ''.join(f'{t + " blocks":>16}{t + " explored":>18}' for t in titles))
    for name, runs in table:
        print(f'{name:<18}' + ''.join(f'{blocks(path):>16}{len(explored):>18}' for _, path, explored in runs))
    print()
    if a_star is None:
        print('Discuss with your teacher:')
        print('  - Where did greedy save the most work? Why there?')
        print('  - In which neighborhood did greedy take a longer route? What lured it?')
        print('  - Greedy never looks back at how far it has walked. Which result shows that?')
        print('  - Was greedy ever SLOWER than Dijkstra? What about that map slowed it down?')
    else:
        print('Discuss with your teacher:')
        print('  - Did A* ever take a longer route than Dijkstra? Why not?')
        print('  - A* explored more than greedy but less than Dijkstra. Where does that work go?')
        print('  - In the courtyard, what stopped A* from following greedy\'s path?')
    return table


def run_subway_rider(city, greedy_best_first, a_star, *, prompt):
    """With h = 0, greedy should explore exactly like BFS, and A* exactly like Dijkstra."""
    print('The subway rider just came up the stairs and has no sense of direction: h = 0.')
    print('Predict: with h = 0, what does greedy turn into? What does A* turn into?')
    prompt('Press Enter to compare: ')
    print(f"\n{'Neighborhood':<18}{'greedy(h=0)':>13}{'BFS':>6}{'A*(h=0)':>10}{'Dijkstra':>10}")
    for name, rows in NEIGHBORHOODS.items():
        graph, start, goal = city.build_grid_graph(list(rows))
        g = greedy_best_first(graph, start, goal, city.zero)
        b = bfs(graph, start, goal)
        a = a_star(graph, start, goal, city.zero)
        d = dijkstra(graph, start, goal)
        mark = lambda x, y: '✅' if x[1] == y[1] else '≠'
        print(f'{name:<18}{len(g[1]):>12} {mark(g, b)}{len(b[1]):>5}'
              f'{len(a[1]):>9} {mark(a, d)}{len(d[1]):>9}')
    print('\n✅ means the two explored the exact same intersections in the exact same order.')
    print('Discuss: why does h = 0 turn greedy into BFS, and A* into Dijkstra?')
    print('What does that tell you about what the heuristic adds to each one?')
