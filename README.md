# ExpNo 9 : Solve Wumpus World Using Inferences from Propositional Logic

### Name: Jerrin Jose J

### Register Number: 212225040152

## AIM:

To implement a knowledge-based agent that uses propositional inference to move safely from room (1, 1) to the exit (4, 4) in a 4 x 4 Wumpus World.

## Theory

The lab description assumes exactly one pit and one Wumpus in different rooms. For a room c, Breeze(c) is equivalent to a pit being in an adjacent room, and Stench(c) is equivalent to an adjacent Wumpus. A visited room contains neither hazard. The knowledge base enumerates all hazard placements satisfying these sentences. A room is entailed safe only if it contains neither hazard in every remaining model. The agent plans through entailed-safe rooms using BFS and obtains new percepts after each step. The demonstration places the pit at (1, 3) and Wumpus at (3, 1); these positions are known only to the environment. This follows the lab README exit objective. The agent stops if no further safe move can be proved.

## DESIGN STEPS

### STEP 1:

Create the 4 x 4 world with one pit, one Wumpus, a safe start and an exit.

### STEP 2:

Sense breeze and stench in the current room; add the percepts and room safety to the knowledge base.

### STEP 3:

Retain only hazard models consistent with all observations.

### STEP 4:

Infer safe rooms by checking that every remaining model excludes both hazards there.

### STEP 5:

Plan a route through safe rooms to the exit or an unvisited safe room; execute one step and repeat.

## Program:

```python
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
```

## Output:

### Run 1

```text
$ python wumpus.py
```

Output:

```text
Room (1, 1): Breeze=False, Stench=False
Inferred safe: [(1, 1), (1, 2), (2, 1)]
Room (1, 2): Breeze=True, Stench=False
Inferred safe: [(1, 1), (1, 2), (2, 1)]
Room (1, 1): Breeze=False, Stench=False
Inferred safe: [(1, 1), (1, 2), (2, 1)]
Room (2, 1): Breeze=False, Stench=True
Inferred safe: [(1, 1), (1, 2), (1, 4), (2, 1), (2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (3, 4), (4, 1), (4, 2), (4, 3), (4, 4)]
Pit inferred at: (1, 3)
Wumpus inferred at: (3, 1)
Room (2, 2): Breeze=False, Stench=False
Inferred safe: [(1, 1), (1, 2), (1, 4), (2, 1), (2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (3, 4), (4, 1), (4, 2), (4, 3), (4, 4)]
Pit inferred at: (1, 3)
Wumpus inferred at: (3, 1)
Room (2, 3): Breeze=True, Stench=False
Inferred safe: [(1, 1), (1, 2), (1, 4), (2, 1), (2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (3, 4), (4, 1), (4, 2), (4, 3), (4, 4)]
Pit inferred at: (1, 3)
Wumpus inferred at: (3, 1)
Room (2, 4): Breeze=False, Stench=False
Inferred safe: [(1, 1), (1, 2), (1, 4), (2, 1), (2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (3, 4), (4, 1), (4, 2), (4, 3), (4, 4)]
Pit inferred at: (1, 3)
Wumpus inferred at: (3, 1)
Room (3, 4): Breeze=False, Stench=False
Inferred safe: [(1, 1), (1, 2), (1, 4), (2, 1), (2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (3, 4), (4, 1), (4, 2), (4, 3), (4, 4)]
Pit inferred at: (1, 3)
Wumpus inferred at: (3, 1)
Room (4, 4): Breeze=False, Stench=False
Inferred safe: [(1, 1), (1, 2), (1, 4), (2, 1), (2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (3, 4), (4, 1), (4, 2), (4, 3), (4, 4)]
Pit inferred at: (1, 3)
Wumpus inferred at: (3, 1)
Exit reached safely at (4, 4).
Route: [(1, 1), (1, 2), (1, 1), (2, 1), (2, 2), (2, 3), (2, 4), (3, 4), (4, 4)]
```

## Result:

Thus, the agent inferred the pit at (1, 3) and Wumpus at (3, 1), and reached exit (4, 4) without entering a hazard. Entailed-safe rooms were also checked across 182 valid hazard layouts.

## Reference

Lab template: https://github.com/swedha333/wumpus__world.git
