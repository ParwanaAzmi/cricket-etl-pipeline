import json

import pytest

from etl.transform import check_quality, transform, transform_file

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


def test_fixes_comma_joined_innings_label():
    payload = {"data": [{
        "id": "m_label",
        "name": "Thailand vs Uzbekistan",
        "matchType": "T20",
        "teams": ["Thailand", "Uzbekistan"],
        "score": [
            {"r": 120, "w": 5, "o": 20, "inning": "Thailand Inning 1"},
            {"r": 95, "w": 8, "o": 18.4, "inning": "thailand,uzbekistan inning 1"},
        ],
    }]}
    _, scores = transform(payload)
    assert [s["inning"] for s in scores] == ["thailand inning 1", "uzbekistan inning 1"]


def test_rejects_invalid_overs():
    for bad_overs in (10.6, -1.0):
        matches, scores = transform(SAMPLE)
        scores[0]["overs"] = bad_overs
        with pytest.raises(ValueError, match="Invalid overs"):
            check_quality(matches, scores)


def test_rejects_negative_runs_and_empty_name():
    matches, scores = transform(SAMPLE)
    scores[0]["runs"] = -5
    with pytest.raises(ValueError, match="Negative runs"):
        check_quality(matches, scores)

    blank_payload = {"data": [{**SAMPLE["data"][0], "name": "   "}]}
    matches, scores = transform(blank_payload)
    with pytest.raises(ValueError, match="has no name"):
        check_quality(matches, scores)


def test_transform_file_reads_utf8(tmp_path):
    raw_file = tmp_path / "raw_utf8.json"
    payload = {
        "data": [{
            "id": "m2",
            "name": "Brazil vs Argentina",
            "matchType": "t20",
            "teams": ["Brazil", "Argentina"],
            "venue": "M. Chinnaswamy — Bengaluru / São Paulo",
            "score": [{"r": 140, "w": 4, "o": 18.3, "inning": "Brazil Inning 1"}],
        }]
    }
    raw_file.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    matches, scores = transform_file(str(raw_file))
    assert len(matches) == 1 and len(scores) == 1
    assert matches[0]["venue"] == "M. Chinnaswamy — Bengaluru / São Paulo"
    assert scores[0]["runs"] == 140
