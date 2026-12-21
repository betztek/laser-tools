"""Write a single-file copy of the viewer with a model embedded in it.

    python -m boxgen.standalone cut-files/card-file-box/card-file-box.model.json out.html

The result opens straight from disk (no web server) and is what gets
published as the shareable viewer page.
"""

import sys
from pathlib import Path

VIEWER = Path(__file__).resolve().parent.parent / "viewer" / "index.html"


def write(model: Path, out: Path) -> None:
    data = model.read_text().replace("</", "<\\/")
    html = VIEWER.read_text().replace(
        "<!--MODEL-->", f'<script type="application/json" id="model">{data}</script>', 1)
    out.write_text(html)


def main():
    write(Path(sys.argv[1]), Path(sys.argv[2]))
    print(sys.argv[2])


if __name__ == "__main__":
    main()
