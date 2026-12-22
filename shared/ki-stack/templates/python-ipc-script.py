from kipy import KiCad


def main() -> None:
    with KiCad() as kicad:
        print(kicad.get_version())
        board = kicad.get_board()
        print(f"board={board.name}")
        print(f"nets={len(board.get_nets())}")


if __name__ == "__main__":
    main()
