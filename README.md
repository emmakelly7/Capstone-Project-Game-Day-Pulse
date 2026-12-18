# DS2002 Capstone: ACC Reality Check

## Team Members
- Emma Kelly
- Anastacia Oliynyk
- Caroline Tracey

## Project Overview

This project looks at ACC men's basketball teams and if they are as good as their records suggest or whether their success can be attributed to them playing weaker opponents. We combine Bart Torvik's team ratings with ESPN game results and box scores to evaluate team performance, strength of schedule, scoring efficiency, player contributions, and the predictive accuracy of team ratings.

The project uses Python for data extraction and transformation, SQLite for data storage and analysis, Matplotlib for visualization, and FastAPI for publishing our results.

## Data Sources

### Bart Torvik

- Daily team ratings: https://barttorvik.com/2027_team_results.csv
- Historical ratings archive: https://barttorvik.com/timemachine/bundles/2027_team_results_daily.zip
- Manual snapshot collection began on December 14, 2026.
- Historical ratings were retrieved on December 16, 2026, covering November 1 through December 15.

### ESPN

- Scoreboard: https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard
- Game summaries: https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/summary

ESPN provides game results, team statistics, player statistics, and box scores. Game timestamps are converted from UTC to Eastern Time.

## Running the Notebook

1. Download the project notebook from this repository.
2. Open the notebook in Google Colab.
3. Follow the data collection instructions in the notebook, including uploading the Bart Torvik CSV files when necessary.
4. Run the cells sequentially from top to bottom.
5. The pipeline creates and populates the SQLite database, acc.db.
6. Run the SQL analysis, visualizations, and API testing cells.

## Database Structure

The SQLite database contains six tables:

| Table | Description |
|---|---|
| teams | Team identifiers, names, conference membership, and ACC status |
| team_crosswalk | Mapping between ESPN and Bart Torvik team names |
| ratings | Daily team ratings and efficiency statistics |
| games | Game dates, participating teams, and final scores |
| team_games | Team-level box scores, possessions, margins, and efficiency statistics |
| player_games | Individual player statistics for each game |

## Published API

The FastAPI application is hosted on PythonAnywhere and reads directly from the SQLite database.

Live API: https://emmakelly77.pythonanywhere.com

Interactive documentation: https://emmakelly77.pythonanywhere.com/docs

### API Routes

| Route | Description |
|---|---|
| /teams | Returns all 18 ACC teams with records, efficiency margins, average opponent Barthag, and performance labels |
| /teams/{team} | Returns a team's summary and its five most recent games |
| /games?date=YYYY-MM-DD | Returns games played on a specified Eastern date |
| /matchup?a=Duke&b=Virginia | Compares two teams, identifies the favorite, and returns rating gaps |
| /leaders?stat=points | Ranks ACC players by points, rebounds, assists, steals, or blocks per game |

The API uses parameterized SQL queries and includes error handling for unknown teams and unsupported statistics.

## Reflection

The project reflection is at the end of the notebook.

## Presentation Slides

[[ACC Reality Check Presentation](https://docs.google.com/presentation/d/1nZgZzDhpz4AdLkb-lDRaDufbuvbRsBbViWOLdbPoclY/edit)
](https://docs.google.com/presentation/d/1OwpdpIn0jVSYkHc-CAfSqKI5lP5mM_CH/edit?slide=id.p1#slide=id.p1)
## Recorded Presentation

Video link: To be added before final submission.
