#!/usr/bin/env python3

from kipy import KiCad


def main() -> None:
    with KiCad() as kicad:
        version = kicad.get_version()
        print(f"Connected to KiCad {getattr(version, 'full_version', version)}")


if __name__ == "__main__":
    main()
