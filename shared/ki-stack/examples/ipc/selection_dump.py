#!/usr/bin/env python3

from kipy import KiCad


def main() -> None:
    with KiCad() as kicad:
        board = kicad.get_board()
        selection = list(board.get_selection())
        selection_text = board.get_selection_as_string()

        print(f"selection_count={len(selection)}")
        for index, item in enumerate(selection[:20], start=1):
            item_id = getattr(item, "id", None)
            item_type = type(item).__name__
            print(f"item[{index}] type={item_type} id={item_id}")

        print("selection_as_string_begin")
        print(selection_text)
        print("selection_as_string_end")


if __name__ == "__main__":
    main()
