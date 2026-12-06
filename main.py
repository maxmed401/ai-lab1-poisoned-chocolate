"""Лабораторна робота №1. Логічна гра «Poisoned Chocolate».

Дисципліна: «Системи штучного інтелекту»
Студент: Кулинич Дмитро Андрійович, група КН-2528Б

Правила: шоколадна плитка 6x5, отруєна клітинка — верхня ліва (0, 0).
Хід — вибрати клітинку (x, y); гравець з'їдає її та всі клітинки праворуч
і нижче. Хто з'їв отруєну клітинку — програє.

Комп'ютер грає алгоритмом мінімаксу з повним перебором станів
(простір станів плитки 6x5 — скінченний і малий, тому пошук точний),
а рівень складності задає ймовірність випадкового ходу.

Запуск:
    python main.py              # графічний інтерфейс
    python main.py --cli 200    # 200 партій «випадковий гравець проти ШІ»
    python main.py --selfplay 50
"""

from __future__ import annotations

import argparse
import random
import sys
from functools import lru_cache

WIDTH = 6
HEIGHT = 5
POISON = (0, 0)

CHOCOLATE = 0
PLAYER = 1
AI = 2
POISON_CELL = 3

DIFFICULTY_BLUNDER = {
    "easy": 0.40,
    "medium": 0.15,
    "hard": 0.0,
}


# --------------------------------------------------------------------------
# Модель гри
# --------------------------------------------------------------------------
def initial_state() -> tuple[int, ...]:
    """Стан — довжини рядків (зверху вниз). Початково всі клітинки цілі."""
    return (WIDTH,) * HEIGHT


def safe_cells(state: tuple[int, ...]) -> int:
    """Кількість безпечних (не отруєних) клітинок, що залишились."""
    return sum(state) - 1


def legal_moves(state: tuple[int, ...]) -> list[tuple[int, int]]:
    """Безпечні ходи: усі клітинки, крім отруєної."""
    moves = []
    for y, length in enumerate(state):
        for x in range(length):
            if (x, y) != POISON:
                moves.append((x, y))
    return moves


def apply_move(state: tuple[int, ...], x: int, y: int) -> tuple[int, ...]:
    """Застосувати хід: відрізати все праворуч і нижче від (x, y)."""
    rows = list(state)
    for iy in range(y, HEIGHT):
        if rows[iy] > x:
            rows[iy] = x
    return tuple(rows)


@lru_cache(maxsize=None)
def is_winning(state: tuple[int, ...]) -> bool:
    """Чи може гравець, який зараз ходить, гарантовано виграти?

    Програє той, хто змушений з'їсти отруєну клітинку, тому стан,
    у якому безпечних клітинок немає, є програшним для того, хто ходить.
    """
    if safe_cells(state) == 0:
        return False
    for move in legal_moves(state):
        if not is_winning(apply_move(state, *move)):
            return True
    return False


def optimal_moves(state: tuple[int, ...]) -> list[tuple[int, int]]:
    """Усі ходи, що ведуть до гарантованої перемоги (якщо вони є)."""
    return [
        move
        for move in legal_moves(state)
        if not is_winning(apply_move(state, *move))
    ]


def ai_choose(state: tuple[int, ...], difficulty: str = "medium") -> tuple[int, int] | None:
    """Вибір ходу комп'ютера.

    ``None`` означає, що безпечних ходів немає і комп'ютер змушений
    з'їсти отруєну клітинку (тобто програє).
    """
    moves = legal_moves(state)
    if not moves:
        return None

    rnd = random.random()
    if rnd < DIFFICULTY_BLUNDER.get(difficulty, 0.15):
        return random.choice(moves)

    winning = optimal_moves(state)
    return random.choice(winning or moves)


# --------------------------------------------------------------------------
# Консольні режими (для перевірки та демонстрації)
# --------------------------------------------------------------------------
def _random_safe_move(state: tuple[int, ...], skill: float) -> tuple[int, int]:
    """Гравець-людина: з імовірністю skill грає оптимально."""
    moves = legal_moves(state)
    if not moves:
        raise ValueError("Немає безпечних ходів")
    if random.random() < skill:
        return random.choice(optimal_moves(state) or moves)
    return random.choice(moves)


def simulate_game(player_skill: float, difficulty: str) -> str:
    """Одна партія. Повертає 'player' або 'ai' — переможця."""
    state = initial_state()
    turn = "player"
    while True:
        if turn == "player":
            moves = legal_moves(state)
            if not moves:
                return "ai"  # гравець змушений з'їсти отруту
            state = apply_move(state, *_random_safe_move(state, player_skill))
            turn = "ai"
        else:
            move = ai_choose(state, difficulty)
            if move is None:
                return "player"  # комп'ютер змушений з'їсти отруту
            state = apply_move(state, *move)
            turn = "player"


def run_cli(games: int, difficulty: str, player_skill: float) -> None:
    wins = {"player": 0, "ai": 0}
    for _ in range(games):
        wins[simulate_game(player_skill, difficulty)] += 1
    total = sum(wins.values())
    print(f"Партій: {total}, складність ШІ: {difficulty}, "
          f"майстерність гравця: {player_skill:.0%}")
    print(f"  перемог гравця: {wins['player']} ({wins['player'] / total:.1%})")
    print(f"  перемог ШІ:     {wins['ai']} ({wins['ai'] / total:.1%})")


