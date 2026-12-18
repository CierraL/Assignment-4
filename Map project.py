from __future__ import annotations

from dataclasses import dataclass
from textwrap import fill
from typing import Callable

from matplotlib.colors import is_color_like
import schemdraw
from schemdraw import flow
from schemdraw.elements import Element


@dataclass
class Outcome:
    label: str
    event: str | None = None
    branch: Branch | None = None


@dataclass
class Branch:
    question: str
    outcomes: tuple[Outcome, ...]


def choose_colors(
    input_fn: Callable[[str], str] | None = None,
) -> tuple[str, str, str]:
    """Prompt for branch-label, arrow, and outcome-box colors."""
    read = input if input_fn is None else input_fn

    def ask_color(prompt: str, default: str) -> str:
        while True:
            color = read(f"{prompt} [{default}]: ").strip()
            if not color:
                return default
            if is_color_like(color):
                return color
            print("Please enter a valid color name or hex value.")

    return (
        ask_color("Enter branch label color, press enter for: ", "black"),
        ask_color("Enter arrow color, press enter for: ", "black"),
        ask_color("Enter outcome box color, press enter for: ", "white"),
    )


def createbranches(input_fn: Callable[[str], str] | None = None) -> Branch:
    """Collect a complete branch tree without drawing it."""
    read = input if input_fn is None else input_fn

    def ask_branch() -> Branch:
        while True:
            try:
                choice_count = int(read("How many choices? (2-5): ").strip())
            except ValueError:
                print("Please enter a number from 2 to 5.")
                continue
            if 2 <= choice_count <= 5:
                break
            print("Please enter a number from 2 to 5.")

        choices = [
            read(f"Enter choice {index + 1}: ").strip()
            for index in range(choice_count)
        ]
        question = read("Enter branching event: ").strip()
        outcomes = []

        for choice in choices:
            while True:
                answer = read(
                    f"Does '{choice}' lead to another branch? Y/N: "
                ).strip().lower()
                if answer in {"y", "yes"}:
                    outcomes.append(Outcome(label=choice, branch=ask_branch()))
                    break
                if answer in {"n", "no"}:
                    event = read(f"Enter event for '{choice}': ").strip()
                    outcomes.append(Outcome(label=choice, event=event))
                    break
                print("Please enter Y or N.")

        return Branch(question=question, outcomes=tuple(outcomes))

    return ask_branch()


def drawbranches(
    drawing: schemdraw.Drawing,
    tree: Branch,
    origin: tuple[float, float] = (0, 0),
    column_spacing: float = 8,
    level_spacing: float = 6,
    branch_color: str = "black",
    arrow_color: str = "black",
    box_color: str | None = None,
) -> flow.Decision:
    """Draw a collected branch tree with space reserved for every terminal outcome."""
    if column_spacing < 6:
        raise ValueError("column_spacing must be at least 6 to keep nodes apart.")
    if level_spacing < 4.5:
        raise ValueError("level_spacing must be at least 4.5 to keep rows apart.")

    def count_leaves(branch: Branch) -> int:
        return sum(
            count_leaves(outcome.branch) if outcome.branch is not None else 1
            for outcome in branch.outcomes
        )

    leaf_count = count_leaves(tree)
    positions: dict[int, tuple[float, float]] = {}
    output_anchors = {
        2: ("SW", "SE"),
        3: ("SW", "S", "SE"),
        4: ("WSW", "SW", "SE", "ESE"),
        5: ("WSW", "SW", "S", "SE", "ESE"),
    }

    def leaf_x(index: int) -> float:
        return origin[0] + (index - (leaf_count - 1) / 2) * column_spacing

    def place(branch: Branch, depth: int, first_leaf: int) -> int:
        next_leaf = first_leaf
        for outcome in branch.outcomes:
            if outcome.branch is not None:
                next_leaf = place(outcome.branch, depth + 1, next_leaf)
            else:
                positions[id(outcome)] = (
                    leaf_x(next_leaf),
                    origin[1] - (depth + 1) * level_spacing,
                )
                next_leaf += 1

        positions[id(branch)] = (
            (leaf_x(first_leaf) + leaf_x(next_leaf - 1)) / 2,
            origin[1] - depth * level_spacing,
        )
        return next_leaf

    place(tree, 0, 0)
    connectors: list[tuple[flow.Decision, str, Element, str]] = []

    def draw_branch(branch: Branch) -> flow.Decision:
        x, y = positions[id(branch)]
        node = flow.Decision(
            w=5.5,
            h=3.9,
        ).label(fill(branch.question, width=24)).at((x, y)).anchor("center")
        drawing.add(node)

        for index, outcome in enumerate(branch.outcomes):
            if outcome.branch is not None:
                target = draw_branch(outcome.branch)
            else:
                box_x, box_y = positions[id(outcome)]
                target = flow.Box(w=4, h=1.5, fill=box_color).label(
                    fill(outcome.event or "", width=18)
                ).at((box_x, box_y)).anchor("center")
                drawing.add(target)
            connectors.append(
                (
                    node,
                    output_anchors[len(branch.outcomes)][index],
                    target,
                    outcome.label,
                )
            )

        return node

    root = draw_branch(tree)
    for source, source_anchor, target, label in connectors:
        drawing += (
            flow.Arrow(color=arrow_color)
            .at(getattr(source, source_anchor))
            .to(target.N)
            .label(fill(label, width=16), color=branch_color)
        )

    return root


def main() -> None:
    branch_color, arrow_color, box_color = choose_colors()
    tree = createbranches()
    with schemdraw.Drawing() as drawing:
        root = drawbranches(
            drawing,
            tree,
            branch_color=branch_color,
            arrow_color=arrow_color,
            box_color=box_color,
        )
        start = flow.Start().label("START").at((0, 5)).anchor("center")
        drawing += start
        drawing += flow.Arrow(color=arrow_color).at(start.S).to(root.N)


if __name__ == "__main__":
    main()
