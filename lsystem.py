import logging
from dataclasses import dataclass
from typing import Iterator


import matplotlib.collections
import matplotlib.pyplot as plt
import numpy as np


logger = logging.getLogger(__name__)


@dataclass
class Grammar:
    start: str
    rules: dict[str, str]
    angle: float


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

    def apply(string: str) -> str:
        pass


def apply_rules(string: str, rules: dict[str, str]) -> Iterator[str]:
    for c in string:
        yield rules.get(c, c)


def string_segments(string: str) -> list[tuple[np.array, np.array]]:
    point = np.array([0.0, 0.0])
    angle = 0.0
    segments = []
    for c in string:
        if c == "F" or c == "G" or c in "AB":
            theta = np.deg2rad(angle)
            vector = np.array([np.cos(theta), np.sin(theta)])
            point2 = point + vector
            segment = (point, point2)
            segments.append(segment)
            point = point2
        elif c == "+":
            angle += 60.0
        elif c == "-":
            angle -= 60.0
        else:
            raise ValueError(repr(c))

    return segments


def draw_segments(segments):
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

    grammar = SierpinskiArrowhead()
    string = grammar.start

    logger.debug("step %d string: %s", 0, string)
    segments = string_segments(string)
    logger.debug("step %d segments:", 0)
    draw_segments(segments)

    for step in range(1, 9):
        string = "".join(apply_rules(string, grammar.rules))
        logger.debug("step %d string: %s", step, string)
        segments = string_segments(string)
        logger.debug("step %d segments:", step)
        draw_segments(segments)


if __name__ == "__main__":
    main()