def run_selfplay(games: int) -> None:
    """ШІ проти ШІ: перевірка коректності повного перебору.

    Другий гравець грає випадково, перший — оптимально. Якщо евристика
    та модель ходів правильні, оптимальний гравець має вигравати завжди.
    """
    first_wins = 0
    for _ in range(games):
        state = initial_state()
        turn = 0
        while True:
            moves = legal_moves(state)
            if not moves:
                break
            if turn == 0:
                move = random.choice(optimal_moves(state) or moves)
            else:
                move = random.choice(moves)
            state = apply_move(state, *move)
            turn ^= 1
        # Хід робить той, у кого немає безпечних ходів -> він програє
        first_wins += 1 if turn == 1 else 0
    print(f"Партій: {games}, оптимальний перший гравець виграв: {first_wins} "
          f"({first_wins / games:.1%})")


# --------------------------------------------------------------------------
# Графічний інтерфейс
# --------------------------------------------------------------------------
def run_gui(difficulty: str = "medium") -> None:
    try:
        import tkinter as tk
        from tkinter import font as tkfont
    except Exception as exc:  # pragma: no cover
        print("Tkinter недоступний:", exc)
        sys.exit(1)

    COLORS = {
        CHOCOLATE: "#7c4a21",
        PLAYER: "#2563eb",
        AI: "#16a34a",
        POISON_CELL: "#b91c1c",
    }
    TEXT_COLORS = {CHOCOLATE: "#f5deb3", PLAYER: "#ffffff",
                   AI: "#ffffff", POISON_CELL: "#ffffff"}

    class ChocolateApp(tk.Tk):
        def __init__(self) -> None:
            super().__init__()
            self.title("Poisoned Chocolate — ЛР1, Кулинич Д. А.")
            self.geometry("680x580")
            self.minsize(560, 500)
            self.configure(bg="#1f2937")

            self.difficulty = tk.StringVar(value=difficulty)
            self.state = initial_state()
            self.owner = [[CHOCOLATE] * WIDTH for _ in range(HEIGHT)]
            self.owner[POISON[1]][POISON[0]] = POISON_CELL
            self.player_turn = True
            self.game_over = False
            self.move_no = 0
            self.buttons: dict[tuple[int, int], tk.Button] = {}

            self._build()

        def _build(self) -> None:
            head = tk.Frame(self, bg="#111827")
            head.pack(fill="x")
            tk.Label(
                head, text="Poisoned Chocolate", bg="#111827", fg="#fbbf24",
                font=("Segoe UI", 18, "bold"),
            ).pack(side="left", padx=14, pady=10)
            tk.Label(
                head, text="ЛР1 · Кулинич Дмитро Андрійович · КН-2528Б",
                bg="#111827", fg="#9ca3af", font=("Segoe UI", 9),
            ).pack(side="right", padx=14)

            self.status = tk.Label(
                self, text="Ваш хід", bg="#1f2937", fg="#e5e7eb",
                font=("Segoe UI", 14, "bold"),
            )
            self.status.pack(pady=8)

            board = tk.Frame(self, bg="#1f2937")
            board.pack(pady=4)
            for y in range(HEIGHT):
                for x in range(WIDTH):
                    btn = tk.Button(
                        board, width=5, height=2, bd=2, relief="ridge",
                        font=("Segoe UI", 10, "bold"),
                        command=lambda x=x, y=y: self.on_cell(x, y),
                    )
                    btn.grid(row=y, column=x, padx=2, pady=2, sticky="nsew")
                    self.buttons[(x, y)] = btn
            for x in range(WIDTH):
                board.grid_columnconfigure(x, weight=1)
            for y in range(HEIGHT):
                board.grid_rowconfigure(y, weight=1)

            panel = tk.Frame(self, bg="#1f2937")
            panel.pack(pady=10)

            tk.Button(
                panel, text="Нова гра", bg="#374151", fg="white",
                font=("Segoe UI", 10, "bold"), command=self.new_game,
            ).grid(row=0, column=0, padx=4)

            tk.Button(
                panel, text="Підказка", bg="#374151", fg="white",
                font=("Segoe UI", 10, "bold"), command=self.hint,
            ).grid(row=0, column=1, padx=4)

            tk.Button(
                panel, text="Автохід", bg="#374151", fg="white",
                font=("Segoe UI", 10, "bold"), command=self.auto_move,
            ).grid(row=0, column=2, padx=4)

            diff = tk.Frame(self, bg="#1f2937")
            diff.pack(pady=2)
            tk.Label(diff, text="Складність ШІ:", bg="#1f2937", fg="#9ca3af",
                     font=("Segoe UI", 9)).pack(side="left", padx=6)
            for value, label in (("easy", "легка"), ("medium", "середня"), ("hard", "складна")):
                tk.Radiobutton(
                    diff, text=label, value=value, variable=self.difficulty,
                    bg="#1f2937", fg="#e5e7eb", selectcolor="#374151",
                    activebackground="#1f2937", activeforeground="white",
                    font=("Segoe UI", 9), command=self.new_game,
                ).pack(side="left", padx=4)

            self.hint_label = tk.Label(
                self, text="Отруєна клітинка — червона. Хто її з'їсть, той програє.",
                bg="#1f2937", fg="#9ca3af", font=("Segoe UI", 9),
            )
            self.hint_label.pack(pady=6)
            self._refresh()

        def new_game(self) -> None:
            self.state = initial_state()
            self.owner = [[CHOCOLATE] * WIDTH for _ in range(HEIGHT)]
            self.owner[POISON[1]][POISON[0]] = POISON_CELL
            self.player_turn = True
            self.game_over = False
            self.move_no = 0
            self.hint_label.config(text="Отруєна клітинка — червона. Хто її з'їсть, той програє.")
            self._refresh()
            self.status.config(text="Ваш хід", fg="#e5e7eb")

        def _paint(self, x: int, y: int, who: int) -> None:
            """Позначити всі клітинки, які з'їдає хід (x, y)."""
            for iy in range(y, HEIGHT):
                for ix in range(x, WIDTH):
                    if self.owner[iy][ix] == CHOCOLATE:
                        self.owner[iy][ix] = who

        def _refresh(self) -> None:
            for (x, y), btn in self.buttons.items():
                owner = self.owner[y][x]
                color = COLORS[owner]
                btn.configure(bg=color, fg=TEXT_COLORS[owner],
                              activebackground=color,
                              state="normal" if (self.player_turn and not self.game_over
                                                 and owner == CHOCOLATE) else "disabled")
                if owner == POISON_CELL:
                    btn.configure(text="☠", disabledforeground="#ffffff")
                elif owner == CHOCOLATE:
                    btn.configure(text=f"{x + 1},{y + 1}", disabledforeground="#d6c6b0")
                else:
                    btn.configure(text="✓", disabledforeground=TEXT_COLORS[owner])

        def on_cell(self, x: int, y: int) -> None:
            if self.game_over or not self.player_turn:
                return
            if self.owner[y][x] != CHOCOLATE:
                return
            if (x, y) == POISON:
                self.owner[y][x] = POISON_CELL
                self.game_over = True
                self.status.config(text="Ви з'їли отруєну клітинку — поразка", fg="#f87171")
                self._refresh()
                return

            self._paint(x, y, PLAYER)
            self.state = apply_move(self.state, x, y)
            self.move_no += 1
            if safe_cells(self.state) == 0:
                self.game_over = True
                self.status.config(text="Комп'ютеру нема чого ходити — ви перемогли!", fg="#34d399")
                self._refresh()
                return

            self.player_turn = False
            self.status.config(text="Хід комп'ютера…", fg="#fbbf24")
            self._refresh()
            self.after(350, self.ai_move)

        def ai_move(self) -> None:
            if self.game_over:
                return
            move = ai_choose(self.state, self.difficulty.get())
            if move is None:
                self.game_over = True
                self.status.config(text="Комп'ютер змушений з'їсти отруту — ви перемогли!", fg="#34d399")
                self._refresh()
                return

            x, y = move
            self._paint(x, y, AI)
            self.state = apply_move(self.state, x, y)
            self.move_no += 1
            self.player_turn = True
            if safe_cells(self.state) == 0:
                self.game_over = True
                self.status.config(text="Вам нема чого ходити — комп'ютер переміг", fg="#f87171")
            else:
                self.status.config(text="Ваш хід", fg="#e5e7eb")
            self._refresh()

        def hint(self) -> None:
            if self.game_over or not self.player_turn:
                return
            moves = optimal_moves(self.state)
            if moves:
                x, y = moves[0]
                self.hint_label.config(
                    text=f"Підказка: оптимальний хід — клітинка ({x + 1}, {y + 1})",
                    fg="#fbbf24")
            else:
                self.hint_label.config(text="Позиція програшна: будь-який хід веде до поразки",
                                       fg="#f87171")

        def auto_move(self) -> None:
            if self.game_over or not self.player_turn:
                return
            moves = optimal_moves(self.state)
            if not moves:
                return
            x, y = moves[0]
            self.on_cell(x, y)

    ChocolateApp().mainloop()


def main() -> None:
    parser = argparse.ArgumentParser(description="Poisoned Chocolate — ЛР1")
    parser.add_argument("--cli", type=int, metavar="N",
                        help="зіграти N партій у консолі (випадковий гравець проти ШІ)")
    parser.add_argument("--selfplay", type=int, metavar="N",
                        help="N партій оптимальний ШІ проти випадкового")
    parser.add_argument("--difficulty", choices=list(DIFFICULTY_BLUNDER),
                        default="medium")
    parser.add_argument("--skill", type=float, default=0.5,
                        help="частка оптимальних ходів гравця (0..1)")
    args = parser.parse_args()

    if args.cli:
        run_cli(args.cli, args.difficulty, args.skill)
    elif args.selfplay:
        run_selfplay(args.selfplay)
    else:
        run_gui(args.difficulty)


if __name__ == "__main__":
    main()
