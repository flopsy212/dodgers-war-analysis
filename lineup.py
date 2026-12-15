"""Validate one row per player-season before calculating display metrics."""

import pandas as pd

from generate_3yr_stats import COLUMNS, DATA_FILE, SEASONS, TEAMS


def load_stats(path=DATA_FILE):
    frame = pd.read_csv(path)
    if tuple(frame.columns) != COLUMNS or frame.isna().any().any():
        raise ValueError("見出しの不一致または欠損値があります。")
    for name in set(COLUMNS) - {"Team", "Player"}:
        values = pd.to_numeric(frame[name], errors="coerce")
        if values.isna().any() or values.abs().eq(float("inf")).any():
            raise ValueError(f"{name} に有効な数値を指定してください。")
        if name != "WAR" and ((values < 0) | (values % 1 != 0)).any():
            raise ValueError(f"{name} は非負整数です。")
        frame[name] = values
    if frame.duplicated(["Season", "Player"]).any():
        raise ValueError("同一年度の選手が重複しています。")

    expected = pd.MultiIndex.from_product([SEASONS, TEAMS, range(1, 10)])
    actual = pd.MultiIndex.from_frame(frame[["Season", "Team", "Order"]])
    if len(actual) != len(expected) or not expected.isin(actual).all():
        raise ValueError("各年・各チームで打順1〜9を1回ずつ指定してください。")
    if not frame.Player.astype(str).str.fullmatch(r"P(0[1-9]|[1-3][0-9]|4[0-5])").all():
        raise ValueError("選手IDは P01〜P45 です。")
    if ((frame.AB == 0) | (frame.H > frame.AB)
            | (frame["2B"] + frame["3B"] + frame.HR > frame.H)).any():
        raise ValueError("打数・安打数・長打数の関係に矛盾があります。")

    frame = frame.sort_values(["Season", "Team", "Order"])
    previous = frame.groupby("Player").Team.shift()
    frame["New"] = previous.notna() & previous.ne(frame.Team)
    bases = frame.H + frame["2B"] + 2 * frame["3B"] + 3 * frame.HR
    # Synthetic roster assumes zero HBP and sacrifice flies.
    frame["OBP"] = (frame.H + frame.BB) / (frame.AB + frame.BB)
    frame["SLG"] = bases / frame.AB
    frame["AVG"] = frame.H / frame.AB
    frame["OPS"] = frame.OBP + frame.SLG
    return frame
