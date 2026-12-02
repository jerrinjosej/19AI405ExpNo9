from collections import deque

CELLS = {(r, c) for r in range(1, 5) for c in range(1, 5)}

def neighbours(cell):
    r, c = cell
    return sorted({(r-1,c), (r+1,c), (r,c-1), (r,c+1)} & CELLS)

class World:
    # Private environment layout; only perceive() is used by the agent.
    def __init__(self, pit=(1, 3), wumpus=(3, 1)):
        self.pit, self.wumpus = pit, wumpus

    def perceive(self, cell):
        if cell in (self.pit, self.wumpus):
            raise RuntimeError('Agent entered a hazardous room.')
        adjacent = neighbours(cell)
        return self.pit in adjacent, self.wumpus in adjacent

class KnowledgeBase:
    def __init__(self):
        self.observations = {}

    def observe(self, cell, breeze, stench):
        self.observations[cell] = (breeze, stench)

    def infer(self):
        # Enumerate models of exactly one pit and one Wumpus.
        # A visited room is safe. Breeze/stench are equivalent to
        # the corresponding hazard being in an adjacent room.
        unknown = CELLS - self.observations.keys()
        models = []
        for pit in unknown:
            for wumpus in unknown - {pit}:
                if all((pit in neighbours(cell)) == breeze and
                       (wumpus in neighbours(cell)) == stench
                       for cell, (breeze, stench) in self.observations.items()):
                    models.append((pit, wumpus))
        if not models:
            raise ValueError('The observations are inconsistent.')
        possible_pits = {p for p, _ in models}
        possible_wumpus = {w for _, w in models}
        safe = CELLS - possible_pits - possible_wumpus
        return safe, possible_pits, possible_wumpus

def safe_route(start, targets, safe):
    queue, visited = deque([(start, [start])]), {start}
    while queue:
        cell, path = queue.popleft()
        if cell in targets:
            return path
        for nxt in neighbours(cell):
            if nxt in safe and nxt not in visited:
                visited.add(nxt)
                queue.append((nxt, path + [nxt]))
    return None

def solve(world, verbose=True):
    kb, cell, goal, travelled = KnowledgeBase(), (1, 1), (4, 4), [(1, 1)]
    while True:
        breeze, stench = world.perceive(cell)
        kb.observe(cell, breeze, stench)
        safe, pits, wumpus = kb.infer()
        if verbose:
            print(f'Room {cell}: Breeze={breeze}, Stench={stench}')
            print('Inferred safe:', sorted(safe))
            if len(pits) == 1:
                print('Pit inferred at:', next(iter(pits)))
            if len(wumpus) == 1:
                print('Wumpus inferred at:', next(iter(wumpus)))
        if cell == goal:
            if verbose:
                print('Exit reached safely at (4, 4).')
                print('Route:', travelled)
            return travelled
        targets = {goal} if goal in safe else safe - kb.observations.keys()
        route = safe_route(cell, targets, safe)
        if route is None:
            if verbose:
                print('No further move can be proved safe.')
            return None
        # Execute only the next step, then incorporate its percepts.
        cell = route[1]
        travelled.append(cell)

if __name__ == '__main__':
    solve(World())
