import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from streamlit.testing.v1 import AppTest

from generate_3yr_stats import DATA_FILE, write_csv
from lineup import load_stats


class StatsTests(unittest.TestCase):
    def test_seeded_csv_matches_delivery(self):
        with TemporaryDirectory() as folder:
            sample = Path(folder) / "fixture.csv"
            write_csv(sample)
            self.assertEqual(DATA_FILE.read_text(), sample.read_text())

    def test_year_team_counts_and_transfers(self):
        stats = load_stats()
        self.assertEqual((len(stats), stats.Player.nunique()), (135, 45))
        self.assertEqual(stats.groupby(["Season", "Team"]).size().tolist(), [9] * 15)
        self.assertEqual(stats.groupby("Season").New.sum().tolist(), [0, 5, 5])
        p02 = stats[stats.Player == "P02"]
        self.assertEqual(p02.Team.tolist(), ["Dodgers", "Dodgers", "Padres"])
        self.assertEqual(p02.New.tolist(), [False, False, True])

    def test_ops_from_raw_counts(self):
        stats = load_stats()
        row = stats[(stats.Season == 2024) & (stats.Player == "P07")].iloc[0]
        self.assertAlmostEqual(row.AVG, 137 / 422)
        self.assertAlmostEqual(row.OPS, (137 + 87) / (422 + 87) + (137 + 36 + 2 + 26 * 3) / 422)

    def test_invalid_inputs(self):
        raw = pd.read_csv(DATA_FILE)
        with TemporaryDirectory() as folder:
            path = Path(folder) / "broken.csv"
            for case in (raw.iloc[:-1], pd.concat([raw, raw.head(1)]), raw.assign(AB=0),
                         raw.assign(H=1), raw.assign(WAR=None), raw.assign(Team="unknown"),
                         raw.assign(Player="P46"), raw.assign(HR=4.5), raw.drop(columns="Season")):
                with self.subTest(shape=case.shape):
                    case.to_csv(path, index=False)
                    with self.assertRaises(ValueError):
                        load_stats(path)


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(DATA_FILE.with_name("Streamlit.py")), default_timeout=30).run()
        self.assertFalse(self.app.exception)

    def test_initial_render(self):
        app = self.app
        self.assertEqual([card.value for card in app.metric], ["18人", "2人", "1.040"])
        self.assertEqual(app.dataframe[0].value.Player.iloc[0], "P07")
        self.assertEqual(len(app.tabs), 2)

    def test_select_team_and_change_metrics(self):
        app = self.app
        app.multiselect[0].set_value(["Padres"]).run()
        for metric in ["WAR", "AVG", "HR", "OPS"]:
            app.selectbox[1].select(metric).run()
            self.assertFalse(app.exception)
            table = app.dataframe[0].value
            self.assertEqual((len(table), set(table.Team)), (9, {"Padres"}))
            self.assertTrue(table[metric].is_monotonic_decreasing)
            self.assertIn(metric, app.metric[2].label)
            ranking, heat = (json.loads(item.proto.spec) for item in app.get("vega_lite_chart"))
            self.assertEqual(ranking["layer"][0]["encoding"]["x"]["field"], metric)
            self.assertEqual(ranking["layer"][1]["encoding"]["x"]["aggregate"], "mean")
            self.assertEqual(heat["layer"][0]["encoding"]["color"]["field"], metric)

    def test_transfer_filter_and_empty_states(self):
        app = self.app
        app.checkbox[0].check().run()
        self.assertEqual(set(app.dataframe[0].value.Player), {"P02", "P38"})
        app.selectbox[0].select(2022).run()
        self.assertFalse(app.exception)
        self.assertIn("該当する選手はいません", app.info[0].value)
        self.assertFalse(app.dataframe)
        app.multiselect[0].set_value([]).run()
        self.assertFalse(app.exception)
        self.assertIn("チームを選択", app.info[0].value)


if __name__ == "__main__":
    unittest.main()
