# Cricket ETL pipeline

[![CI](https://github.com/ParwanaAzmi/cricket-etl-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/ParwanaAzmi/cricket-etl-pipeline/actions/workflows/ci.yml)

```
CricketData API -> raw JSON -> Python transform + checks -> PostgreSQL
                      (orchestrated hourly by Airflow)
```

## Run it
1. Get a free key at https://cricketdata.org (100 calls a day on the free plan).
2. Copy `.env.example` to `.env` and add the key (`copy` on Windows, `cp` on Mac or Linux). On Linux, set `AIRFLOW_UID` to the output of `id -u`.
3. `docker compose up`
4. Open http://localhost:8080. The username is `admin`; the password is in the `docker compose logs airflow` output.
5. Turn on the `cricket_etl` DAG and trigger it.
6. Query the data: `docker compose exec warehouse psql -U cricket`

### Analytics query
Run the bundled analysis queries against the PostgreSQL warehouse:

```bash
docker compose exec -T warehouse psql -U cricket < sql/analysis.sql
```

PostgreSQL is exposed on host port **5433** (container port `5432`).

## Test
`pip install -r requirements.txt`, then `python -m pytest`

## Project structure
```text
.
├── .github/
│   └── workflows/
│       └── ci.yml
├── dags/
│   └── cricket_etl.py
├── data/
│   └── raw/
├── etl/
│   ├── extract.py
│   ├── transform.py
│   └── load.py
├── sql/
│   ├── schema.sql
│   └── analysis.sql
├── tests/
│   └── test_transform.py
├── .env.example
├── docker-compose.yml
└── requirements.txt
```

## Design choices
- Raw responses are kept, so data can be reprocessed without calling the API.
- Upserts make reruns safe. History builds up across runs.

## A problem I hit and fixed
The API sometimes put both team names in one innings label, such as
`thailand,uzbekistan inning 1`. I changed the transform step to assign the
innings to the team that did not already have one, removed 10 bad rows, and
reloaded from the saved raw files without calling the API again.

## Data note
`match_type` comes from the API. Domestic one-day games, such as the
Vijay Hazare Trophy, appear as `odi`.

## Sample output
Highest T20 innings from one run:

| Match | Innings | Runs |
|---|---|---|
| Thailand vs Philippines, Final | Thailand | 152 |
| Thailand vs Uzbekistan, 3rd T20I | Thailand | 138 |
| Thailand vs Philippines, Final | Philippines | 132 |

## Limitations
- Reads only the first page of current matches.
- Airflow standalone mode is for local development.
