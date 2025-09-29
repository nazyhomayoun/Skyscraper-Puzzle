import tkinter as tk
import argparse

from map_reader import map_reader
from graphics import SkyscraperPuzzleGUI
from CSP import CSP
from Solver import Solver


def longest_increasing_sequence(arr):
    """Find the length of the longest increasing sequence starting from the beginning."""
    length = 1
    max_value = arr[0]
    for i in range(1, len(arr)):
        if arr[i] > max_value:
            length += 1
            max_value = arr[i]
    return length


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Skyscraper Puzzle Solver")
    parser.add_argument(
        "-m", "--map", type=int, choices=[i for i in range(3, 100)],
        help="Map size must be between 3 and 99."
    )
    parser.add_argument(
        "-lcv", "--lcv", action="store_true",
        help="Enable Least Constraining Value (LCV) heuristic."
    )
    parser.add_argument(
        "-mrv", "--mrv", action="store_true",
        help="Enable Minimum Remaining Values (MRV) heuristic."
    )
    parser.add_argument(
        "-MAC", "--maintaining_arc_consistency", action="store_true",
        help="Enable Maintaining Arc Consistency (MAC) heuristic."
    )
    args = parser.parse_args()

    clues = map_reader(args.map)  
    grid_size = len(clues[0])

    csp = CSP()

    for row in range(1, grid_size + 1):
        for col in range(1, grid_size + 1):
            variable_name = (row, col)
            domain = list(range(1, grid_size + 1))
            csp.add_variable(variable_name, domain)

    def unique_constraint(*args):
        return None not in args and len(args) == len(set(args))

    for i in range(1, grid_size + 1):
        csp.add_constraint(unique_constraint, [(i, j) for j in range(1, grid_size + 1)])  # Row uniqueness
        csp.add_constraint(unique_constraint, [(j, i) for j in range(1, grid_size + 1)])  # Column uniqueness

    def create_visibility_constraint(clue_value):
        def constraint(*args):
            if None in args:
                return True  
            return longest_increasing_sequence(args) == clue_value
        return constraint

    def get_clue_variables(direction, index, size):
        if direction == "top":
            return [(j + 1, index + 1) for j in range(size)]
        elif direction == "bottom":
            return [(size - j, index + 1) for j in range(size)]
        elif direction == "left":
            return [(index + 1, j + 1) for j in range(size)]
        elif direction == "right":
            return [(index + 1, size - j) for j in range(size)]

    for direction, clue_list in zip(["top", "bottom", "left", "right"], clues):
        for index, clue_value in enumerate(clue_list):
            if clue_value == 0:
                continue  
            vars_in_clue = get_clue_variables(direction, index, grid_size)
            csp.add_constraint(create_visibility_constraint(clue_value), vars_in_clue)

    # Initialize GUI
    root = tk.Tk()
    root.title("Skyscraper Puzzle")
    root.geometry(f"600x700+{root.winfo_screenwidth()//2 - 300}+{root.winfo_screenheight()//2 - 350}")

    solver = Solver(csp, args.lcv, args.mrv, args.maintaining_arc_consistency)
    puzzle = SkyscraperPuzzleGUI(root, grid_size, solver)

    # Add clues to GUI
    for j in range(1, grid_size + 1):
        puzzle.add_clue(0, j, clues[0][j - 1], "down")  # Top clues
        puzzle.add_clue(grid_size + 1, j, clues[1][j - 1], "up")  # Bottom clues
    for i in range(1, grid_size + 1):
        puzzle.add_clue(i, 0, clues[2][i - 1], "right")  # Left clues
        puzzle.add_clue(i, grid_size + 1, clues[3][i - 1], "left")  # Right clues

    root.mainloop()
