import json


def transform(payload: dict) -> tuple[list[dict], list[dict]]:
    """Flatten the nested JSON into match rows and innings score rows."""
    matches, scores = {}, {}
    for item in payload.get("data") or []:
        match_id = item.get("id")
        if not match_id:
            continue  # cannot upsert without a key
        teams = item.get("teams") or []
        matches[match_id] = {
            "match_id": match_id,
            "name": (item.get("name") or "").strip(),
            "match_type": (item.get("matchType") or "unknown").lower(),
            "status": item.get("status"),
            "venue": item.get("venue"),
            "start_time_utc": item.get("dateTimeGMT") or None,
            "team_1": teams[0] if len(teams) > 0 else None,
            "team_2": teams[1] if len(teams) > 1 else None,
            "match_ended": bool(item.get("matchEnded")),
        }
        for inning in item.get("score") or []:
            label = (inning.get("inning") or "").strip().lower()
            if not label:
                continue
            if "," in label:  # API sometimes lists both teams
                others = [(s.get("inning") or "").lower() for s in item["score"]
                          if "," not in (s.get("inning") or "")]
                waiting = [t for t in teams
                           if not any(o.startswith(t.lower() + " inning") for o in others)]
                last = label.split()[-1]
                if len(waiting) == 1 and last.isdigit():
                    label = f"{waiting[0].lower()} inning {last}"
            scores[(match_id, label)] = {
                "match_id": match_id,
                "inning": label,
                "runs": inning.get("r"),
                "wickets": inning.get("w"),
                "overs": inning.get("o"),
            }
    return list(matches.values()), list(scores.values())


def check_quality(matches: list[dict], scores: list[dict]) -> None:
    for row in matches:
        if not row["name"]:
            raise ValueError(f"Match {row['match_id']} has no name")
    for row in scores:
        if row["runs"] is not None and row["runs"] < 0:
            raise ValueError(f"Negative runs in match {row['match_id']}")
        if row["wickets"] is not None and not 0 <= row["wickets"] <= 10:
            raise ValueError(f"Bad wicket count in match {row['match_id']}")
        overs = row["overs"]
        if overs is not None:
            balls = round((overs - int(overs)) * 10)
            if overs < 0 or balls >= 6:
                raise ValueError(f"Invalid overs in match {row['match_id']}")


def transform_file(path: str) -> tuple[list[dict], list[dict]]:
    with open(path, encoding="utf-8") as file:
        matches, scores = transform(json.load(file))
    check_quality(matches, scores)
    return matches, scores
