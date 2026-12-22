#!/usr/bin/env python3

from kipy import KiCad


def show_attr(obj, name: str, default: str = "-") -> str:
    value = getattr(obj, name, default)
    return str(value)


def main() -> None:
    with KiCad() as kicad:
        version = kicad.get_version()
        board = kicad.get_board()
        project = board.get_project()
        title = board.get_title_block_info()

        print(f"version={getattr(version, 'full_version', version)}")
        print(f"project_name={project.name}")
        print(f"project_path={project.path}")
        print(f"board_name={board.name}")
        print(f"nets={len(board.get_nets())}")
        print(f"footprints={len(board.get_footprints())}")
        print(f"tracks={len(board.get_tracks())}")
        print(f"vias={len(board.get_vias())}")
        print(f"zones={len(board.get_zones())}")
        print(f"text_items={len(board.get_text())}")
        print(f"title={show_attr(title, 'title')}")
        print(f"company={show_attr(title, 'company')}")

        nets = board.get_nets()
        for net in nets[:10]:
            print(f"net code={show_attr(net, 'code')} name={show_attr(net, 'name')}")


if __name__ == "__main__":
    main()
