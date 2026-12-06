"""
Mico's Fantasy 5 picker.

Generates sorted 5-number tickets from 1..39 (California Fantasy 5 format)
with three strategies:

- random: plain random tickets
- heuristic: spread across the low/mid/high thirds, balanced odd/even,
  no long consecutive runs, and a sum near the typical center
- mixed (default): mostly heuristic, sometimes random for variety

Just for fun: every draw is random, and no strategy changes the odds.

Usage:
    python mico_fantasy5_picker.py --count 5 --strategy mixed --seed 7
    python mico_fantasy5_picker.py --format-playslip
"""
from __future__ import annotations

import argparse
import random
from typing import Iterable, List, Optional, Set, Tuple

MIN_NUMBER = 1
MAX_NUMBER = 39
NUMBERS_PER_TICKET = 5
TICKET_PRICE = 1  # dollars
THIRDS = [(1, 13), (14, 26), (27, 39)]
STRATEGIES = ("random", "heuristic", "mixed")

Ticket = Tuple[int, ...]


def _pool(avoid: Optional[Iterable[int]] = None) -> List[int]:
    avoid = set(avoid or ())
    pool = [n for n in range(MIN_NUMBER, MAX_NUMBER + 1) if n not in avoid]
    # if avoiding leaves too few numbers, fall back to the full range
    if len(pool) < NUMBERS_PER_TICKET:
        pool = list(range(MIN_NUMBER, MAX_NUMBER + 1))
    return pool


def _random_ticket(avoid: Optional[Iterable[int]] = None) -> Ticket:
    return tuple(sorted(random.sample(_pool(avoid), NUMBERS_PER_TICKET)))


def _is_too_consecutive(picks: List[int], max_run: int = 3) -> bool:
    run = 1
    for a, b in zip(picks, picks[1:]):
        run = run + 1 if b == a + 1 else 1
        if run >= max_run:
            return True
    return False


def _heuristic_ticket(
    avoid: Optional[Iterable[int]] = None,
    max_attempts: int = 200,
    prefer_sum_center: int = 100,
    sum_tolerance: int = 30,
) -> Ticket:
    pool = set(_pool(avoid))
    for _ in range(max_attempts):
        thirds_idx = [0, 1, 2]
        random.shuffle(thirds_idx)
        picks: List[int] = []
        # one number from each of two thirds
        for idx in thirds_idx[:2]:
            a, b = THIRDS[idx]
            candidates = [n for n in range(a, b + 1) if n in pool]
            if not candidates:
                break
            picks.append(random.choice(candidates))
        if len(picks) < 2:
            continue
        remaining = [n for n in pool if n not in picks]
        if len(remaining) < 3:
            continue
        picks.extend(random.sample(remaining, 3))
        picks = sorted(set(picks))
        if len(picks) != NUMBERS_PER_TICKET:
            continue
        evens = sum(1 for n in picks if n % 2 == 0)
        if (evens < 1 or evens > 4) and random.random() < 0.6:
            continue
        if _is_too_consecutive(picks):
            continue
        if abs(sum(picks) - prefer_sum_center) > sum_tolerance and random.random() >= 0.3:
            continue
        return tuple(picks)
    return _random_ticket(avoid)


def get_picks(
    count: int = 5,
    strategy: str = "mixed",
    diversify: bool = True,
    seed: Optional[int] = None,
) -> List[Ticket]:
    """
    Return `count` sorted 5-number tickets.

    strategy: 'random', 'heuristic', or 'mixed'
    diversify: softly avoid reusing numbers across tickets
    seed: optional integer for repeatable results
    """
    if strategy not in STRATEGIES:
        raise ValueError(f"strategy must be one of {STRATEGIES}, got {strategy!r}")
    if seed is not None:
        random.seed(seed)

    picks: List[Ticket] = []
    used: Set[int] = set()
    for _ in range(max(0, count)):
        avoid = used if diversify else None
        if strategy == "random":
            pick = _random_ticket(avoid)
        elif strategy == "heuristic":
            pick = _heuristic_ticket(avoid)
        else:
            pick = _heuristic_ticket(avoid) if random.random() < 0.75 else _random_ticket(avoid)
        picks.append(pick)
        if diversify:
            used.update(random.sample(list(pick), 3))
    return picks


def format_picks_for_playslip(picks: List[Ticket]) -> str:
    letters = "ABCDE"
    lines = ["FANTASY 5 PLAYSLIP"]
    for i, p in enumerate(picks):
        label = letters[i] if i < len(letters) else str(i + 1)
        lines.append(f"{label}: " + " ".join(f"{n:02d}" for n in p))
    lines.append(f"Tickets: {len(picks)}  Cost: ${len(picks) * TICKET_PRICE}")
    return "\n".join(lines)


def give_fantasy5_of_the_day(
    count: int = 5,
    budget_level: Optional[int] = None,
    strategy: str = "mixed",
    seed: Optional[int] = None,
) -> str:
    """Mico command handler entry point. budget_level is dollars to spend (caps ticket count)."""
    if budget_level is not None:
        count = min(count, max(1, budget_level // TICKET_PRICE))
    count = max(1, min(5, count))
    return format_picks_for_playslip(get_picks(count=count, strategy=strategy, seed=seed))


def main(argv: Optional[List[str]] = None) -> None:
    parser = argparse.ArgumentParser(description="Mico's Fantasy 5 picker (just for fun)")
    parser.add_argument("--count", type=int, default=5, help="tickets to generate (1-5)")
    parser.add_argument("--strategy", choices=STRATEGIES, default="mixed")
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--format-playslip", action="store_true")
    args = parser.parse_args(argv)

    out = get_picks(count=max(1, min(5, args.count)), strategy=args.strategy, seed=args.seed)
    if args.format_playslip:
        print(format_picks_for_playslip(out))
    else:
        for i, p in enumerate(out, 1):
            print(f"Ticket {i}: {', '.join(map(str, p))}")


if __name__ == "__main__":
    main()
