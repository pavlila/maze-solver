def load_maze(filename):
    with open(filename, 'r') as f:
        lines = [line.rstrip('\n') for line in f] # read all lines and strip newlines

    lines = [line for line in lines if line.strip()]  # remove empty lines

    # last two lines contain start and end coords
    line_end = lines[-1]
    line_start = lines[-2]
    
    maze = [list(row) for row in lines[:-2]]

    def parse_coords(text):
        parts = text.replace(",", "").split()
        return int(parts[-2]), int(parts[-1])

    start = parse_coords(line_start)
    end = parse_coords(line_end)
    
    return maze, start, end