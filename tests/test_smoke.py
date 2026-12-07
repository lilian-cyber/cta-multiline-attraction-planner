def test_package_smoke() -> None:
    """Confirm that the project package can be imported."""
    import cta_red_line_planner

    assert cta_red_line_planner.__doc__

