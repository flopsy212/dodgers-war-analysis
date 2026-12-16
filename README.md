# NL West 打線比較

年度・打順・チームをそろえて、打線のどこに差があるかを調べる Streamlit アプリです。
**選手と成績はすべて架空**です。5つのチーム名は比較用のラベルです。

[公開デモ](https://dodgers-war-analysis-n2ayxkwwwkftewh7crwyv4.streamlit.app/) · [CSV](nl_west_2022_2024_stats.csv) · [計算式](lineup.py) · [テスト](tests/test_dashboard.py) · [起動](#ローカルで試す)

<picture>
  <source media="(max-width: 640px)" srcset="docs/baseball-mobile.png">
  <img src="docs/baseball.png" alt="2024年の架空の打線を1番から9番まで比較。最高OPSはDodgersの7番P07で1.040。Padresの7番は0.642。">
</picture>

- **入力**　2022〜2024年を想定した45人の打撃記録。1人1年につき1行、合計135行です。
- **出力**　単年の選手ランキング、チームごとの平均線、打順別ヒートマップ、計算元の表を表示します。
- **デモで試す**　初期表示の18人から[移籍者に絞る](#比較例)と、前年と所属チームが異なる2人が残ります。

## ローカルで試す

公開アプリは休止中の場合があります。依存関係の導入後は、ネットワーク接続やAPIキーを使わずに試せます。
Python 3.11 以上が必要です。Windows と Python 3.13.2 で動作を確認しました。

~~~powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python generate_3yr_stats.py
.\.venv\Scripts\python -m unittest discover -s tests -v
.\.venv\Scripts\python -m streamlit run Streamlit.py
~~~

macOS・Linux では、2行目以降の Python を `.venv/bin/python` に読み替えてください。
CSVは同梱済みです。3行目は同じファイルを再生成する手順なので、起動だけなら省略できます。
起動ファイル名の先頭は大文字の `S` です。

## 比較例

1. 2024年、Dodgers と Padres のまま「前年から所属チームが変わった選手のみ」をオンにします。
2. 2番の P38 と P02 が残ります。ヒートマップで見ると OPS はそれぞれ 0.724 と 0.993 です。
3. 指標を WAR に替えると、同じ2人の値は 1.2 と 5.9 です。年を2022年にすると、前年情報がないため対象者がいない旨を表示します。

## 再現と集計のルール

[生成処理](generate_3yr_stats.py) は乱数の種を固定し、各年に5チーム、各チームに1〜9番を用意します。
2023年は1番、2024年は2番の選手をチーム間で順に移動させています。
[読み込み処理](lineup.py) は選手と年度の重複、打順の欠落、空欄、打数や安打数の矛盾を検出してから指標を計算します。
所属の変化は全チームの履歴を使って判定し、その後に画面の条件で絞ります。

|項目|定義|
|---|---|
|AB / H / BB|打数、安打数、四球数。このサンプルでは死球と犠飛を0と仮定します。|
|2B / 3B / HR|二塁打、三塁打、本塁打の本数|
|AVG|安打数 ÷ 打数|
|[OPS](https://www.mlb.com/glossary/standard-stats/on-base-plus-slugging)|出塁率（OBP）と長打率（SLG）の和。OBP = (H + BB) ÷ (AB + BB)、SLG = (H + 2B + 2×3B + 3×HR) ÷ AB|
|[WAR](https://www.mlb.com/glossary/advanced-stats/wins-above-replacement)|代替選手と比べた勝利への貢献度。守備なども関係するため、このデモでは独立した模擬値を入力します。|
|New|同じ選手IDの前年チームと当年チームが異なる場合に真。初年度は判定対象外として偽を格納します。|

平均線は選択した年・チーム・移籍条件に合う選手の算術平均です。
チーム全打席を合算した率や3年通算の成績を示すものではありません。
たとえば P07 の2024年の OPS は (137 + 87) ÷ (422 + 87) + (137 + 36 + 2 + 78) ÷ 422 で、表示時に小数第3位まで丸めます。

## 検証とデータの由来

テストでCSVの再生成、135行の一意性、移籍者数、指標の計算、不正なデータの拒否を確認します。
Streamlit の AppTest で初期表示、チーム選択、4指標とグラフの連動、移籍者の抽出、該当者ゼロ、チーム未選択を確認します。

旧データは選手行とランキングが混在し、対象年と再配布条件を特定できませんでした。
現在のデモは同梱スクリプトだけで生成し、外部の成績表、選手名、画像を使いません。
実際の戦力評価や移籍の効果測定には利用できません。

---

[作品一覧](https://github.com/flopsy212)　·　関連作品　[同じStreamlitで商談の受注率を比較する](https://github.com/flopsy212/crm-kpi-dashboard)
