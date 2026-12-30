from dataclasses import dataclass
from typing import List, Union

import pytest

from iguala import as_matcher, cond, is_not, match, save_as


class A: ...


a = A()


@pytest.mark.parametrize(
    "pattern, data, expected",
    [
        ([], [], True),
        ([1], [1], True),
        ([1, 2], [1], False),
        (["a", 2], ["a", 2], True),
        ([], (), True),
        ([1], (1,), True),
        ([1, 3], (1, 3), True),
        ([1, 3, 3], (1, 3), False),
        ([1, 3, 3], (3, 3, 1), False),
        ([match(A), match(A)], [a, a], True),
        ([match(A), match(A)], [A(), A()], True),
    ],
)
def test_simple_list(pattern, data, expected):
    matcher = as_matcher(pattern)
    result = matcher.match(data)
    assert result.is_match is expected


@pytest.mark.parametrize(
    "pattern, data, expected, variables",
    [
        (["@x"], [1], True, {"x": 1}),
        (["@x", "@x"], [1, 1], True, {"x": 1}),
        (["@x", "@y"], [1, 2], True, {"x": 1, "y": 2}),
        (["@x", "@y"], [1, 1], True, {"x": 1, "y": 1}),
        (["@x", "@y", "@x"], [1, 3, 1], True, {"x": 1, "y": 3}),
        ([..., "@x"], [1, 3, 1], True, {"x": 1}),
        ([..., "@y", "@x"], [1, 3, 1], True, {"x": 1, "y": 3}),
        (["@y", ..., "@x"], [4, 3, 1], True, {"x": 1, "y": 4}),
        (["@x", ..., "@x"], [1, 3, 1], True, {"x": 1}),
        (["@x", ..., "@x"], [1, 3, 4, 1], True, {"x": 1}),
        (["@x", ..., "@x"], [1, 3, 3], False, {}),
        (["@x", "@x"], [2, 3], False, {}),
        (["@x", is_not("@x")], [2, 3], True, {"x": 2}),
        (is_not(["@x", is_not("@x")]), [2, 3], False, {}),
        (is_not(["@x", is_not("@x")]), [2, 2], True, {}),
        (is_not(["@x", "@x"]), [2, 2], False, {}),
        (is_not(["@x", "@x"]), [2, 3], True, {}),
    ],
)
def test_simple_list_with_wildcard(pattern, data, expected, variables):
    matcher = as_matcher(pattern)
    result = matcher.match(data)
    assert result.is_match is expected

    for bindings in result.bindings:
        for var, val in variables.items():
            assert bindings[var] == val


@pytest.mark.parametrize(
    "pattern, data, expected, variables",
    [
        (["@x", ...], [1], True, ({"x": 1},)),
        (["@x", ...], [1, 2, 3], True, ({"x": 1},)),
        ([..., "@x", ...], [1, 2, 3], True, ({"x": 1}, {"x": 2}, {"x": 3})),
        ([..., "@x", ..., "@x"], [1, 2, 3, 2], True, ({"x": 2},)),
        ([..., "@x", ..., "@x"], [1, 2, 3, 2, 2], True, ({"x": 2}, {"x": 2})),
        ([..., "@x", ..., "@y"], [1, 2, 3], True, ({"x": 1, "y": 3}, {"x": 2, "y": 3})),
        # (["@x", ...], [1], True, {"x": 1}),
        # (["@x", "@x"], [1, 1], True, {"x": 1}),
        # (["@x", "@y"], [1, 2], True, {"x": 1, "y": 2}),
        # (["@x", "@y"], [1, 1], True, {"x": 1, "y": 1}),
        # (["@x", "@y", "@x"], [1, 3, 1], True, {"x": 1, "y": 3}),
        # ([..., "@x"], [1, 3, 1], True, {"x": 1}),
        # ([..., "@y", "@x"], [1, 3, 1], True, {"x": 1, "y": 3}),
        # (["@y", ..., "@x"], [4, 3, 1], True, {"x": 1, "y": 4}),
        # (["@x", ..., "@x"], [1, 3, 1], True, {"x": 1}),
        # (["@x", ..., "@x"], [1, 3, 4, 1], True, {"x": 1}),
        # (["@x", ..., "@x"], [1, 3, 3], False, {}),
        # (["@x", "@x"], [2, 3], False, {}),
        # (["@x", is_not("@x")], [2, 3], True, {"x": 2}),
        # (is_not(["@x", is_not("@x")]), [2, 3], False, {}),
        # (is_not(["@x", is_not("@x")]), [2, 2], True, {}),
        # (is_not(["@x", "@x"]), [2, 2], False, {}),
        # (is_not(["@x", "@x"]), [2, 3], True, {}),
    ],
)
def test_ellipsis_list(pattern, data, expected, variables):
    matcher = as_matcher(pattern)
    result = matcher.match(data)
    assert result.is_match is expected
    assert len(result.bindings) == len(variables)

    for ctx, bindings in zip(variables, result.bindings):
        for var, val in ctx.items():
            assert bindings[var] == val


