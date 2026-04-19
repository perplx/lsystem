import logging
from dataclasses import dataclass
from typing import Iterator, TypeVar

import matplotlib.collections
import matplotlib.pyplot as plt
import numpy as np


logger = logging.getLogger(__name__)


Segment = tuple[np.array, np.array]


@dataclass
class Grammar:
    start: str
    rules: dict[str, str]
    angle: float

    def apply_rules(self, string: str) -> str:
        return "".join(self.rules.get(c, c) for c in string)

    def get_segments(self, string: str):
        point = np.array([0.0, 0.0])
        angle = 0.0  # degrees
        stack = []

        for c in string:
            point = np.array([0.0, 0.0])
            angle = 90.0
            stack = []
            segments = []
            for c in string:
                if c == "F" or c == "G" or c in "AB":
                    theta = np.deg2rad(angle)
                    vector = np.array([np.cos(theta), np.sin(theta)])
                    point2 = point + vector
                    segment = (point, point2)
                    segments.append(segment)
                    point = point2
                elif c in "X":
                    pass
                elif c == "+":
                    angle += 90
                elif c == "-":
                    angle -= 90
                elif c == "[":
                    stack.append((point, angle))
                elif c == "]":
                    point, angle = stack.pop()
                else:
                    raise ValueError(repr(c))

            return segments


GRAMMAR = Grammar(
    start="F",
    rules={
        "F": "F+F-F-F+F",
    },
    angle=90.0,
)


class SierpinskiArrowhead(Grammar):
    def __init__(self):
        super().__init__(
            start="A",
            rules={
                "A": "B-A-B",
                "B": "A+B+A",
            },
            angle=120.0,
        )


class DragonCurve(Grammar):
    def __init__(self):
        super().__init__(
            start="F",
            rules={
                "F": "F+G",
                "G": "F-G",
            },
            angle=90.0,
        )


class FractalPlant(Grammar):
    def __init__(self):
        super().__init__(
            start="-X",
            rules={
                "F": "FF",
                "X": "F+[[X]-X]-F[-FX]+X",
            },
            angle=25.0,
        )


def draw_segments(segments: list[Segment]):
    lines = matplotlib.collections.LineCollection(segments, linewidths=2, color="green")
    fig, ax = plt.subplots()
    ax.add_collection(lines)
    ax.autoscale()
    ax.margins(0.1)
    ax.set_aspect(1)
    plt.show()


def main():
    logging.basicConfig(format="%(asctime)s %(levelname)-8s %(message)s", level=logging.NOTSET)
    logging.getLogger("PIL").setLevel(logging.WARNING)
    logging.getLogger("matplotlib").setLevel(logging.WARNING)

    # grammar = SierpinskiArrowhead()
    grammar = DragonCurve()
    # grammar = FractalPlant()
    string = grammar.start

    logger.debug("step %d string: %s", 0, string)
    segments = grammar.get_segments(string)
    logger.debug("step %d segments:", 0)
    draw_segments(segments)

    for step in range(1, 19):
        string = grammar.apply_rules(string)
        logger.debug("step %d string: %s", step, string)
        segments = grammar.get_segments(string)
        logger.debug("step %d segments: %d", step, len(segments))
        draw_segments(segments)


if __name__ == "__main__":
    main()
