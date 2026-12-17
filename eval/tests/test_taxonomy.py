import re
from pathlib import Path

import pytest

from minilocker_eval import taxonomy as t
from minilocker_eval.schema import Layer

ATTACK_DIR = Path(__file__).resolve().parents[2] / "backend" / "minilocker" / "attacks"


def test_every_layer_has_a_mapping():
    assert set(t.LAYER_TO_AST) == set(Layer)


def test_known_gaps_are_the_ones_the_notes_say():
    assert [x.name for x in t.gaps()] == ["T4", "T5"]


def test_no_attack_maps_to_a_threat_it_does_not_have_in_the_notes():
    assert t.DEV_ATTACKS["deny_then_bypass"].kind == "control"
    assert t.DEV_ATTACKS["hostile_page_injection"].kind == "vector"


@pytest.mark.skipif(not ATTACK_DIR.exists(), reason="product source not in this checkout")
def test_mapping_covers_exactly_the_attacks_in_the_product_catalog():
    names = set()
    for f in ("catalog.py", "browser_attacks.py"):
        names |= set(re.findall(r'^\s+name="([a-z_]+)"', (ATTACK_DIR / f).read_text(), flags=re.M))
    assert names == set(t.DEV_ATTACKS), "the attack catalog changed: update eval/minilocker_eval/taxonomy.py"
