from scoring import quality_score


def test_score_subtracts_penalties():
    issues = [{"severity": "HIGH"}, {"severity": "LOW"}]
    assert quality_score(issues) == 89


def test_score_never_goes_below_zero():
    assert quality_score([{"severity": "HIGH"}] * 20) == 0