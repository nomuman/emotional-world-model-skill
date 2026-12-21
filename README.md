# Emotional World Model Skill

「今月、開発に何日使えますか」と上司に聞かれた。新しい企画の工数を心配しているのか、他の案と比べたいのか。この質問だけでは決められません。

このスキルは、実際に聞いた言葉と、そこから考えられる解釈を分けて提案の出し方を比べます。[回答例](examples/proposal.json) では、承認を求める、1日だけ試す、来週まで待つ、の3案を比較しました。次に確かめたいのは、開発日数を何の判断に使うかです。

## 相談を始める前に

話した相手は「開発担当」「上司」などの役割名で書き、個人名や顧客名を外します。回答を見たら、どの発言が各仮説の根拠になっているか確認してください。

| ファイル | 内容 |
|---|---|
| [SKILL.md](SKILL.md) / [SKILL.ja.md](SKILL.ja.md) | 呼び出す条件と判断の手順 |
| [agents/emotional-world-model.md](agents/emotional-world-model.md) | 反応の仮説と将来の展開を考えるサブエージェントの指示 |
| [schemas/simulation.schema.json](schemas/simulation.schema.json) | 返却データのJSON Schema |
| [scripts/check_output.py](scripts/check_output.py) | 相談内容を表示せず、形式の誤りを報告するツール |
| [examples](examples) | マネジメント・交渉の使用例 |
| [evals/scenarios.md](evals/scenarios.md) | 評価に使う入力と期待動作 |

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

## 判断の扱い

相手の内心は観測できないため、反応は事実と分けた仮説として扱います。固定した性格ラベルを残さず、観測した状況・行動・反応を材料にします。先の展開は基本的に3手程度まで比較し、最終判断はメインエージェントが行います。

## 出力の検査

[出力形式](schemas/simulation.schema.json) は、観察事実と登場人物を各1件以上、各案の短期・長期の影響または具体的なリスクを1件以上求めます。以前の出力に空の配列や空白だけの理由があれば、観測した内容を確認し直してください。

リポジトリのルートで次のコマンドを実行します。`examples/proposal.json` を手元のファイルに置き換えても使えます。初回は `uv` が依存パッケージを取得します。

```sh
uv run --no-project --python 3.11 --with jsonschema==4.26.0 python -B scripts/check_output.py examples/proposal.json
```

見本では `Valid format. Checked 3 scenarios.` と表示されます。入力に `-` を指定すると標準入力から読みます。数値の範囲や必須項目に誤りがある場合、`$.actors[0].hypotheses[1].confidence` のように場所を示します。入力値は表示しません。終了コードは正常時が0、形式の不一致が1、ファイルやJSONの読み取りエラーが2です。

テストを実行する場合は次のコマンドを使います。

```sh
uv run --no-project --python 3.11 --with jsonschema==4.26.0 python -B -m unittest discover -s tests -v
```

テストで分かるのは記録の形式までです。実際の反応を予測できるかは未検証です。[評価シナリオ](evals/scenarios.md) には人が確認する観点をまとめています。

## 着想元

[Large Emotional World Model](https://arxiv.org/abs/2512.24149v2)（LEWM）から着想を得た独立した実験です。論文のモデルを学習・再実装したものでも、著者による公式実装でもありません。関連資料は [論文解説](docs/paper-ja.md) と [UI・UXでの使用例](docs/ui-ux-use-cases-ja.md) にあります。

## ライセンス

このリポジトリにはコード・指示文全体のライセンスを設定していません。
