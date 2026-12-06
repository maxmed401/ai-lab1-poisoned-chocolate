"""Демонстраційна партія з фіксованим seed.

Запуск: python demo.py
"""

from __future__ import annotations

import random

from main import apply_move, initial_state, optimal_moves, legal_moves


def best_or_random(state):
    return random.choice(optimal_moves(state) or legal_moves(state))


def show(state, title):
    print(f"\n{title}")
    for y in range(len(state)):
        row = []
        for x in range(6):
            if (x, y) == (0, 0):
                row.append("X")
            elif x < state[y]:
                row.append(".")
            else:
                row.append(" ")
        print(" ".join(row))


def main() -> None:
    random.seed(7)
    state = initial_state()
    show(state, "Початкове поле (X — отрута, . — шоколад)")
    turn = 0
    while True:
        moves = legal_moves(state)
        if not moves:
            print("\nБезпечних ходів немає — гравець, що має ходити, програє.")
            break
        move = best_or_random(state)
        state = apply_move(state, *move)
        turn += 1
        show(state, f"Хід {turn}: обрано клітинку ({move[0] + 1}, {move[1] + 1})")
    print(f"\nПереміг {'перший' if turn % 2 == 1 else 'другий'} гравець "
          f"(зроблено {turn} безпечних ходів).")


if __name__ == "__main__":
    main()
