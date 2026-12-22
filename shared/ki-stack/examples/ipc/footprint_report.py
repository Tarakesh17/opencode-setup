#!/usr/bin/env python3

from kipy import KiCad


def attr(obj, *names, default="-"):
    for name in names:
        value = getattr(obj, name, None)
        if value is not None:
            return value
    return default


def main() -> None:
    with KiCad() as kicad:
        board = kicad.get_board()
        footprints = list(board.get_footprints())
        print(f"board={board.name}")
        print(f"footprints={len(footprints)}")

        for index, fp in enumerate(footprints, start=1):
            ref = attr(fp, "reference", "ref", "name")
            value = attr(fp, "value")
            lib_id = attr(fp, "lib_id", "library_id", "footprint_id")
            position = attr(fp, "position", "pos")
            print(
                f"footprint[{index}] ref={ref} value={value} lib_id={lib_id} position={position}"
            )


if __name__ == "__main__":
    main()
