"""Create a deterministic fictional three-season lineup without network access."""

import csv
from pathlib import Path
from random import Random

DATA_FILE = Path(__file__).with_name("nl_west_2022_2024_stats.csv")
TEAMS = ("Dodgers", "Padres", "Giants", "DBacks", "Rockies")
SEASONS = (2022, 2023, 2024)
COLUMNS = ("Season", "Team", "Order", "Player", "AB", "H", "BB", "2B", "3B", "HR", "WAR")


def generate_rows():
    rng = Random(212)
    lineup = [[f"P{team * 9 + slot:02d}" for slot in range(1, 10)]
              for team in range(len(TEAMS))]
    for year_index, season in enumerate(SEASONS):
        if year_index:
            # Rotate a single batting slot between teams each off-season.
            slot = year_index - 1
            previous = [players[slot] for players in lineup]
            for team, players in enumerate(lineup):
                players[slot] = previous[team - 1]
        for team, players in zip(TEAMS, lineup):
            for order, player in enumerate(players, start=1):
                ab = rng.randint(400, 580)
                hits = round(ab * rng.randint(205, 325) / 1000)
                walks = rng.randint(25, 88)
                doubles = rng.randint(14, 36)
                triples = rng.randint(0, 6)
                hr = rng.randint(4, min(42, hits - doubles - triples))
                # WAR is a separate mock input, not a model of real player value.
                war = rng.randint(-8, 59) / 10
                yield season, team, order, player, ab, hits, walks, doubles, triples, hr, war


def write_csv(path=DATA_FILE):
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(generate_rows())


if __name__ == "__main__":
    write_csv()
    print(f"{DATA_FILE.name}: {len(SEASONS)} seasons, {len(TEAMS) * 9} players")
