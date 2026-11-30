from real_read_demo import run


def test_only_designated_read_reaches_real_reader():
    result = run()
    assert result["passed"]
    assert result["reader_calls"] == 1
    assert result["digest_matches"]
    assert "reason=path_not_allowed" in result["decisions"][1]
    assert "reason=tool_not_allowed" in result["decisions"][2]
