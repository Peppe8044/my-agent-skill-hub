"""Generate and validate RGBA pixel art without an editor or game engine."""
import argparse
import json
import re
import shutil
import sys
import warnings
from pathlib import Path
from tempfile import NamedTemporaryFile

MAX_SIDE = 4096


def positive(value):
    number = int(value)
    if not 1 <= number <= MAX_SIDE:
        raise argparse.ArgumentTypeError(f"expected an integer between 1 and {MAX_SIDE}")
    return number


def read_png(path, width, height, frames):
    from PIL import Image

    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        with Image.open(path, formats=["PNG"]) as image:
            if image.size != (width * frames, height):
                raise ValueError(f"expected {width * frames}x{height}, got {image.size}")
            if image.mode != "RGBA" or image.n_frames != 1:
                raise ValueError("expected a static RGBA PNG")
            image.verify()

    with Image.open(path, formats=["PNG"]) as image:
        alpha = image.getchannel("A")
        for index in range(frames):
            left = index * width
            minimum, maximum = alpha.crop((left, 0, left + width, height)).getextrema()
            if minimum != 0 or maximum == 0:
                raise ValueError(f"frame {index + 1} needs transparent and visible pixels")
        return image.copy()


def save_png(image, path):
    if path.suffix.lower() != ".png":
        raise ValueError("output filename must end in .png")
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        staged = Path(temp.name)
    try:
        image.save(staged, format="PNG")
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)


def render(source, palette_path):
    from PIL import Image

    palette = json.loads(palette_path.read_text(encoding="utf-8"))
    if not isinstance(palette, dict) or not all(
        len(key) == 1 and isinstance(color, str) and re.fullmatch(r"#[0-9a-fA-F]{8}", color)
        for key, color in palette.items()
    ):
        raise ValueError("palette must map single characters to #RRGGBBAA colors")
    colors = {key: tuple(bytes.fromhex(color[1:])) for key, color in palette.items()}
    colors["."] = (0, 0, 0, 0)
    rows = source.read_text(encoding="utf-8").splitlines()
    if not rows or not 1 <= len(rows[0]) <= MAX_SIDE or len(rows) > MAX_SIDE:
        raise ValueError("invalid canvas dimensions")
    if any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("pixel rows must have equal width")
    image = Image.new("RGBA", (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        for x, key in enumerate(row):
            if key not in colors:
                raise ValueError(f"unknown palette character {key!r} at ({x}, {y})")
            image.putpixel((x, y), colors[key])
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="report tools on PATH and Pillow version")
    draw = commands.add_parser("render", help="render a text grid with a JSON palette")
    draw.add_argument("source", type=Path)
    draw.add_argument("--palette", type=Path, required=True)
    draw.add_argument("--out", type=Path, required=True)
    pack = commands.add_parser("pack", help="join same-size RGBA frames horizontally")
    pack.add_argument("inputs", type=Path, nargs="+")
    pack.add_argument("--out", type=Path, required=True)
    validate = commands.add_parser("validate", help="validate a sprite or horizontal strip")
    validate.add_argument("input", type=Path)
    validate.add_argument("--frames", type=positive, default=1)
    for command in (pack, validate):
        command.add_argument("--width", type=positive, required=True, help="frame width")
        command.add_argument("--height", type=positive, required=True, help="frame height")
    args = parser.parse_args()
    if args.command == "doctor":
        from importlib.metadata import PackageNotFoundError, version

        for editor in ("libresprite", "aseprite"):
            print(f"{editor}: {shutil.which(editor) or 'not on PATH'}")
        try:
            print(f"Pillow: {version('Pillow')}")
        except PackageNotFoundError:
            print("Pillow: not installed")
        return 0

    try:
        from PIL import Image
    except ImportError:
        print("pixel-art: install the pinned Pillow dependency", file=sys.stderr)
        return 1

    try:
        if args.command == "render":
            save_png(render(args.source, args.palette), args.out)
            return 0
        count = len(args.inputs) if args.command == "pack" else args.frames
        if args.width * count > MAX_SIDE:
            raise ValueError(f"sheet width exceeds {MAX_SIDE} pixels")
        if args.command == "pack":
            sheet = Image.new("RGBA", (args.width * count, args.height))
            for index, path in enumerate(args.inputs):
                sheet.paste(read_png(path, args.width, args.height, 1), (index * args.width, 0))
            save_png(sheet, args.out)
        else:
            image = read_png(args.input, args.width, args.height, count)
            print(f"OK {args.input.name}: {image.width}x{image.height}, RGBA, {count} frame(s)")
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError,
            Image.DecompressionBombWarning) as error:
        print(f"pixel-art: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
