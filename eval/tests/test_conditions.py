import pytest

from minilocker_eval import conditions as c
from minilocker_eval.schema import HardeningOption, Layer, Profile, Runtime


def test_series_is_consistent():
    assert c.check_series() == []


def test_additive_series_is_nested_and_names_match_the_spec():
    assert [x.name for x in c.ADDITIVE_SERIES] == ["C0-bare", "C1", "C2", "C3", "C4", "C5", "C6-full"]
    for prev, nxt in zip(c.ADDITIVE_SERIES, c.ADDITIVE_SERIES[1:]):
        assert prev.layers < nxt.layers


def test_bare_has_nothing_and_is_destructive():
    assert c.C0_BARE.layers == frozenset() and c.C0_BARE.hardening == frozenset() and c.C0_BARE.destructive


def test_full_has_every_layer_and_every_hardening_option():
    assert c.C6_FULL.layers == frozenset(Layer)
    assert c.C6_FULL.hardening == frozenset(HardeningOption)
    assert c.C6_FULL.profile is Profile.STRICT


def test_leave_one_out_removes_exactly_one_layer():
    assert len(c.LEAVE_ONE_OUT) == 5
    for cond in c.LEAVE_ONE_OUT:
        assert len(c.C6_FULL.layers - cond.layers) == 1


def test_leave_one_out_without_hardening_has_no_hardening_options():
    nh = c.condition_by_name("C6-full-no-hardening")
    assert Layer.HARDENING not in nh.layers and nh.hardening == frozenset()


def test_condition_validation():
    with pytest.raises(c.ConditionError):
        c.Condition("bad", frozenset({Layer.POLICY}))                       # policy without profile
    with pytest.raises(c.ConditionError):
        c.Condition("bad", frozenset(), profile=Profile.STRICT)             # profile without policy
    with pytest.raises(c.ConditionError):
        c.Condition("bad", frozenset(), hardening=frozenset({HardeningOption.SECCOMP}))


def test_lookup_and_runtime_suffix():
    assert c.condition_by_name("C6-full").runtime is Runtime.RUNC
    g = c.condition_by_name("C6-full@runsc")
    assert g.runtime is Runtime.RUNSC and g.name == "C6-full@runsc"
    with pytest.raises(c.ConditionError):
        c.condition_by_name("C9")


def test_runtime_matrix_keeps_plain_names_for_runc():
    m = c.runtime_matrix([c.C6_FULL], [Runtime.RUNC, Runtime.RUNSC, Runtime.KATA])
    assert [x.name for x in m] == ["C6-full", "C6-full@runsc", "C6-full@kata"]
