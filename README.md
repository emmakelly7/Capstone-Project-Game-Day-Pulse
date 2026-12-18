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

Our final dataset covers November 1 through December 16, 2026, and contains 46 ESPN scoreboards and 214 game summaries. The final data cutoff was December 16, 2026.

## Running the Notebook

1. Download the project notebook from this repository.
2. Open the notebook in Google Colab.
3. Select Runtime → Restart session and run all.
4. The notebook automatically clones the GitHub repository and accesses the saved raw data using relative file paths. No manual file uploads are required.
5. The pipeline creates and populates the SQLite database, `acc.db`.
6. The notebook executes all six SQL analyses, generates the visualizations, and tests the published API.

The notebook has been successfully tested in a fresh Colab runtime, including rebuilding the database from scratch.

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

**1. The Crosswalk:** One of the issues we found was that ESPN and Bart Torvik did not always use the same names for teams. We standardized the names by converting them to lowercase, removing punctuation, and standardizing abbreviations. However, there were still multiple teams that did not  automatically match. For example, Miami and Miami FL, UConn and Connecticut, and Ole Miss and Mississippi. We created a manual crosswalk to fix this, and Adams State was the only unmatched team because it did not have a corresponding Torvik rating. We were able to match all of the ACC teams. If one ACC school had gone unmatched, its game results might not have been connected to its efficiency ratings, which could have impacted our calculations and comparisons. We also made our crosswalk into a CSV file and checked that all of the rows matched the crosswalk from our notebook. This highlighted the significance of checking the data before analyzing it.

**2. A Pipeline Decision:** One decision we made was to leave out the  opponents that did not have ratings from the strength-of-schedule calculation, but we decided to keep their game results. California played Adams State, which did not have a corresponding Bart Torvik rating. We could have assigned Adams State a Barthag of zero or estimated its rating based on other teams. However, choosing to do either one of these would have created an idea that was not supported by the data. If we had assigned it a zero, it would have lowered California's average opponent Barthag, and it could have changed its strength-of-schedule ranking. We also could have gotten rid of the game entirely, but that would have impacted California's record and other statistics. We decided that keeping the game but leaving out the missing rating from calculations that required it was the best choice.

**3. Trust:** If our pipeline ran automatically every morning for the rest of the season, I think the extraction process would be the most likely part to break. We had difficulties getting the Bart Torvik CSV directly through Colab because the website restricted automated requests. We had to manually download and upload the files instead. ESPN's API could also change its structure, which could cause our code to stop identifying certain fields or getting complete box scores. To identify these problems, we could use automated checks that make sure that each new rating contains the expected teams, that all 18 ACC teams are matched, and that each completed game has two corresponding team-game observations. We could also make notifications for failed requests or unexpected changes in row counts, which would be important because a pipeline could appear to run well while producing incomplete data. For our final submission, we stored our raw data in GitHub and successfully tested whether the notebook could rebuild the database from scratch and make the results reproducible without relying on manually uploaded files.

**4. Our Numbers and Torvik's:** One example of when our calculations told a different story from Torvik's ratings was Louisville's defensive efficiency. We calculated that Louisville had 104.24 points per 100 possessions, and Torvik adjusted defensive efficiency was 97.78. Our calculation made Louisville's defense appear weaker than its adjusted rating made it seem. However, we also found that Louisville had the strongest schedule in the ACC, and they had an average opponent Barthag of 0.6871. Because of this, I would place more weight on Torvik's adjusted efficiency when looking at Louisville's defensive ability compared to other teams because it takes into account the strength of its opponents. However, our calculation is still important because it shows what actually happened during the games. This demonstrates the importance of calculations in creating a certain narrative.

**5. Teamwork:** We meant to divide the project among the three of us evenly to ensure that each person could contribute to different aspects. However, communication and coordination became difficult, particularly as we got closer to the deadline. Emma ended up taking responsibility for a substantial portion of the work. She worked on developing the pipeline, completing the SQL analysis, creating the visualizations, publishing and testing the API, and organizing the GitHub repository. Caroline and Emma presented, because unfortunately, Anastacia was not communicative after saying she was available. If we had another week, we would establish more specific individual responsibilities and internal deadlines earlier in the project. We would also schedule regular meetings to make sure everyone was making progress and understood how their work connected to the rest of the project. This experience demonstrated the importance of communication and accountability when working on a project.

## Presentation Slides

[ACC Reality Check Presentation](./ACC_Reality_Check_Presentation.pdf)

## Recorded Presentation

https://drive.google.com/file/d/1Xc7AJup54UyZD9T3i2QSarYCcjZwEBa1/view?usp=sharing
