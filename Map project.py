from __future__ import annotations

from dataclasses import dataclass
from textwrap import fill
from typing import Callable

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
    outcomes: tuple[Outcome, Outcome]


def createbranches(input_fn: Callable[[str], str] | None = None) -> Branch:
    """Collect a complete branch tree without drawing it."""
    read = input if input_fn is None else input_fn

    def ask_branch() -> Branch:
        first_choice = read("Enter first choice: ").strip()
        second_choice = read("Enter second choice: ").strip()
        question = read("Enter branching event: ").strip()
        outcomes = []

        for choice in (first_choice, second_choice):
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

        return Branch(question=question, outcomes=(outcomes[0], outcomes[1]))

    return ask_branch()


def drawbranches(
    drawing: schemdraw.Drawing,
    tree: Branch,
    origin: tuple[float, float] = (0, 0),
    column_spacing: float = 8,
    level_spacing: float = 6,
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
    connectors: list[tuple[flow.Decision, str, Element]] = []

    def draw_branch(branch: Branch) -> flow.Decision:
        x, y = positions[id(branch)]
        node = flow.Decision(
            w=5.5,
            h=3.9,
            W=fill(branch.outcomes[0].label, width=16),
            E=fill(branch.outcomes[1].label, width=16),
        ).label(fill(branch.question, width=24)).at((x, y)).anchor("center")
        drawing.add(node)

        for index, outcome in enumerate(branch.outcomes):
            if outcome.branch is not None:
                target = draw_branch(outcome.branch)
            else:
                box_x, box_y = positions[id(outcome)]
                target = flow.Box(w=4, h=1.5).label(
                    fill(outcome.event or "", width=18)
                ).at((box_x, box_y)).anchor("center")
                drawing.add(target)
            connectors.append((node, "W" if index == 0 else "E", target))

        return node

    root = draw_branch(tree)
    for source, source_anchor, target in connectors:
        drawing += flow.Arrow().at(getattr(source, source_anchor)).to(target.N)

    return root


def main() -> None:
    tree = createbranches()
    with schemdraw.Drawing() as drawing:
        root = drawbranches(drawing, tree)
        start = flow.Start().label("START").at((0, 5)).anchor("center")
        drawing += start
        drawing += flow.Arrow().at(start.S).to(root.N)


if __name__ == "__main__":
    main()
