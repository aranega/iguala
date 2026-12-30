# CHANGELOG

## 0.6.0

### Features

* Add support for many types in `match(...)`, e.g: `match(A, B)`, or `match(A | B)` with Python >= 3.10.
* Add a convenient access to the values of a variable in all the results, e.g: `result["x"]`, or `result["x"::set]` to choose the type of the collection.
* Add wildcard paths (`_`) and excluding paths, e.g: `!parent`.
* Add support for tuples as sequence patterns, e.g: `("@x", 2)`.
* Add `save_as` to store a value matched by a pattern that is not a matcher yet, e.g: `[1, 2] @ save_as("x")`.
* Objects that are not matchers can be used directly in patterns, they are compared by identity.

### Changes

* `@` on a name that is already bound now checks that the values are equal, as `"@x"` does, instead of overwriting it.
* Mixing a list pattern and another pattern with `|` is refused inside `is_not(...)`, `@` or a lambda when it is applied on a property, as it is ambiguous.
* Drop the support of Python 3.7.

### Fixes

* Fix missing solutions when a named list wildcard is used many times, e.g: `["*a", "*a", "@x"]`.
* Fix lambdas that generate a list pattern for a property, e.g: `match(A)["x": "@x", "l": lambda x: [x, ...]]`.
* The order of the properties in a pattern has no impact anymore on lambdas and on `is_not("@x")`.
* `is_not(lambda ...)` now waits for the variables of the lambda.
* Fix `|` between list patterns on a property.

### Misc.

* New implementation of the sequence matcher relying on generators, which makes it faster.


## 0.5.2

### Fixes

* Fix issue in the regex matcher where `None` was actually used as target for the regex.


## 0.5.1

### Fixes

* Fix issue in the dict matcher, the path were badly interpreted.


## 0.5.0

### Features

* Add new syntax to describe patterns and matchers

### Fixes

* Fix issue with `or` matcher. The matcher was cutting some search branch way too early, resulting in incomplete behaviors in some cases.



## 0.4.0

### Features

* Add support for classes with `__slots__`

### Fixes

* Fix issue with matcher wrappers and collections. When a container matcher (`SaveNodeMatcher` or `NotMatcher`) is used, it needs to be considered as a collection matcher only if the matcher it wrapps is a collection matcher.


### Misc.

* More tests

## 0.3.0

### Features

* Add support for logical "or" matching
* Add support/compatiblity with Python's pattern-matching syntax

## 0.2.0

### Features

* Add support for matcher generators (syntax is directly bound to lambdas)
* Add support for conditional matcher using lambdas
* Add support for regex matchers
* Add support for range matchers

## 0.1.0

Initial version of `iguala`:

### Features

* support for matching literals
* support for matching objects
* support for matching dictionary
* support for paths
    * direct
    * recursive
* support for negative matcher (first implementation)
* support for wildcards
* support for wildcards for sequences
* first version of documentation (in `README.md`)
