import random
from collections import deque
import heapq
import sys

sys.setrecursionlimit(10**6)

# --- UTILS ---

def get_neighbors(maze, pos):
    x, y = pos
    neighbors = []

    for dx, dy in [(0, -1), (1, 0), (0, 1), (-1, 0)]: # up, right, down, left
        nx, ny = x + dx, y + dy

        if maze[ny][nx] != 'X':
            neighbors.append((nx, ny))

    return neighbors

def reconstruct_path(parent_map, end):
    path = []
    curr = end

    while curr is not None:
        path.append(curr)
        curr = parent_map.get(curr)

    return path

# --- ALGORITHMS ---

def random_search_solver(maze, start, end):

    # Random Search struct init
    frontier = [start]
    visited = {start}
    parent_map = {start: None}

    while frontier:
        idx = random.randrange(len(frontier))
        curr = frontier.pop(idx) # pop random element from frontier

        if curr == end:
            yield visited, frontier, reconstruct_path(parent_map, end)
            return
        
        for n in get_neighbors(maze, curr):
            if n not in visited:
                visited.add(n)
                parent_map[n] = curr
                frontier.append(n)

        yield visited, frontier, []

def bfs_solver(maze, start, end):

    # BFS struct init
    queue = deque([start])
    visited = {start}
    parent_map = {start: None}

    while queue:
        curr = queue.popleft()

        if curr == end:
            yield visited, list(queue), reconstruct_path(parent_map, end)
            return
        
        for n in get_neighbors(maze, curr):
            if n not in visited:
                visited.add(n)
                parent_map[n] = curr
                queue.append(n)

        yield visited, list(queue), []

def dfs_iterative_solver(maze, start, end):

    # DFS iterative struct init
    stack = [start]
    visited = {start}
    parent_map = {start: None}

    while stack:
        curr = stack.pop()

        if curr == end:
            yield visited, stack, reconstruct_path(parent_map, end)
            return
        
        for n in get_neighbors(maze, curr):
            if n not in visited:
                visited.add(n)
                parent_map[n] = curr
                stack.append(n)

        yield visited, stack, []

def dfs_recursive_solver(maze, start, end, visited=None, parent_map=None):
    # first call DFS rec struct init
    if visited is None:
        visited = {start}
    if parent_map is None:
        parent_map = {start: None}

    if start == end:
        yield visited, [], reconstruct_path(parent_map, end)
        return True # signal for successful find

    for n in get_neighbors(maze, start):
        if n not in visited:
            visited.add(n)
            parent_map[n] = start
            
            # visual step: send state before diving
            yield visited, [], []
            
            # recursive call using yield from
            # the result (True/False) tells us if the goal was found in this branch
            found = yield from dfs_recursive_solver(maze, n, end, visited, parent_map)
            
            # if found, we can stop searching further and bubble up the success signal
            if found:
                return True

    return False # signal for not found in this branch 

def greedy_search_solver(maze, start, end, metric):
    if metric == "manhattan":
        h = lambda p: abs(p[0] - end[0]) + abs(p[1] - end[1])
    elif metric == "euclidean":
        h = lambda p: ((p[0] - end[0])**2 + (p[1] - end[1])**2)**0.5

    # Greedy Search struct init
    pq = [(h(start), start)] # priority queue with (heuristic, position)
    parent_map = {start: None}
    visited = {start}

    while pq:
        _, curr = heapq.heappop(pq) # pop element with lowest heuristic value (used min-heap)

        if curr == end:
            yield visited, [p[1] for p in pq], reconstruct_path(parent_map, end)
            return
        
        for n in get_neighbors(maze, curr):
            if n not in visited:
                visited.add(n)
                parent_map[n] = curr
                heapq.heappush(pq, (h(n), n)) # push neighbor with its heuristic value into the priority queue (min-heap push)

        yield visited, [p[1] for p in pq], []

def a_star_solver(maze, start, end, metric):
    if metric == "manhattan":
        h = lambda p: abs(p[0] - end[0]) + abs(p[1] - end[1])
    elif metric == "euclidean":
        h = lambda p: ((p[0] - end[0])**2 + (p[1] - end[1])**2)**0.5

    # A* struct init
    # g_score is the cost from start to current node
    # f_score is the estimated total cost from start to end through the current node (g_score + heuristic)
    pq = [(0 + h(start), start)] # priority queue with (f_score, position)
    parent_map = {start: None}
    g_score = {start: 0}

    closed_set = set()
    open_set = {start}

    while pq:
        _, curr = heapq.heappop(pq)
        if curr in open_set:
            open_set.remove(curr)

        closed_set.add(curr)

        if curr == end:
            yield closed_set, open_set, reconstruct_path(parent_map, end)
            return
        
        for n in get_neighbors(maze, curr):
            if n in closed_set:
                continue

            new_g_score = g_score[curr] + 1 # step price is 1

            if n not in g_score or new_g_score < g_score[n]: # if neigh is not in g_score (first time path) or we found a cheaper path to neigh
                g_score[n] = new_g_score
                f_score = new_g_score + h(n) # f_score = g_score + heuristic
                heapq.heappush(pq, (f_score, n))
                parent_map[n] = curr
                open_set.add(n)
                
        yield closed_set, open_set, []

