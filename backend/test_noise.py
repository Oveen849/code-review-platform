from noise import remove_noise

ISSUES = [{"message": "Use of assert detected. Example."}]


def test_hides_assert_in_test_files():
    assert remove_noise("backend/test_app.py", ISSUES) == []


def test_keeps_assert_in_normal_files():
    assert remove_noise("backend/app.py", ISSUES) == ISSUES