def test_sequence_matcher_generator():
    @dataclass
    class A:
        x: int
        y: Union[int, str]
        tab: List[Union[int, str]]

    def i_element_after(i, x, var):
        return as_matcher([..., x, *["@_"] * i, f"@{var}", ...])

    p = match(A)[
        "x":"@step", "y":"@y", "tab" : lambda step, y: i_element_after(step, y, "res")
    ]

    a = A(x=2, y="r", tab=[3, 4, "r", 3, 3, 5, 6, "r", 1, 2, 8])

    res = p.match(a)["res"]

    assert len(res) == 2
    assert res == [5, 8]


def test_matcher_generator_iterate_list():
    @dataclass
    class A:
        x: int
        tab: List[Union[int, str]]

    a = A(x=3, tab=[3, 4, "r", 3, 3, 5, 6, "r", 1, 2, 8])

    p = match(A)["x":"@x", "tab" : lambda x: x]

    res = p.match(a)["x"]

    assert len(res) == 3


def test_matcher_generator_save_nodes():
    @dataclass
    class A:
        x: int
        tab: List[Union[int, str]]

    a = A(x=3, tab=[3, 4, "r", 3, 3, 5, 6, "r", 1, 2, 8])

    p = match(A)["x":"@x", "tab" : as_matcher(lambda x: x) @ "xx"]

    res = p.match(a)

    assert len(res["x"]) == 3
    assert len(res["xx"]) == 3
    assert res["xx"] == [3, 3, 3]


# def test_matcher_generator_inner_save_nodes():
#     @dataclass
#     class A:
#         x: int
#         tab: list[int | str]

#     a = A(x=3, tab=[3, 4, "r", 3, 3, 5, 6, "r", 1, 2, 8])

#     p = match(A)[
#         "x": "@x",
#         "tab": as_matcher(lambda x: as_matcher(lambda z: z) @ "z") @ "xx"
#     ]

#     res = p.match(a)

#     assert len(res["x"]) == 3
#     assert len(res["xx"]) == 3
#     assert res["xx"] == [3, 3, 3]


@pytest.mark.parametrize(
    "pattern, data, expected",
    [
        (["*a", "*a", "@x"], [3, 3, 1], [{"a": [3], "x": 1}]),
        (["*a", "*a", "*b"], [1, 1], [{"a": [], "b": [1, 1]}, {"a": [1], "b": []}]),
        (["*a", 0, "*a", ...], [1, 2, 0, 1, 2, 3], [{"a": [1, 2]}]),
        (["*a", "*a", "@x"], [3, 4, 1], []),
    ],
)
def test_reused_list_wildcard(pattern, data, expected):
    assert as_matcher(pattern).match(data).bindings == expected


