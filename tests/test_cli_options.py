"""Numeric CLI options must arrive as ints, not strings."""

import re
import sys

import pytest

import cfonts.core
from cfonts.cli import main, parse_args
from cfonts.colors import TrueColorPen, _ensure_rgb
from cfonts.core import render


@pytest.fixture
def argv(monkeypatch):
    def _set(args):
        monkeypatch.setattr(sys, "argv", ["cfonts", *args])

    return _set


def test_line_height_is_coerced_to_int(argv):
    """-z 2 must give int 2, not str '2' (render does int arithmetic)."""
    argv(["-z", "2", "hi"])
    args = parse_args()
    assert args.line_height == 2
    assert isinstance(args.line_height, int)


def test_max_length_is_coerced_to_int(argv):
    """-m 10 must give int 10, not str '10' (render compares with >)."""
    argv(["-m", "10", "hi"])
    args = parse_args()
    assert args.max_length == 10
    assert isinstance(args.max_length, int)


def test_cli_gradient_four_colors_remainder(argv, capsys, monkeypatch):
    """4-color gradient must handle remainder > 1 (e.g. 'hi' width 12, rem 2)."""
    pen = TrueColorPen()
    monkeypatch.setattr(cfonts.core, "pen", pen)
    colors = ["red", "#f80", "green", "blue"]
    expected_opens = [pen.rgb_style(_ensure_rgb(c), False).open for c in colors]
    argv(
        [
            "hi",
            "--font",
            "block",
            "--gradient",
            ",".join(colors),
            "--transition-gradient",
            "--spaceless",
        ]
    )
    main()
    out = capsys.readouterr().out
    # Line 2 is the solid middle bar of 'H' so all stop columns are non-space.
    bar_line = out.splitlines()[2]
    positions = [bar_line.find(code) for code in expected_opens]
    assert positions[0] != -1
    assert positions == sorted(positions)


def test_render_gradient_four_colors_hostname(monkeypatch):
    """Issue #52 reproducer: block 'hostname' with 4-color transition gradient."""
    pen = TrueColorPen()
    monkeypatch.setattr(cfonts.core, "pen", pen)
    colors = ["red", "#f80", "green", "blue"]
    expected_opens = [pen.rgb_style(_ensure_rgb(c), False).open for c in colors]
    out = render(
        "hostname",
        font="block",
        gradient=colors,
        transition=True,
        size=(120, 40),
        space=False,
    )
    first_line = out.splitlines()[0]
    positions = [first_line.find(code) for code in expected_opens]
    assert positions[0] != -1
    assert positions == sorted(positions)


@pytest.mark.parametrize(
    "text,font,gradient,transition,expected_colors",
    [
        ("I", "block", "red,#f80,green,blue", True, ["red", "#f80", "blue"]),
        ("I", "tiny", "red,#f80,green,blue", True, ["red"]),
        ("I", "tiny", "red,green", False, ["red"]),
    ],
)
def test_cli_gradient_fewer_steps_than_stops(
    argv, capsys, monkeypatch, text, font, gradient, transition, expected_colors
):
    """Narrow glyphs with fewer columns than stops must not crash."""
    pen = TrueColorPen()
    monkeypatch.setattr(cfonts.core, "pen", pen)
    args = [text, "--font", font, "--gradient", gradient, "--spaceless"]
    if transition:
        args.append("--transition-gradient")
    argv(args)
    main()
    out = capsys.readouterr().out
    opens = re.findall(r"\x1b\[38;2;\d+;\d+;\d+m", out.splitlines()[0])
    assert opens == [pen.rgb_style(_ensure_rgb(c), False).open for c in expected_colors]
