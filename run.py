"""python run.py                 build the galaxy
python run.py --draft "..."   see where an unpublished caption lands"""
import argparse

from rich.console import Console

import embed
import load
import themes
import voice

STEPS = [("Loading captions.csv", load.run), ("Embedding", embed.run),
         ("Finding themes", themes.run), ("Voiceprint", voice.run)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--draft", help="an unpublished caption")
    args = parser.parse_args()
    console = Console()
    for n, (label, step) in enumerate(STEPS, 1):
        with console.status(f"Step {n}/{len(STEPS)}: {label}..."):
            result = step()
        console.print(f"[green]done[/] {n}/{len(STEPS)} {label}: {result}", highlight=False)
    if args.draft:
        from draft import place
        place(args.draft)


if __name__ == "__main__":
    main()