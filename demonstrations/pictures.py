"""Map pictures with matplotlib: an optional extra on top of the text pictures.

Everything in the lab works without matplotlib. When it's installed, the
investigations offer "p" at their prompts to draw the current map. Each picture
is also saved in the pictures/ folder, so you can show it to your teacher.

The picture is drawn from the MapGraph itself: every node at its (x, y)
position and every edge as a street, so it shows Broadway's diagonal blocks too.
"""
import os

ROUTE = '#257de0'      # blue: the route
EXPLORED = '#f47230'   # orange: explored intersections
STREET = '#c8c8c8'     # streets (edges)
BUILDING = '#ececec'   # buildings and parks ("#")
INK = '#191919'        # text
MUTED = '#666666'      # the pigeon's dashed line

FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pictures')
NON_INTERACTIVE = ('agg', 'pdf', 'ps', 'svg', 'pgf', 'cairo', 'template')


def available():
    try:
        import matplotlib  # noqa: F401
        return True
    except ImportError:
        return False


def offer(prompt, message, draw):
    """Ask message; p draws a picture (then asks again), Enter moves on."""
    if not available():
        return prompt(message)
    message = message.rstrip(': ') + ', or p for a picture: '
    while prompt(message, ('', 'p')) == 'p':
        try:
            draw()
        except Exception as exc:  # a picture problem should never stop the lab
            print(f'💥 The picture could not be drawn: {type(exc).__name__}: {exc}')
    return ''


def draw_map(ax, graph, rows, start, goal, path, explored, title):
    """Draw one search on one map: streets, buildings, explored corners, route."""
    from matplotlib.patches import Rectangle

    if rows:
        grid = [row.split() for row in rows]
        height = len(grid)
        for r, line in enumerate(grid):
            for c, symbol in enumerate(line):
                if symbol == '#':
                    ax.add_patch(Rectangle((c - 0.5, height - 1 - r - 0.5), 1, 1,
                                           facecolor=BUILDING, edgecolor='none', zorder=0))

    drawn = set()
    for node in graph.get_nodes():
        x1, y1 = graph.get_position(node)
        for neighbor, _ in graph.get_neighbors(node):
            key = frozenset([repr(node), repr(neighbor)])
            if key in drawn:
                continue
            drawn.add(key)
            x2, y2 = graph.get_position(neighbor)
            ax.plot([x1, x2], [y1, y2], color=STREET, linewidth=1, zorder=1, solid_capstyle='round')

    if explored:
        xs, ys = zip(*(graph.get_position(n) for n in explored))
        ax.scatter(xs, ys, s=26, color=EXPLORED, zorder=5, edgecolors='white', linewidths=0.8,
                   label='explored')

    sx, sy = graph.get_position(start)
    gx, gy = graph.get_position(goal)
    ax.plot([sx, gx], [sy, gy], color=MUTED, linewidth=1.2, linestyle=(0, (4, 3)), zorder=2,
            label="pigeon's straight line")

    if path:
        xs, ys = zip(*(graph.get_position(n) for n in path))
        ax.plot(xs, ys, color=ROUTE, linewidth=3, zorder=4, solid_capstyle='round',
                solid_joinstyle='round', label='route')

    for (x, y), letter in [((sx, sy), 'S'), ((gx, gy), 'G')]:
        ax.scatter([x], [y], s=230, color='white', edgecolors=INK, linewidths=1.5, zorder=6)
        ax.text(x, y, letter, ha='center', va='center', fontsize=9, fontweight='bold', color=INK, zorder=7,
                family='sans-serif')

    ax.set_title(title, fontsize=10, color=INK, loc='left')
    ax.set_aspect('equal')
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)


def show_runs(graph, rows, start, goal, runs, heading, filename):
    """runs: (title, path, explored) for each search, drawn side by side."""
    import matplotlib.pyplot as plt

    xs, ys = zip(*(graph.get_position(n) for n in graph.get_nodes()))
    width, height = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
    panel = 3.6
    fig, axes = plt.subplots(1, len(runs), figsize=(panel * len(runs), panel * height / width + 1.3),
                             squeeze=False)
    for ax, (title, path, explored) in zip(axes[0], runs):
        draw_map(ax, graph, rows, start, goal, path, explored, title)
        ax.set_xlim(min(xs) - 0.7, max(xs) + 0.7)
        ax.set_ylim(min(ys) - 0.7, max(ys) + 0.7)
    fig.suptitle(heading + '   (north is up)', fontsize=12, color=INK, x=0.02, ha='left')
    from matplotlib.patches import Patch
    handles, labels = [], []
    for ax in axes[0]:  # the first panel with each kind of mark supplies its legend entry
        for handle, label in zip(*ax.get_legend_handles_labels()):
            if label not in labels:
                handles.append(handle)
                labels.append(label)
    order = [labels.index(name) for name in ('route', 'explored', "pigeon's straight line") if name in labels]
    handles, labels = [handles[i] for i in order], [labels[i] for i in order]
    if rows and any('#' in row for row in rows):
        handles.append(Patch(facecolor=BUILDING, edgecolor='none'))
        labels.append('building')
    fig.legend(handles, labels, loc='lower center', ncol=len(labels), frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0.07, 1, 0.95))
    finish(fig, filename)


def finish(fig, filename):
    """Save the picture, then show it in a window if this computer can."""
    import matplotlib
    import matplotlib.pyplot as plt

    os.makedirs(FOLDER, exist_ok=True)
    safe = ''.join(ch if ch.isalnum() else '_' for ch in filename.lower()).strip('_')
    target = os.path.join(FOLDER, safe + '.png')
    fig.savefig(target, dpi=120)
    print(f'Saved {os.path.relpath(target)}')
    if matplotlib.get_backend().lower() not in NON_INTERACTIVE:
        print('Close the picture window to continue.')
        plt.show()
    else:
        print('This computer can\'t open a picture window here. Open that file to see it.')
    plt.close(fig)
