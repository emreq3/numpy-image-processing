"""Generate all three tasks from the same original image."""
import argparse
from pathlib import Path
from common.io_utils import load_image
from image_processing.generate import generate_brightness, generate_negative, generate_blur

ROOT = Path(__file__).resolve().parent


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", choices=("all", "brightness", "negative", "box-blur"), default="all")
    parser.add_argument("--input", type=Path, default=ROOT / "images/cat_original.jpg")
    parser.add_argument("--output", type=Path, default=ROOT, help="Output root; section directories are created below it.")
    parser.add_argument("--benchmark", action="store_true", help="Run the equivalence-checked Box Blur benchmark instead.")
    args = parser.parse_args(argv)
    # Explicit relative paths also resolve against the repository, never the shell CWD.
    source = args.input if args.input.is_absolute() else ROOT / args.input
    output = args.output if args.output.is_absolute() else ROOT / args.output
    if args.benchmark:
        from image_processing.benchmark import run_benchmark
        run_benchmark(output / "03_box_blur/results")
        return
    image = load_image(source)
    print(f"Input: {source}; shape={image.shape}; dtype={image.dtype}")
    tasks = {"brightness": generate_brightness, "negative": generate_negative, "box-blur": generate_blur}
    for name, generate in tasks.items():
        if args.task in ("all", name):
            generate(image, output)
            print(f"Generated {name} results under {output}")


if __name__ == "__main__":
    main()
