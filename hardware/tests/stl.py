"""Helpers that export OpenSCAD geometry to ASCII STL and measure it."""
from __future__ import annotations

import pathlib
import subprocess
import tempfile
from collections import Counter

Vec = tuple[float, float, float]
Tri = tuple[Vec, Vec, Vec]

HARDWARE = pathlib.Path(__file__).resolve().parent.parent
PART_FILES = ("body", "partition", "face", "assembly")


def export_expr(expr: str, out: pathlib.Path, defines: dict[str, str] | None = None) -> None:
    """Render an OpenSCAD expression to an ASCII STL file.

    Defines are appended after the params include, so they override its values.
    """
    lines = [f"include <{HARDWARE / 'params.scad'}>"]
    for name in PART_FILES:
        path = HARDWARE / f"{name}.scad"
        if path.exists():
            lines.append(f"use <{path}>")
    for key, value in (defines or {}).items():
        lines.append(f"{key} = {value};")
    lines.append(expr)
    with tempfile.TemporaryDirectory() as tmp:
        wrapper = pathlib.Path(tmp) / "wrapper.scad"
        wrapper.write_text("\n".join(lines) + "\n")
        result = subprocess.run(
            ["openscad", "-o", str(out), "--export-format", "asciistl", str(wrapper)],
            capture_output=True,
            text=True,
        )
    if result.returncode != 0:
        raise RuntimeError(f"openscad failed: {result.stderr}")


def read_stl(path: pathlib.Path) -> list[Tri]:
    verts: list[Vec] = []
    for line in pathlib.Path(path).read_text().splitlines():
        parts = line.split()
        if parts and parts[0] == "vertex":
            verts.append((float(parts[1]), float(parts[2]), float(parts[3])))
    return [(verts[i], verts[i + 1], verts[i + 2]) for i in range(0, len(verts), 3)]


def bbox(tris: list[Tri]) -> tuple[Vec, Vec]:
    pts = [v for tri in tris for v in tri]
    lo = tuple(min(p[i] for p in pts) for i in range(3))
    hi = tuple(max(p[i] for p in pts) for i in range(3))
    return lo, hi


def volume(tris: list[Tri]) -> float:
    total = 0.0
    for a, b, c in tris:
        cx = b[1] * c[2] - b[2] * c[1]
        cy = b[2] * c[0] - b[0] * c[2]
        cz = b[0] * c[1] - b[1] * c[0]
        total += a[0] * cx + a[1] * cy + a[2] * cz
    return abs(total) / 6.0


def is_watertight(tris: list[Tri]) -> bool:
    def key(v: Vec) -> Vec:
        return (round(v[0], 5), round(v[1], 5), round(v[2], 5))

    edges: Counter = Counter()
    for a, b, c in tris:
        for p, q in ((a, b), (b, c), (c, a)):
            edges[frozenset((key(p), key(q)))] += 1
    return bool(edges) and all(n == 2 for n in edges.values())
