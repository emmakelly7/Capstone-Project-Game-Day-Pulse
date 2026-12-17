import sqlite3
from pathlib import Path
from contextlib import closing
from datetime import date

from fastapi import FastAPI, HTTPException

app = FastAPI(
    title="ACC Reality Check API",
    description="ACC basketball statistics using ESPN and Bart Torvik data",
    version="1.0"
)

DB_PATH = Path(__file__).resolve().parent.parent / "acc.db"

# Database helper
def query(sql, params=()):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]


# Find an ACC team by name
def find_team(name):
    result = query("""
        SELECT *
        FROM teams
        WHERE is_acc = 1
        AND (
            LOWER(torvik_name) = LOWER(?)
            OR LOWER(espn_name) = LOWER(?)
            OR team_id = ?
        )
    """, (name, name, name))

    if not result:
        raise HTTPException(
            status_code=404,
            detail="ACC team not found"
        )

    return result[0]


# Homepage
@app.get("/")
def home():
    return {
        "project": "ACC Reality Check",
        "description": "ACC basketball statistics",
        "documentation": "/docs",
        "routes": [
            "/teams",
            "/teams/{team}",
            "/games?date=YYYY-MM-DD",
            "/matchup?a=Duke&b=Virginia",
            "/leaders?stat=points"
        ]
    }


# Route 1: All ACC teams
@app.get("/teams")
def get_teams():
    return query("""
        WITH latest_ratings AS (
            SELECT *
            FROM ratings
            WHERE snapshot_date = (
                SELECT MAX(snapshot_date)
                FROM ratings
            )
        )
        SELECT
            t.team_id,
            t.torvik_name AS team,
            CASE
                WHEN r.efficiency_margin >= 25 THEN 'High efficiency'
                WHEN r.efficiency_margin >= 15 THEN 'Moderate efficiency'
                WHEN r.efficiency_margin >= 0 THEN 'Positive efficiency'
                ELSE 'Negative efficiency'
            END AS short_label,
            COUNT(tg.game_id) AS games_played,
            SUM(tg.win) AS wins,
            COUNT(tg.game_id) - SUM(tg.win) AS losses,
            SUM(tg.win) || '-' ||
                (COUNT(tg.game_id) - SUM(tg.win))
                AS record,
            ROUND(100.0 * AVG(tg.win), 2)
                AS win_percentage,
            r.barthag,
            r.efficiency_margin,
            ROUND(AVG(opr.barthag), 4)
                AS avg_opponent_barthag
        FROM teams t
        JOIN team_games tg
            ON t.team_id = tg.team_id
        LEFT JOIN latest_ratings r
            ON t.torvik_name = r.torvik_name
        LEFT JOIN teams opp
            ON tg.opponent_id = opp.team_id
        LEFT JOIN latest_ratings opr
            ON opp.torvik_name = opr.torvik_name
        WHERE t.is_acc = 1
        GROUP BY t.team_id
        ORDER BY r.efficiency_margin DESC
    """)


# Route 2: Individual team and last five games
@app.get("/teams/{team}")
def get_team(team: str):
    selected = find_team(team)

    summary = next(
        (
            row for row in get_teams()
            if row["team_id"] == selected["team_id"]
        ),
        None
    )

    recent_games = query("""
        SELECT
            tg.game_date,
            COALESCE(
                opp.torvik_name,
                opp.espn_name
            ) AS opponent,
            tg.location,
            tg.points_for,
            tg.points_against,
            tg.margin,
            tg.win
        FROM team_games tg
        JOIN teams opp
            ON tg.opponent_id = opp.team_id
        JOIN games g
            ON tg.game_id = g.game_id
        WHERE tg.team_id = ?
        ORDER BY g.start_time_utc DESC, tg.game_id DESC
        LIMIT 5
    """, (selected["team_id"],))

    return {
        "summary": summary,
        "last_five_games": recent_games
    }


# Route 3: Games on a specified Eastern date
@app.get("/games")
def get_games(date: date):
    return query("""
        SELECT
            g.game_id,
            g.game_date,
            h.espn_name AS home_team,
            a.espn_name AS away_team,
            g.home_score,
            g.away_score,
            g.neutral_site
        FROM games g
        JOIN teams h
            ON g.home_team_id = h.team_id
        JOIN teams a
            ON g.away_team_id = a.team_id
        WHERE g.game_date = ?
        ORDER BY g.start_time_utc
    """, (date.isoformat(),))


# Route 4: Compare two ACC teams
@app.get("/matchup")
def get_matchup(a: str, b: str):
    team_a = find_team(a)
    team_b = find_team(b)

    if team_a["team_id"] == team_b["team_id"]:
        raise HTTPException(
            status_code=400,
            detail="Select two different teams"
        )

    def latest_rating(team_name):
        rows = query("""
            SELECT
                torvik_name AS team,
                snapshot_date,
                barthag,
                efficiency_margin
            FROM ratings
            WHERE torvik_name = ?
            AND snapshot_date = (
                SELECT MAX(snapshot_date)
                FROM ratings
            )
        """, (team_name,))

        if not rows:
            raise HTTPException(
                status_code=404,
                detail="Rating not found"
            )

        return rows[0]

    rating_a = latest_rating(team_a["torvik_name"])
    rating_b = latest_rating(team_b["torvik_name"])

    if rating_a["barthag"] > rating_b["barthag"]:
        favorite = rating_a["team"]
    elif rating_b["barthag"] > rating_a["barthag"]:
        favorite = rating_b["team"]
    else:
        favorite = None

    return {
        "team_a": rating_a,
        "team_b": rating_b,
        "favorite": favorite,
        "efficiency_margin_gap": round(
            abs(
                rating_a["efficiency_margin"] -
                rating_b["efficiency_margin"]
            ), 2
        ),
        "barthag_gap": round(
            abs(
                rating_a["barthag"] -
                rating_b["barthag"]
            ), 4
        )
    }


# Route 5: ACC player leaders
@app.get("/leaders")
def get_leaders(stat: str = "points"):
    allowed_stats = {
        "points": "points",
        "rebounds": "rebounds",
        "assists": "assists",
        "steals": "steals",
        "blocks": "blocks"
    }

    stat = stat.lower()

    if stat not in allowed_stats:
        raise HTTPException(
            status_code=400,
            detail="Invalid stat. Choose points, rebounds, "
                   "assists, steals, or blocks."
        )

    column = allowed_stats[stat]

    results = query(f"""
        WITH player_stats AS (
            SELECT
                pg.player_id,
                pg.player_name AS player,
                t.torvik_name AS team,
                COUNT(*) AS games_played,
                SUM(pg.{column}) AS total,
                AVG(pg.{column}) AS per_game
            FROM player_games pg
            JOIN teams t
                ON pg.team_id = t.team_id
            WHERE t.is_acc = 1
            GROUP BY
                pg.player_id,
                pg.player_name,
                pg.team_id
        )
        SELECT
            RANK() OVER (
                ORDER BY per_game DESC
            ) AS rank,
            player,
            team,
            games_played,
            total,
            ROUND(per_game, 2) AS per_game
        FROM player_stats
        ORDER BY rank, player
    """)

    return {
        "stat": stat,
        "leaders": results
    }
