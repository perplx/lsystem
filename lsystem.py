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

    def get_segments(self, string: str) -> list[Segment]:
        point = np.array([0.0, 0.0])
        angle = 90.0  # start drawing "up"
        stack = []
        segments = []

        for c in string:
            if c in "ABFG":
                theta = np.deg2rad(angle)
                vector = np.array([np.cos(theta), np.sin(theta)])
                point2 = point + vector
                segment = (point, point2)
                segments.append(segment)
                point = point2
            elif c in "X":
                pass
            elif c == "+":
                angle += self.angle
            elif c == "-":
                angle -= self.angle
            elif c == "[":
                stack.append((point, angle))
            elif c == "]":
                point, angle = stack.pop()
            else:
                raise ValueError(repr(c))

        return segments


KOCH_CURVE = Grammar(
    start="F",
    rules={
        "F": "F+F-F-F+F",
    },
    angle=90.0,
)


SIERPINSKI_ARROWHEAD = Grammar(
    start="A",
    rules={
        "A": "B-A-B",
        "B": "A+B+A",
    },
    angle=60.0,
)


SIERPINSKI_TRIANGLE = Grammar(
    start="F-G-G",
    rules={
        "F": "F-G+F+G-F",
        "G": "GG",
    },
    angle=120.0,
)


DRAGON_CURVE = Grammar(
    start="F",
    rules={
        "F": "F+G",
        "G": "F-G",
    },
    angle=90.0,
)


FRACTAL_PLANT = Grammar(
    start="-X",
    rules={
        "F": "FF",
        "X": "F+[[X]-X]-F[-FX]+X",
    },
    angle=25.0,
)


def step_segment(grammar: Grammar, string: str, step_num: int) -> list[Segment]:
    logger.debug("step %d string: %s", step_num, string)
    segments = grammar.get_segments(string)
    logger.debug("step %d segments: %d", step_num, len(segments))
    return segments


def iter_segments(grammar: Grammar, num_steps: int) -> Iterator[list[Segment]]:
    string = grammar.start
    yield step_segment(grammar, string, 0)
    for step in range(1, num_steps):
        string = grammar.apply_rules(string)
        yield step_segment(grammar, string, step)


def draw_segments(segments: list[Segment]):
    lines = matplotlib.collections.LineCollection(segments, linewidths=2, color="green")
    fig, ax = plt.subplots()
    ax.add_collection(lines)
    ax.autoscale()
    ax.margins(0.1)
    ax.set_aspect(1)
    plt.show()


def main():
    # configure logging
    logging.basicConfig(format="%(asctime)s %(levelname)-8s %(message)s", level=logging.NOTSET)
    logging.getLogger("PIL").setLevel(logging.WARNING)
    logging.getLogger("matplotlib").setLevel(logging.WARNING)

    grammar = KOCH_CURVE
    # grammar = SIERPINSKI_ARROWHEAD
    # grammar = SIERPINSKI_TRIANGLE
    # grammar = DRAGON_CURVE
    # grammar = FRACTAL_PLANT

    for segments in iter_segments(grammar, 9):
        draw_segments(segments)


if __name__ == "__main__":
    main()