def successor(x):
    return x + 1


@pytest.mark.parametrize(
    "pattern, data, expected",
    [
        ([..., "@x", successor, ...], [1, 2, 5], [{"x": 1}]),
        ([..., "@x", is_not(successor), ...], [1, 2, 5], [{"x": 2}]),
        (
            [..., "@x", as_matcher(successor) @ "y", ...],
            [1, 2, 5],
            [{"x": 1, "y": 2}],
        ),
        (is_not([..., "@x", is_not(successor), ...]), [1, 2, 3], [{}]),
        (is_not([..., "@x", is_not(successor), ...]), [1, 3, 2], []),
        (["@x", lambda x: x + "b"], ["a", "ab"], [{"x": "a"}]),
        (["@x", lambda x: [x, x]], [1, [1, 1]], [{"x": 1}]),
        ([successor, "@x"], [2, 1], [{"x": 1}]),
        ([successor, "@x"], [3, 1], []),
    ],
)
def test_matcher_generator_in_sequence(pattern, data, expected):
    assert as_matcher(pattern).match(data).bindings == expected


def test_matcher_generator_alias_is_matched_value():
    data = {"x": 3, "tab": [4, 3, 3]}
    generator = as_matcher(lambda x: x) @ "xx"

    assert as_matcher({"x": "@x", "tab": generator}).match(data)["xx"] == [3, 3]
    assert as_matcher({"tab": generator, "x": "@x"}).match(data)["xx"] == [3, 3]


def test_matcher_generator_self_is_matched_value():
    pattern = as_matcher({"y": "@y", "name": lambda y, __self__: f"{__self__[:-1]}{y}"})
    assert pattern.match({"y": 1, "name": "FOO1"})
    assert not pattern.match({"y": 2, "name": "FOO1"})


def test_delayed_matcher_generator_alias_is_reusable():
    pattern = as_matcher(
        {"y": as_matcher(successor) @ "y", "inner": {"y": "@y"}, "x": "@x"}
    )
    assert pattern.match({"x": 1, "y": 2, "inner": {"y": 2}}).bindings == [
        {"x": 1, "y": 2}
    ]
    assert not pattern.match({"x": 1, "y": 2, "inner": {"y": 3}})


def test_negated_matcher_generator_of_sequence():
    pattern = as_matcher({"x": "@x", "tab": is_not(lambda x: [x, ...])})
    assert pattern.match({"x": 1, "tab": [2, 1]})
    assert not pattern.match({"x": 1, "tab": [1, 2]})


@pytest.mark.parametrize(
    "wrap", [as_matcher, lambda f: cond(lambda x, __self__: __self__ == f(x))]
)
def test_all_delayed_matchers_must_match(wrap):
    pattern = as_matcher(
        {"a": wrap(lambda x: x + 1), "b": wrap(lambda x: x + 2), "x": "@x"}
    )
    assert pattern.match({"x": 1, "a": 2, "b": 3})
    assert not pattern.match({"x": 1, "a": 99, "b": 3})
    assert not pattern.match({"x": 1, "a": 2, "b": 99})


@pytest.mark.parametrize(
    "pattern, data, expected",
    [
        (["@x", as_matcher(2) @ "x"], [1, 2], []),
        (["@x", as_matcher(2) @ "x"], [2, 2], [{"x": 2}]),
        ([as_matcher("@_") @ "x", as_matcher("@_") @ "x"], [1, 2], []),
        # delayed matchers in a sequence
        ([lambda x: [x], "@x"], [[9], 1], []),
        ([lambda x: [x], "@x"], [[1], 1], [{"x": 1}]),
        ([successor, as_matcher(1) @ "x"], [9, 1], []),
        ([is_not(successor), "@x"], [3, 1], [{"x": 1}]),
        ([is_not(successor), "@x"], [2, 1], []),
        ([is_not([successor, ...]), "@x"], [[3], 1], [{"x": 1}]),
        ([is_not([successor, ...]), "@x"], [[2], 1], []),
        ([is_not("@x"), "@x"], [1, 2], []),
        ([lambda x: {"k": "@y"}, "@x"], [{"k": 1}, 2], [{"x": 2}]),
    ],
)
def test_bound_alias_and_delayed_matchers(pattern, data, expected):
    assert as_matcher(pattern).match(data).bindings == expected


