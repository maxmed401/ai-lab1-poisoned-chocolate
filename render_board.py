"""Малює ілюстрацію ігрового поля для звіту (без запуску GUI)."""

from __future__ import annotations

import os

from PIL import Image, ImageDraw

WIDTH, HEIGHT = 6, 5
CELL = 90
PAD = 30
HEADER = 70

CHOCOLATE = (124, 74, 33)
POISON = (185, 28, 28)
PLAYER = (37, 99, 235)
AI = (22, 163, 74)
BORDER = (245, 222, 179)
TEXT = (255, 255, 255)


def main() -> None:
    os.makedirs("images", exist_ok=True)
    img = Image.new("RGB", (WIDTH * CELL + PAD * 2, HEIGHT * CELL + PAD + HEADER), (31, 41, 55))
    draw = ImageDraw.Draw(img)
    draw.text((PAD, 20), "Poisoned Chocolate 6x5 — приклад партії", fill=(251, 191, 36))

    # Стан після двох ходів: гравець (2,1), комп'ютер (5,3)
    state = [6, 6, 3, 3, 3]
    owner = {}
    for iy in range(1, HEIGHT):
        for ix in range(2, WIDTH):
            owner[(ix, iy)] = PLAYER
    for iy in range(3, HEIGHT):
        for ix in range(5, WIDTH):
            owner[(ix, iy)] = AI

    for y in range(HEIGHT):
        for x in range(WIDTH):
            x0 = PAD + x * CELL
            y0 = HEADER + y * CELL
            if (x, y) == (0, 0):
                color, label = POISON, "X"
            elif (x, y) in owner:
                color, label = owner[(x, y)], "v"
            elif x < state[y]:
                color, label = CHOCOLATE, f"{x + 1},{y + 1}"
            else:
                color, label = (214, 211, 209), ""
            draw.rectangle([x0, y0, x0 + CELL - 4, y0 + CELL - 4], fill=color,
                           outline=BORDER, width=2)
            if label:
                draw.text((x0 + 28, y0 + 32), label, fill=TEXT)

    legend_y = HEADER + HEIGHT * CELL + 8
    draw.rectangle([PAD, legend_y, PAD + 22, legend_y + 22], fill=CHOCOLATE)
    draw.text((PAD + 30, legend_y + 4), "шоколад", fill=TEXT)
    draw.rectangle([PAD + 150, legend_y, PAD + 172, legend_y + 22], fill=PLAYER)
    draw.text((PAD + 180, legend_y + 4), "хід гравця", fill=TEXT)
    draw.rectangle([PAD + 320, legend_y, PAD + 342, legend_y + 22], fill=AI)
    draw.text((PAD + 350, legend_y + 4), "хід ШІ", fill=TEXT)
    draw.rectangle([PAD + 460, legend_y, PAD + 482, legend_y + 22], fill=POISON)
    draw.text((PAD + 490, legend_y + 4), "отрута", fill=TEXT)

    img.save("images/board_demo.png")
    print("images/board_demo.png")


if __name__ == "__main__":
    main()
