"""Run PRISM on a small example outside the 15 study puzzles."""
from solver import solve

if __name__ == "__main__":
    pairs = [
        {"input": [[1, 0, 3], [0, 0, 2]], "output": [[3, 0, 1], [2, 0, 0]]},
        {"input": [[5, 6, 0]], "output": [[0, 6, 5]]},
    ]
    query = [[0, 8, 3], [5, 0, 9]]
    result = solve(pairs, query)
    print("Examples used", result["examples"])
    print("Predicted grid", result["answer"])
    assert result["answer"] == [[3, 8, 0], [9, 0, 5]]
