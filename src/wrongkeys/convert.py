"""Deterministic remapping of text from one keyboard layout to another."""

from __future__ import annotations

from itertools import product

from .layouts import Layout, get_layout

# A parsed item is either a key press (index, shift) or a passthrough string.
_Item = "tuple[int, bool] | str"


def _decompose(text: str, layout: Layout) -> str:
    if not layout.decompose:
        return text
    table = layout.decompose
    return "".join(table.get(ch, ch) for ch in text)


def _parse(text: str, layout: Layout) -> tuple[list, list[int]]:
    """Turn text into key presses of ``layout``.

    Returns the item list and the positions of items that came from a
    multi-character key whose characters could also have been typed one by
    one (the Arabic lam-alef keys).
    """
    text = _decompose(text, layout)
    table = layout.char_to_key
    items: list = []
    ambiguous: list[int] = []
    i, n = 0, len(text)
    while i < n:
        matched = False
        for size in range(min(layout.max_output_len, n - i), 1, -1):
            chunk = text[i:i + size]
            if chunk in table:
                if all(ch in table for ch in chunk):
                    ambiguous.append(len(items))
                items.append(table[chunk])
                i += size
                matched = True
                break
        if matched:
            continue
        ch = text[i]
        items.append(table.get(ch, ch))
        i += 1
    return items, ambiguous


def _render(items: list, layout: Layout) -> str:
    out: list[str] = []
    compose = layout.compose
    dead = {seq[0] for seq in compose}
    pending = ""  # a dead-key output waiting for its base character
    for item in items:
        if isinstance(item, str):
            out.append(pending)
            pending = ""
            out.append(item)
            continue
        produced = layout.output(*item)
        if pending:
            if pending + produced in compose:
                out.append(compose[pending + produced])
                pending = ""
                continue
            out.append(pending)
            pending = ""
        if produced in dead:
            pending = produced
        else:
            out.append(produced)
    out.append(pending)
    return "".join(out)


def convert(text: str, src: str, dst: str) -> str:
    """Remap ``text`` typed on layout ``src`` to what the same keys type on ``dst``.

    Characters that ``src`` cannot produce (spaces, emoji, letters of another
    script) are passed through unchanged.  Shift state is preserved, so case
    survives where the target layout has case.

    >>> convert("ghbdtn", "en", "ru")
    'привет'
    """
    source, target = get_layout(src), get_layout(dst)
    if source is target:
        return text
    items, _ = _parse(text, source)
    return _render(items, target)


def conversions(text: str, src: str, dst: str, limit: int = 8) -> list[str]:
    """All plausible remappings of ``text``; the first is ``convert(text, src, dst)``.

    More than one result is returned only when ``src`` has keys that type two
    characters (Arabic لا): each such pair may have been one key press or two.
    At most ``limit`` variants are returned.
    """
    source, target = get_layout(src), get_layout(dst)
    if source is target:
        return [text]
    items, ambiguous = _parse(text, source)
    results = [_render(items, target)]
    if not ambiguous:
        return results
    sites = ambiguous[:]
    while 2 ** len(sites) > limit and sites:
        sites.pop()
    table = source.char_to_key
    for choice in product((False, True), repeat=len(sites)):
        if not any(choice):
            continue
        variant = list(items)
        # Replace from the right so earlier indexes stay valid.
        for index, split in sorted(zip(sites, choice), reverse=True):
            if split:
                produced = source.output(*variant[index])
                variant[index:index + 1] = [table[ch] for ch in produced]
        rendered = _render(variant, target)
        if rendered not in results:
            results.append(rendered)
    return results
