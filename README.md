# Emotional World Model Skill

上司に「今月、開発に何日使えますか」と聞かれた。空きの確認でしょうか。ほかの企画との比較でしょうか。

> 「日数が分かると、次に何を決められますか」

空きの確認なら担当者の予定を、企画の比較なら同じ範囲での見積もりを用意します。このスキルは、相手への聞き方と返事に応じた行動を提案します。

## 同じ「いいよ」から、別の結果を想像していないか

[uv](https://docs.astral.sh/uv/) を使う場合はリポジトリ直下で次を実行します。初回は環境の取得に通信が必要です。

```sh
uv run --isolated --python 3.11 --with jsonschema==4.26.0 python -B scripts/check_output.py examples/proposal.json --fork 0 1
```

見本の最初の二案は1手目で返事も結果も分かれます。自分のファイルで試すときは、両案の返事を「いいよ」にそろえてみてください。結果だけが違うなら、「着手していい、という意味ですか。予算も決まりましたか」と、行動を変える条件を一つ確かめます。

Compare two scenarios by zero-based index. The tool finds the first difference in predicted replies or outcomes, ignoring guesses about feelings. Only the step and field names are printed. Wording may differ even when the meaning is the same.

案番号は0から。文の前後の空白を除いて比較します。手順数だけが違えば期間の見直しを促します。存在しない案、同じ番号、手順の番号ずれは終了コード2です。

## 返事を一度だけ確かめるなら？

上のコマンドの `--fork 0 1` を `--observe` に替えると、全案に共通する手順の中で、同じ反応を予測した最大グループがいちばん小さくなる最初の一手を探します。見本では1手目の `[0] [1] [2]`。最初の二案がどちらも「いいよ」なら `[0, 1] [2]` です。承認と試作で同じ返事が来ても、次にしてよいことは同じでしょうか。

手順の時間軸をそろえて使います。長さが異なると最短の案より後の手順は比較せず、その範囲を表示します。前後の空白を除いた `likely_behavior` の文面だけを照合します。言い換えや相手の本心を判定したり、実行していない案の結果を確かめたりはできません。

**One observation across all scenarios.** Use `--observe` to minimize the largest group of matching predicted replies. Ties go to the earliest shared step. Check whether differences in wording would change your decision. No replies are printed.

<details>
<summary>本実装、1日の試作、来週まで待つ場合を比べる</summary>

[回答例](examples/proposal.json)では、見積もりがまだない状況で次の3案を考えます。

| 提案 | 起こり得ること | 判断を変える情報 |
|---|---|---|
| 本実装の承認を求める | 見積もりが出るまで保留になる | 承認に必要な見積もりの範囲 |
| 試作を1日に絞る | 作業量は分かるが、ほかの案件と比べにくい | 試作で確かめることと終了条件 |
| 来週まで待つ | 準備の時間が増える一方、先に日程が埋まる | 今月の予定が決まる日 |

相手の返答があれば見込みを修正します。

</details>

## 相談を始める前に

相手は「開発担当」「上司」などの役割名で書き、個人名や顧客名を外します。結果を見たら、各解釈の根拠を実際の発言までたどってください。

<details>
<summary>指示文、出力形式、評価用ファイル</summary>

| ファイル | 内容 |
|---|---|
| [SKILL.md](SKILL.md) / [SKILL.ja.md](SKILL.ja.md) | 呼び出す条件と判断の手順 |
| [agents/emotional-world-model.md](agents/emotional-world-model.md) | 反応の仮説と将来の展開を考えるサブエージェントの指示 |
| [schemas/simulation.schema.json](schemas/simulation.schema.json) | 返却データのJSON Schema |
| [scripts/check_output.py](scripts/check_output.py) | 相談内容を表示せず、形式の誤りを報告するツール |
| [examples](examples) | マネジメント・交渉の使用例 |
| [evals/scenarios.md](evals/scenarios.md) | 評価に使う入力と期待動作 |

</details>

## 使い方

Skills CLIを使う場合は次のコマンドで導入できます。手動なら `SKILL.md`、`agents/`、`schemas/`、`scripts/`、`examples/` を同じフォルダにまとめます。

```sh
npx skills add nomuman/emotional-world-model-skill --skill emotional-world-model-skill
```

```text
$emotional-world-model-skill 新しい企画を提案したいです。
前回、上司から「今月、開発に何日使えますか」と聞かれました。見積もりはまだありません。
本実装の承認を求める、1日だけ試作する、来週まで待つ、の3案を比べてください。
```

別のエージェントを使える環境では [検討手順](agents/emotional-world-model.md) を渡します。使えない場合は一つの会話で検討し、その旨を示します。人物や事実が分からないときは、先に質問します。

[チームの担当決め](examples/management.md)と[承認に必要な条件の聞き方](examples/negotiation.md)には、相手に尋ねる言葉と、その返答で次の行動がどう変わるかを載せています。

<details>
<summary>JSON の検査とテストの実行方法</summary>

[出力形式](schemas/simulation.schema.json) は、観察事実と登場人物を各1件以上、各案の短期・長期の影響または具体的なリスクを1件以上求めます。以前の出力に空の配列や空白だけの理由があれば、観測した内容を確認し直してください。

リポジトリのルートで次のコマンドを実行します。`examples/proposal.json` を手元のファイルに置き換えても使えます。初回は `uv` が依存パッケージを取得します。

```sh
uv run --isolated --python 3.11 --with jsonschema==4.26.0 python -B scripts/check_output.py examples/proposal.json
```

見本では `Valid format. Checked 3 scenarios.` と表示されます。入力は UTF-8 で、先頭の BOM は省きます。`-` を指定すると標準入力から読みます。数値の範囲や必須項目に誤りがある場合、`$.actors[0].hypotheses[1].confidence` のように場所を示します。入力値は表示しません。終了コードは正常時が0、形式の不一致が1、ファイルやJSONの読み取りエラーが2です。

`--review` を付けると、別の案でも相手の反応とその後の状況が全手順で同じ場合に、比べる箇所を示します。文の前後の空白は無視します。同じ結果を見込む根拠があれば、無理に違いを作る必要はありません。

同じ案の繰り返し、仮説が1通りだけの箇所、各案で最初にずれた手順番号、不明点が空の箇所も示します。これらの指摘は終了コードに影響しません。

テストを実行するには次のコマンドを使います。

```sh
uv run --isolated --python 3.11 --with jsonschema==4.26.0 python -B -m unittest discover -s tests -v
```

テストで分かるのは記録の形式までです。実際の反応を予測できるかは未検証です。[評価シナリオ](evals/scenarios.md) には人が確認する観点をまとめています。

</details>

## 着想元

[Large Emotional World Model](https://arxiv.org/abs/2512.24149v2)（LEWM）から着想を得た独立した実験です。論文のモデルを学習・再実装したものでも、著者による公式実装でもありません。関連資料は [論文解説](docs/paper-ja.md) と [UI・UXでの使用例](docs/ui-ux-use-cases-ja.md) にあります。

## ライセンス

このリポジトリにはコード・指示文全体のライセンスを設定していません。
