#!/usr/bin/env python3

import argparse

from kipy import KiCad


def main() -> None:
    parser = argparse.ArgumentParser(description="Update the current board title block")
    parser.add_argument("--title", required=True, help="New board title")
    parser.add_argument("--company", default=None, help="Optional new company name")
    parser.add_argument("--comment1", default=None, help="Optional comment 1")
    parser.add_argument(
        "--message", default="Update title block", help="Undo/redo commit message"
    )
    args = parser.parse_args()

    with KiCad() as kicad:
        board = kicad.get_board()
        commit = board.begin_commit()

        try:
            title_block = board.get_title_block_info()
            title_block.title = args.title
            if args.company is not None and hasattr(title_block, "company"):
                title_block.company = args.company
            if args.comment1 is not None and hasattr(title_block, "comment1"):
                title_block.comment1 = args.comment1

            board.set_title_block_info(title_block)
            board.push_commit(commit, args.message)
            board.save()
            print("title_block_updated=ok")
        except Exception:
            board.drop_commit(commit)
            raise


if __name__ == "__main__":
    main()
