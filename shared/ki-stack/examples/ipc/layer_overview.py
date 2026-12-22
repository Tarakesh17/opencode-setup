#!/usr/bin/env python3

from kipy import KiCad


def main() -> None:
    with KiCad() as kicad:
        board = kicad.get_board()
        active_layer = board.get_active_layer()
        enabled_layers = list(board.get_enabled_layers())
        visible_layers = list(board.get_visible_layers())

        print(f"active_layer_id={active_layer}")
        print(f"active_layer_name={board.get_layer_name(active_layer)}")
        print(f"enabled_layer_count={len(enabled_layers)}")
        print(f"visible_layer_count={len(visible_layers)}")

        print("enabled_layers:")
        for layer in enabled_layers[:20]:
            print(f"  id={layer} name={board.get_layer_name(layer)}")

        print("visible_layers:")
        for layer in visible_layers[:20]:
            print(f"  id={layer} name={board.get_layer_name(layer)}")


if __name__ == "__main__":
    main()
