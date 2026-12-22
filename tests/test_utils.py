# -*- coding: utf-8 -*-
"""Test utility functions"""
import re

import pytest
from cfonts.colors import (
    AnsiPen,
    TrueColorPen,
    _ensure_rgb,
    get_closest,
    hex_to_rgb,
    hsv_to_rgb,
    rgb_to_hex,
    rgb_to_hsv,
)
from cfonts.core import add_line, align_text, char_length, clean_input, colorize


def test_add_line_single_font():
    text = ["line1", "line2"]

    assert add_line(text[:], [""], 0) == text + [""]
    assert add_line(text[:], [""], 1) == text + [""] * 2
    assert add_line(text[:], [""], 5) == text + [""] * 6


def test_add_line_multi_font():
    text = [",-, ,-,", "|-| |-}", "| | |_}"]

    assert add_line(text[:], [""] * 3, 0) == text + [""] * 3
    assert add_line(text[:], [""] * 3, 1) == text + [""] * 4
    assert add_line(text[:], [""] * 3, 10) == text + [""] * 13


def test_char_length():
    text_1 = [""]
    text_2 = ["", "  "]
    text_3 = ["      ", ""]
    text_4 = ["", "   ", ""]
    text_5 = [" ", "", "        ", "", "            ", " "]

    assert (char_length(text_1, 0)) == 0
    assert (char_length(text_2, 0)) == 2
    assert (char_length(text_3, 0)) == 6
    assert (char_length(text_4, 0)) == 3
    assert (char_length(text_5, 0)) == 12

    assert (char_length(text_1, 5)) == 1
    assert (char_length(text_2, 5)) == 2
    assert (char_length(text_3, 5)) == 6
    assert (char_length(text_4, 5)) == 3
    assert (char_length(text_5, 5)) == 12

    assert (char_length(text_1, 1)) == 1


def test_align_center():
    assert align_text(["x"], 1, 1, "center", (21, 2)) == ["          x"]
    assert align_text(["x"], 1, 1, "center", (1, 2)) == ["x"]


def test_align_right():
    assert align_text(["x"], 1, 1, "right", (11, 2)) == ["          x"]
    assert align_text(["x"], 1, 1, "right", (1, 2)) == ["x"]


def test_align_left():
    assert align_text(["x"], 1, 1, "left", (11, 2)) == ["x"]


def test_clean_input():
    from cfonts.consts import CHARS

    assert clean_input("abcd", "ABC") == "abc"
    assert clean_input("abdc", "ABC") == "abc"
    assert clean_input("ab c", "ABC") == "abc"
    assert clean_input("abc", "ABC") == "abc"
    assert clean_input("abc•", "ABC") == "abc"
    assert clean_input(" abc", "ABC") == "abc"
    assert clean_input(CHARS) == CHARS


def test_colorize_without_color_placeholder():
    text = "test string without color placeholders"
    assert colorize(text, 1, []) == text
    assert colorize(text, 1, ["red"]) == "\x1b[31m{}\x1b[39m".format(text)


def test_colorize_with_two_colors():
    text = "test string <c1>with</c1> one <c2>color</c2> placeholders"
    assert (
        colorize(text, 2, ["red", "red"])
        == "test string \x1b[31mwith\x1b[39m one \x1b[31mcolor\x1b[39m placeholders"
    )


def test_colorize_candy_color(strip_color):
    text = colorize("<c1>text</c1>", 1, ["candy"])
    assert strip_color(text) == "text"
    assert len(text) > len("text")


@pytest.mark.parametrize(
    "hex_string,rgb", [("#111", (17, 17, 17)), ("#51c7bd", (81, 199, 189))]
)
def test_hex_to_rgb(hex_string, rgb):
    assert hex_to_rgb(hex_string) == rgb


@pytest.mark.parametrize(
    "hex_string,target", [("#111", "black"), ("#ff5f52", "bright_red")]
)
def test_get_closest_color(hex_string, target):
    assert get_closest(hex_to_rgb(hex_string)) == target


@pytest.mark.parametrize(
    "color,is_background,style",
    [
        ("red", False, ("\x1b[31m", "\x1b[39m")),
        ("red", True, ("\x1b[41m", "\x1b[49m")),
        ("system", False, ("", "")),
    ],
)
def test_ansi_pen(color, is_background, style):
    pen = AnsiPen()
    assert pen.style(color, is_background) == style


