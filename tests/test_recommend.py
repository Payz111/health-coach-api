from importlib import import_module


def test_recommend_thresholds(recommend_fixture):
    """Table-driven test for acwr -> decision mapping.

    Imports are deferred to test runtime so collection succeeds even when
    src/ is not implemented; runtime import will error and the test will fail
    (harness shows red as required).
    """
    recommend = import_module("src.ml.recommend")

    for case in recommend_fixture["cases"]:
        acwr = case["acwr"]
        expected = case["expected"]
        decision = recommend.decide(acwr)
        assert decision == expected, f"acwr={acwr} -> expected {expected}, got {decision}"