@pytest.mark.parametrize(
    "matcher, value, expected",
    [
        (lambda x: [x], [9], 0),
        (lambda x: [x], [1], 1),
        (lambda x: [x, ...], [1, 2, 3], 1),
        (is_not(successor), 3, 1),
        (is_not(successor), 2, 0),
        (is_not("@x"), 2, 1),
        (is_not("@x"), 1, 0),
        ({"k": lambda x: [x, ...]}, {"k": [1, 2]}, 1),
        ({"k": is_not(successor)}, {"k": 2}, 0),
        ({"k": is_not("@x")}, {"k": 2}, 1),
        ({"k": is_not("@x")}, {"k": 1}, 0),
    ],
)
def test_property_order_has_no_meaning(matcher, value, expected):
    data = {"x": 1, "other": value}
    for pattern in ({"x": "@x", "other": matcher}, {"other": matcher, "x": "@x"}):
        assert as_matcher(pattern).match(data).bindings == [{"x": 1}] * expected


def test_not_variable_bound_by_nested_property():
    pattern = as_matcher({"a": is_not("@x"), "b": {"c": is_not("@x"), "x": "@x"}})
    assert pattern.match({"a": 1, "b": {"c": 1, "x": 2}}).bindings == [{"x": 2}]
    assert not pattern.match({"a": 2, "b": {"c": 1, "x": 2}})


def test_not_unbound_variable_does_not_match():
    assert not as_matcher({"a": is_not("@x")}).match({"a": 1})


def test_or_of_sequences_in_property():
    either = as_matcher([1, ...]) | [2, ...]
    for tab, expected in (([1, 5], True), ([2, 5], True), ([5, 1], False)):
        data = {"tab": tab}
        assert as_matcher({"tab": either}).match(data).is_match is expected
        assert as_matcher({"tab": is_not(either)}).match(data).is_match is not expected
        assert as_matcher({"tab": either @ "t"}).match(data)["t"] == [tab] * expected


def test_or_of_sequence_and_element_in_property():
    either = as_matcher([1, ...]) | 2 | 3
    for tab, expected in (([1, 5], 1), ([5, 2], 1), ([1, 2, 3], 3), ([5, 1], 0)):
        assert len(as_matcher({"tab": either}).match({"tab": tab}).bindings) == expected
    for ambiguous in (is_not(either), either @ "t"):
        with pytest.raises(TypeError, match="ambiguous"):
            as_matcher({"tab": ambiguous}).match({"tab": [1, 5]})


@pytest.mark.parametrize(
    "pattern, data, expected",
    [
        (("@x", 2), (1, 2), [{"x": 1}]),
        (("@x", 2), [1, 2], [{"x": 1}]),
        (("@x", 2), (1, 3), []),
        ((), (), [{}]),
        ([..., ("@x", 0), ...], [("a", 0), ("b", 1)], [{"x": "a"}]),
        ({"l": (1, ...)}, {"l": [1, 5]}, [{}]),
    ],
)
def test_tuple_pattern(pattern, data, expected):
    assert as_matcher(pattern).match(data).bindings == expected


def test_save_as():
    save = save_as("n")
    three, items = 3 @ save, [1, "@x"] @ save
    assert three.match(3).bindings == [{"n": 3}]
    assert not three.match(4)
    assert items.match([1, 2]).bindings == [{"n": [1, 2], "x": 2}]
    assert ((lambda x: x + 1) @ save).match(5)