@pytest.mark.parametrize(
    "color,is_background,style",
    [
        ("#ff5f52", False, ("\x1b[38;2;255;95;82m", "\x1b[39m")),
        ("#ff5f52", True, ("\x1b[48;2;255;95;82m", "\x1b[49m")),
    ],
)
def test_truecolor_pen(color, is_background, style):
    pen = TrueColorPen()
    assert pen.style(color, is_background) == style


def test_color_conversion():
    hex_string = "#51c7bd"
    rgb = (81, 199, 189)
    hsv = rgb_to_hsv(rgb)
    assert hex_to_rgb(hex_string) == rgb
    assert rgb_to_hex(rgb) == hex_string

    assert rgb_to_hsv(rgb) == hsv
    assert hsv_to_rgb(hsv) == rgb


def test_generate_gradients():
    pen = AnsiPen()
    assert len(pen.get_gradient(["red", "green"], 20)) == 20
    assert len(pen.get_gradient(["red", "green"], 23)) == 23

    assert len(pen.get_gradient(["red", "yellow", "green"], 20, True)) == 20
    assert len(pen.get_gradient(["red", "yellow", "green"], 23, True)) == 23


@pytest.mark.parametrize("steps", [4, 10, 11, 12, 20, 23])
def test_generate_gradients_four_colors(steps):
    pen = AnsiPen()
    colors = ["red", "#f80", "green", "blue"]
    assert len(pen.get_gradient(colors, steps, True)) == steps


@pytest.mark.parametrize("steps", [5, 6, 7, 8, 9, 12])
def test_generate_gradients_five_colors(steps):
    pen = AnsiPen()
    colors = ["red", "#f80", "green", "cyan", "blue"]
    assert len(pen.get_gradient(colors, steps, True)) == steps


@pytest.mark.parametrize(
    "steps,stop_indices",
    [
        (4, [0, 1, 2, 3]),
        (10, [0, 3, 6, 9]),
        (11, [0, 3, 6, 10]),
        (12, [0, 3, 7, 11]),
    ],
)
def test_generate_gradients_preserves_stops_and_order(steps, stop_indices):
    pen = TrueColorPen()
    colors = ["red", "#f80", "green", "blue"]
    styles = pen.get_gradient(colors, steps, True)
    assert len(styles) == steps
    for color, idx in zip(colors, stop_indices):
        match = re.fullmatch(r"\x1b\[38;2;(\d+);(\d+);(\d+)m", styles[idx].open)
        assert match is not None
        actual_rgb = tuple(int(v) for v in match.groups())
        expected_rgb = _ensure_rgb(color)
        # Allow 1-channel delta from pre-existing float truncation
        # in get_linear/hsv_to_rgb.
        assert all(abs(a - e) <= 1 for a, e in zip(actual_rgb, expected_rgb))


def test_generate_gradients_three_color_remainder_matches_existing():
    pen = TrueColorPen()
    colors = ["red", "#f80", "green"]
    styles = pen.get_gradient(colors, 6, True)
    assert len(styles) == 6
    assert styles[0] == pen.rgb_style(_ensure_rgb("red"), False)
    assert styles[2] == pen.rgb_style(_ensure_rgb("#f80"), False)
    assert styles[5] == pen.rgb_style(_ensure_rgb("green"), False)


def test_generate_gradients_fewer_steps_than_stops():
    pen = TrueColorPen()
    colors = ["red", "#f80", "green", "blue"]

    def rgb_style(color):
        return pen.rgb_style(_ensure_rgb(color), False)

    expected_three = [rgb_style(c) for c in ["red", "#f80", "blue"]]
    assert pen.get_gradient(colors, 3, True) == expected_three
    assert pen.get_gradient(colors, 2, True) == [rgb_style("red"), rgb_style("blue")]
    assert pen.get_gradient(colors, 1, True) == [rgb_style("red")]
    assert pen.get_gradient(colors, 0, True) == []
    assert pen.get_gradient(colors, -2, True) == []
    assert pen.get_gradient(["red", "green"], 1) == [rgb_style("red")]

    with pytest.raises(ValueError):
        pen.get_gradient(["red"], 0, True)
    with pytest.raises(ValueError):
        pen.get_gradient(["red", "green", "blue"], 0)
