"""Render the profile's looping ASCII greeting."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 22)
WIDTH = 44
# Ten columns once {eye} is a single character.
DUCK = [
    "   __     ",
    " <({eye} )___ ",
    "  ( ._> / ",
    "   `---'  ",
]


def frame(step):
    """Duck swims in, says Coucou, bobs, then swims off."""
    travel = 18
    type_at = travel
    hold = 14
    leave = 18
    total_in = type_at + 6 + hold

    if step < travel:
        x = -10 + step * 2
        said = ""
        cursor = False
        phase = "in"
    elif step < type_at + 6:
        x = -10 + travel * 2
        said = "Coucou"[: step - type_at + 1]
        cursor = True
        phase = "type"
    elif step < total_in:
        x = -10 + travel * 2
        said = "Coucou"
        cursor = (step // 3) % 2 == 0
        phase = "hold"
    elif step < total_in + leave:
        gone = step - total_in
        x = -10 + travel * 2 + gone * 2
        said = "Coucou"
        cursor = False
        phase = "out"
    else:
        x = WIDTH + 4
        said = ""
        cursor = False
        phase = "empty"

    bob = 1 if phase == "hold" and (step // 2) % 2 else 0
    eye = "-" if phase == "hold" and step % 14 in (10, 11) else "o"
    duck = [row.format(eye=eye) for row in DUCK]
    # Equalize widths after formatting.
    duck_w = max(len(row) for row in duck)
    duck = [row.ljust(duck_w) for row in duck]

    # Keep a blank cursor cell so the word does not shift while it blinks.
    greeting = said + ("_" if cursor else " ")

    lines = [" " * WIDTH for _ in range(10)]
    chop = step % 2
    lines[8] = (("~ " if chop == 0 else " ~") * WIDTH)[:WIDTH]
    lines[9] = ((" ~" if chop == 0 else "~ ") * WIDTH)[:WIDTH]

    def stamp(text, left, top):
        if top < 0 or top >= len(lines) or not text:
            return
        row = list(lines[top])
        for i, ch in enumerate(text):
            col = left + i
            if 0 <= col < WIDTH and ch != " ":
                row[col] = ch
        lines[top] = "".join(row)

    top = 1 + bob
    if greeting:
        stamp(greeting, x + (duck_w - len(greeting)) // 2, top)
    for i, row in enumerate(duck):
        stamp(row, x, top + 2 + i)
    return lines


def frames():
    # travel 18 + type 6 + hold 14 + leave 18 + two empty beats
    count = 18 + 6 + 14 + 18 + 4
    return [frame(i) for i in range(count)]


def render(lines, fg, bg, wave_fg):
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    bbox = probe.textbbox((0, 0), "M", font=FONT)
    cw = bbox[2] - bbox[0]
    ch = bbox[3] - bbox[1]
    spacing = 6
    pad_x, pad_y = 28, 22
    img = Image.new("RGB", (pad_x * 2 + cw * WIDTH, pad_y * 2 + (ch + spacing) * len(lines) - spacing), bg)
    draw = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        color = wave_fg if i >= 7 else fg
        draw.text((pad_x, pad_y + i * (ch + spacing)), line, font=FONT, fill=color)
    return img


def save_gif(images, path):
    images[0].save(
        path,
        save_all=True,
        append_images=images[1:],
        duration=110,
        loop=0,
        optimize=True,
        disposal=2,
    )


def main():
    root = Path(__file__).resolve().parent
    scene = frames()
    themes = {
        "coucou-light.gif": ((0x2C, 0x26, 0x28), (0xF7, 0xF5, 0xF2), (0xB0, 0xA4, 0xA6)),
        "coucou-dark.gif": ((0xE8, 0xEA, 0xED), (0x0D, 0x11, 0x17), (0x6E, 0x76, 0x81)),
    }
    for name, (fg, bg, wave_fg) in themes.items():
        images = [render(lines, fg, bg, wave_fg) for lines in scene]
        save_gif(images, root / name)

    print(f"{len(scene)} frames")


if __name__ == "__main__":
    main()
