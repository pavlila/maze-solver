import pygame
from load_maze import load_maze
import solvers
from pathlib import Path
from functools import partial

class MazeApp:
    def __init__(self):
        # colors
        self.COLOR_BG       = (30, 30, 30)
        self.COLOR_WALL     = (44, 62, 80)
        self.COLOR_PATH     = (236, 240, 241)
        self.COLOR_VISITED  = (52, 152, 219)
        self.COLOR_FRONTIER = (0, 255, 255)
        self.COLOR_START    = (46, 204, 113)
        self.COLOR_END      = (231, 76, 60)
        self.COLOR_SOLUTION = (241, 196, 15)
        self.COLOR_TEXT     = (255, 255, 255)
        self.COLOR_HIGHLIGHT= (52, 152, 219)
        self.COLOR_GRID      = (60, 60, 60)

        # init pygame and setup fullscreen
        pygame.init()
        info = pygame.display.Info()
        self.win_w, self.win_h = info.current_w, info.current_h
        self.screen = pygame.display.set_mode((self.win_w, self.win_h), pygame.FULLSCREEN)
        pygame.display.set_caption("Maze Solver")
        self.clock = pygame.time.Clock()

        # mazes init
        self.BASE_DIR = Path(__file__).resolve().parent
        self.dataset_path = self.BASE_DIR / "dataset"
        files = [f.stem for f in self.dataset_path.glob("*.txt")]
        # sorted by numeric value, then alphabetically
        self.maze_files = sorted(files, key=lambda x: (0, int(x)) if x.isdigit() else (1, x))
        
        # algorithms
        self.algorithms = ["random_search", "bfs", "dfs_iter", "dfs_rec", "greedy_search (manh)", "greedy_search (eucl)", "a_star (manh)", "a_star (eucl)"]
        self.solver_map = {
            "random_search": solvers.random_search_solver,
            "bfs": solvers.bfs_solver,
            "dfs_iter": solvers.dfs_iterative_solver,
            "dfs_rec": solvers.dfs_recursive_solver,
            "greedy_search (manh)": partial(solvers.greedy_search_solver, metric="manhattan"),
            "greedy_search (eucl)": partial(solvers.greedy_search_solver, metric="euclidean"),
            "a_star (manh)": partial(solvers.a_star_solver, metric="manhattan"),
            "a_star (eucl)": partial(solvers.a_star_solver, metric="euclidean"),
        }

        # state
        self.sel_maze_idx = 0 
        self.sel_algo_idx = 0
        self.state = "MENU"
        self.batch_size = 0 # number of steps to process per frame in visualization (at the start)

        pygame.key.set_repeat(200, 50) # enable key repeat
        pygame.mouse.set_visible(False) # hide mouse cursor

    def draw_text(self, text, x, y, color=None, size=24, bold=False, align="left"):
        """
        params:
            text: string to render
            x, y: position on screen
            color: text color (default: self.COLOR_TEXT)
            size: font size (default: 24)
            bold: whether to use bold font (default: False)
            align: text alignment ("left", "center", "right")

        return:
            rect: pygame.Rect object with size and position of rendered text
        """
        if color is None: color = self.COLOR_TEXT
        font = pygame.font.SysFont('Arial', int(size * (self.win_h / 1080)), bold=bold) # dynamically scale font size based on screen height
        img = font.render(text, True, color) # make text to image
        text_width = img.get_width()

        if align == "center":
            x = x - text_width // 2
        elif align == "right":
            x = x - text_width
        else: 
            x = x

        self.screen.blit(img, (x, y))
        return img.get_rect(topleft=(x, y)) # return size and position of rendered text

    def show_menu(self):
        self.screen.fill(self.COLOR_BG)
        center_x = self.win_w // 2 # dynamic center
        
        # for better layout of maze and algorithm selection
        left_column_axis = self.win_w // 4
        right_column_axis = self.win_w * 3 // 4 

        # just draw texts in menu
        self.draw_text("MAZE SOLVER MENU", center_x, self.win_h * 0.1, size=60, bold=True, align="center")
        self.draw_text("1. Select Maze (Up/Down):", left_column_axis + 100, self.win_h * 0.25, color=self.COLOR_SOLUTION, size=32, align="center")
        self.draw_text("2. Select Algorithm (Left/Right):", right_column_axis - 100, self.win_h * 0.25, color=self.COLOR_SOLUTION, size=32, align="center")

        start_y = int(self.win_h * 0.32)

        # maze selection
        for i in range(len(self.maze_files)):
            file_name = self.maze_files[i]
            # highlight the selected maze and others in normal color
            color = self.COLOR_HIGHLIGHT if i == self.sel_maze_idx else self.COLOR_TEXT
            # add a prefix to indicate selection
            prefix = "> " if i == self.sel_maze_idx else "  "
            # draw the maze name with appropriate color and prefix
            self.draw_text(f"{prefix}{file_name}", left_column_axis + 100, start_y + (i * 35), color=color, size=28, align="center")

        # algorithm selection
        for i, a in enumerate(self.algorithms):
            # highlight the selected algorithm and others in normal color
            color = self.COLOR_HIGHLIGHT if i == self.sel_algo_idx else self.COLOR_TEXT
            # add a prefix to indicate selection
            prefix = "> " if i == self.sel_algo_idx else "  "
            # draw the algorithm name with appropriate color and prefix
            self.draw_text(f"{prefix}{a.upper()}", right_column_axis - 100, start_y + (i * 45), color=color, size=30, align="center")

        self.draw_text("Press SPACE or ENTER to Start | ESC to Quit", center_x, self.win_h * 0.85, size=35, align="center")
        pygame.display.flip()

    def setup_visualization(self):
        m_name = self.maze_files[self.sel_maze_idx] # selected maze
        a_name = self.algorithms[self.sel_algo_idx] # selected algorithm
        
        full_path = self.dataset_path / f"{m_name}.txt" # construct full path to the maze file
        maze, start, end = load_maze(full_path) # load maze

        # store maze and parameters for visualization
        self.maze, self.start, self.end = maze, start, end
        self.rows, self.cols = len(maze), len(maze[0])
        self.current_algo_name = a_name
        
        # dynamic cell size and offsets to center the maze on screen
        self.cell_size = max(1, min(self.win_w // self.cols, self.win_h // self.rows))
        self.offset_x = (self.win_w - (self.cols * self.cell_size)) // 2
        self.offset_y = (self.win_h - (self.rows * self.cell_size)) // 2
        
        solver_func = self.solver_map[a_name] # set the solver
        self.gen = solver_func(maze, start, end) # get the generator
        self.viz_state = (set(), [], []) # visited, frontier, solution
        self.found = False # found flag

        self.last_visited = set()
        self.last_frontier = []

        self.static_background = pygame.Surface((self.win_w, self.win_h))
        self.static_background.fill(self.COLOR_BG)
        
        for y, row in enumerate(self.maze):
            for x, char in enumerate(row):
                rect = (self.offset_x + x * self.cell_size, 
                        self.offset_y + y * self.cell_size, 
                        self.cell_size, self.cell_size)
                if char == 'X':
                    pygame.draw.rect(self.static_background, self.COLOR_WALL, rect)
                else:
                    pygame.draw.rect(self.static_background, self.COLOR_PATH, rect)
                
                if self.cell_size > 5:
                    pygame.draw.rect(self.static_background, self.COLOR_GRID, rect, 1)
        
        self.screen.blit(self.static_background, (0, 0))
        pygame.display.flip()
        
    def draw_cell(self, pos, color):
        x, y = pos
        rect = (
            self.offset_x + x * self.cell_size, 
            self.offset_y + y * self.cell_size, 
            self.cell_size, self.cell_size
        )
        pygame.draw.rect(self.screen, color, rect)
        
        if self.cell_size > 5:
            pygame.draw.rect(self.screen, self.COLOR_GRID, rect, 1)

    def render_viz(self):
        visited, frontier, solution = self.viz_state # unpack visualization state

        new_visited = visited - self.last_visited
        for pos in new_visited:
            self.draw_cell(pos, self.COLOR_VISITED)
        self.last_visited = visited.copy()

        for pos in self.last_frontier:
            self.draw_cell(pos, self.COLOR_VISITED)

        self.last_frontier = list(frontier)

        for pos in frontier:
            self.draw_cell(pos, self.COLOR_FRONTIER)

        if solution:
            for pos in solution:
                self.draw_cell(pos, self.COLOR_SOLUTION)

        self.draw_cell(self.start, self.COLOR_START)
        self.draw_cell(self.end, self.COLOR_END)
        
        # UI Overlay
        margin = 20
        bar_height = 40

        # set surface under text
        s = pygame.Surface((self.win_w, bar_height))
        s.set_alpha(60) # for maze visibility                   
        s.fill((0, 0, 0))
        self.screen.blit(s, (0, 0))

        if self.found:
            left_text = f"ALGO: {self.current_algo_name.upper()} | VISITED: {len(visited)} | SOLUTION LEN: {len(solution) - 1}"
            right_text = "FINISHED! Press ESC for Menu"
        else:
            left_text = f"ALGO: {self.current_algo_name.upper()} | VISITED: {len(visited)}"
            right_text = f"Press ESC to Cancel | +/- to Speed {self.batch_size}"
        
        # draw left and rigt text
        self.draw_text(left_text, margin, bar_height // 2 - 14, color=self.COLOR_TEXT, size=28, align="left")
        self.draw_text(right_text, self.win_w - margin, bar_height // 2 - 14, color=self.COLOR_TEXT, size=28, align="right")
        pygame.display.flip()

    def run(self):
        running = True
        while running:
            events = pygame.event.get()
            for event in events:
                
                # if you press a key
                if event.type == pygame.KEYDOWN:

                    # escape key to go back to menu or quit
                    if event.key == pygame.K_ESCAPE:
                        if self.state == "MENU": running = False
                        else: self.state = "MENU"

                    # if you are in menu, use arrow keys to select maze and algorithm, space/enter to start visualization
                    if self.state == "MENU":
                        self.batch_size = 0 # reset batch size when going back to menu
                        if event.key == pygame.K_UP: self.sel_maze_idx = (self.sel_maze_idx - 1) % len(self.maze_files)
                        if event.key == pygame.K_DOWN: self.sel_maze_idx = (self.sel_maze_idx + 1) % len(self.maze_files)
                        if event.key == pygame.K_LEFT: self.sel_algo_idx = (self.sel_algo_idx - 1) % len(self.algorithms)
                        if event.key == pygame.K_RIGHT: self.sel_algo_idx = (self.sel_algo_idx + 1) % len(self.algorithms)
                        if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                            self.setup_visualization()
                            self.state = "VISUALIZING"
                    
                    # if you are visualizing, use +/- to adjust speed of visualization
                    elif self.state == "VISUALIZING":
                        if event.key == pygame.K_PLUS or event.key == pygame.K_KP_PLUS:
                            self.batch_size += 1
                            if self.batch_size > 100: self.batch_size = 100 # max batch
                        if event.key == pygame.K_MINUS or event.key == pygame.K_KP_MINUS:
                            self.batch_size -= 1
                            if self.batch_size < 0: self.batch_size = 0 # min batch
            
            # menu
            if self.state == "MENU":
                self.show_menu()

            # visualization
            elif self.state == "VISUALIZING":
                if not self.found:
                    try:
                        # make batch_size steps of algorithm in one frame
                        for _ in range(self.batch_size):
                            self.viz_state = next(self.gen) # get next state from generator (yielded by solver)
                            if self.viz_state[2]: # if solution is not empty, we found the end
                                self.found = True
                                break
                    except StopIteration: # catch the break
                        self.found = True
                self.render_viz() # render visualization based on current state
                if self.found: self.state = "FINISHED" # finished flag
            elif self.state == "FINISHED":
                self.render_viz()

            self.clock.tick(60)

        pygame.quit()

if __name__ == "__main__":
    app = MazeApp()
    app.run()