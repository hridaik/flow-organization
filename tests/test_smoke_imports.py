"""Smoke tests for the Phase 0 package scaffold."""


def test_core_modules_import() -> None:
    import src.metrics
    import src.ou_model
    import src.plotting

    assert src.ou_model is not None
    assert src.metrics is not None
    assert src.plotting is not None

