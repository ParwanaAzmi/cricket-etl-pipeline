import pytest

from etl.transform import check_quality, transform

SAMPLE = {"data": [{
    "id": "m1", "name": "A vs B", "matchType": "T20", "teams": ["A", "B"],
    "score": [{"r": 150, "w": 6, "o": 20, "inning": "A Inning 1"}],
}]}


def test_flattens_and_removes_duplicates():
    matches, scores = transform({"data": SAMPLE["data"] * 2})
    assert len(matches) == 1 and len(scores) == 1
    assert matches[0]["match_type"] == "t20"


def test_handles_empty_response():
    assert transform({"data": None}) == ([], [])


def test_rejects_impossible_wickets():
    matches, scores = transform(SAMPLE)
    scores[0]["wickets"] = 11
    with pytest.raises(ValueError):
        check_quality(matches, scores)
