import os

import psycopg2
from psycopg2.extras import execute_batch

MATCH_SQL = """
INSERT INTO matches (match_id, name, match_type, status, venue,
                     start_time_utc, team_1, team_2, match_ended)
VALUES (%(match_id)s, %(name)s, %(match_type)s, %(status)s, %(venue)s,
        %(start_time_utc)s, %(team_1)s, %(team_2)s, %(match_ended)s)
ON CONFLICT (match_id) DO UPDATE SET
    name = EXCLUDED.name, match_type = EXCLUDED.match_type,
    status = EXCLUDED.status, venue = EXCLUDED.venue,
    start_time_utc = EXCLUDED.start_time_utc,
    team_1 = EXCLUDED.team_1, team_2 = EXCLUDED.team_2,
    match_ended = EXCLUDED.match_ended, updated_at = now();
"""

SCORE_SQL = """
INSERT INTO innings (match_id, inning, runs, wickets, overs)
VALUES (%(match_id)s, %(inning)s, %(runs)s, %(wickets)s, %(overs)s)
ON CONFLICT (match_id, inning) DO UPDATE SET
    runs = EXCLUDED.runs, wickets = EXCLUDED.wickets,
    overs = EXCLUDED.overs, updated_at = now();
"""


def load(matches: list[dict], scores: list[dict]) -> None:
    connection = psycopg2.connect(os.environ["WAREHOUSE_DSN"])
    try:
        with connection, connection.cursor() as cursor:  # one transaction
            execute_batch(cursor, MATCH_SQL, matches)
            execute_batch(cursor, SCORE_SQL, scores)
    finally:
        connection.close()
