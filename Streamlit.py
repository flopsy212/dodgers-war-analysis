"""Streamlit entry point. Keep this file name for the deployed application."""

import altair as alt
import streamlit as st

from generate_3yr_stats import SEASONS, TEAMS
from lineup import load_stats

COLORS = ["#2467AE", "#A96013", "#B64325", "#882F62", "#276C61"]
METRICS = {
    "OPS": ("出塁率と長打率の和", ".3f"),
    "WAR": ("代替選手と比べた勝利への貢献度。デモ用の独立した入力値", ".1f"),
    "AVG": ("打率。安打数を打数で割った値", ".3f"),
    "HR": ("本塁打数", ".0f"),
}


def render_charts(rows, metric, number_format):
    active = [team for team in TEAMS if team in set(rows.Team)]
    colors = alt.Color(
        "Team:N", title="チーム",
        scale=alt.Scale(domain=active, range=[COLORS[TEAMS.index(team)] for team in active]),
        legend=alt.Legend(orient="bottom"),
    )
    tooltip = [
        alt.Tooltip("Team:N", title="チーム"),
        alt.Tooltip("Player:N", title="選手"),
        alt.Tooltip("Order:O", title="打順"),
        alt.Tooltip(f"{metric}:Q", format=number_format),
    ]
    ranking, heatmap = st.tabs(["選手ランキング", "打順別ヒートマップ"])
    with ranking:
        st.caption("破線は表示中の各チームの選手平均。棒にカーソルを合わせると詳細が出ます。")
        base = alt.Chart(rows)
        bars = base.mark_bar(cornerRadiusEnd=3).encode(
            x=alt.X(f"{metric}:Q", title=metric),
            y=alt.Y("Player:N", sort=rows.Player.tolist(), title=None),
            color=colors, tooltip=tooltip,
        )
        lines = base.mark_rule(strokeDash=[5, 4], strokeWidth=2).encode(
            x=alt.X(f"mean({metric}):Q"),
            color=colors,
            tooltip=["Team:N", alt.Tooltip(f"mean({metric}):Q", title="平均", format=".3f")],
        )
        st.altair_chart((bars + lines).properties(height=max(120, 24 * len(rows))), width="stretch")
    with heatmap:
        st.caption("同じ打順でチームを比較。濃い色ほど値が大きく、空きは選手が抽出されなかった打順です。")
        base = alt.Chart(rows).encode(
            x=alt.X("Order:O", title="打順", scale=alt.Scale(domain=list(range(1, 10)))),
            y=alt.Y("Team:N", title=None),
            tooltip=tooltip,
        )
        value = alt.Color(f"{metric}:Q", scale=alt.Scale(scheme="blues"), legend=None)
        tiles = base.mark_rect(stroke="white").encode(color=value)
        threshold = (rows[metric].min() + rows[metric].max()) / 2
        labels = base.mark_text(fontWeight="bold").encode(
            text=alt.Text(f"{metric}:Q", format=number_format),
            color=alt.condition(alt.datum[metric] > float(threshold), alt.value("white"), alt.value("#111827")),
        )
        st.altair_chart((tiles + labels).properties(height=55 * rows.Team.nunique()), width="stretch")


def main():
    st.set_page_config(page_title="打線比較 | NL West", layout="wide")
    st.title("NL West 打線比較")
    st.caption("架空データの分析デモ  ·  5チーム × 9人 × 3季  ·  実在選手の成績や移籍とは無関係です。")
    try:
        data = load_stats()
    except (ValueError, OSError):
        st.error("サンプルを読み込めません。python generate_3yr_stats.py で再生成してください。")
        return

    first, second, third = st.columns([1, 1, 3])
    season = first.selectbox("年度", SEASONS, index=len(SEASONS) - 1)
    metric = second.selectbox("指標", list(METRICS))
    teams = third.multiselect("チーム", TEAMS, default=TEAMS[:2])
    only_new = st.checkbox("前年から所属チームが変わった選手のみ")
    if not teams:
        st.info("比較するチームを選択してください。")
        return
    rows = data.loc[data.Season.eq(season) & data.Team.isin(teams)]
    if only_new:
        rows = rows.loc[rows.New]
    if rows.empty:
        st.info("該当する選手はいません。初年度は前年の情報がないため移籍判定の対象外です。")
        return
    rows = rows.sort_values([metric, "Player"], ascending=[False, True])
    explanation, number_format = METRICS[metric]
    leader = rows.iloc[0]
    st.subheader(f"{season}年の{metric}  ·  {explanation}")
    st.caption("単年の値を表示。平均は選手ごとの単純平均です。打席数による重み付けはしていません。")
    count, changes, best = st.columns(3)
    count.metric("対象選手", f"{len(rows)}人")
    changes.metric("移籍者", f"{int(rows.New.sum())}人" if season != SEASONS[0] else "判定対象外")
    best.metric(f"最高{metric}  ·  {leader.Player} ({leader.Team})", format(leader[metric], number_format))
    render_charts(rows, metric, number_format)
    st.subheader("集計の内訳")
    st.dataframe(rows.reset_index(drop=True), hide_index=True, width="stretch")


main()
