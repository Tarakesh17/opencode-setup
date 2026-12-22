#!/usr/bin/env python3

import argparse

from kipy import KiCad


def main() -> None:
    parser = argparse.ArgumentParser(description="Save a copy of the current board")
    parser.add_argument("output", help="Destination .kicad_pcb path")
    parser.add_argument(
        "--include-project",
        action="store_true",
        help="Also save the project alongside the board",
    )
    args = parser.parse_args()

    with KiCad() as kicad:
        board = kicad.get_board()
        board.save_as(args.output, overwrite=True, include_project=args.include_project)
        print(f"saved_copy={args.output}")


if __name__ == "__main__":
    main()
