# Emotional World Model Skill

提案や交渉など、人の反応が結果を左右する相談を考えるためのAIエージェント向けスキルです。相手の受け取り方を複数の仮説に分け、各案を選んだ場合と何もしない場合の展開を比較します。

## このリポジトリの内容

実装の中心はLLMに渡す指示文です。独自の学習済みモデルや、単体で起動するアプリではありません。

| ファイル | 内容 |
|---|---|
| [SKILL.md](SKILL.md) / [SKILL.ja.md](SKILL.ja.md) | 呼び出す条件と判断の手順 |
| [agents/emotional-world-model.md](agents/emotional-world-model.md) | 反応の仮説と将来の展開を考えるサブエージェントの指示 |
| [schemas/simulation.schema.json](schemas/simulation.schema.json) | 返却データのJSON Schema |
| [examples](examples) | マネジメント・交渉の使用例 |
| [evals/scenarios.md](evals/scenarios.md) | 評価に使う入力と期待動作 |

## 使い方

リポジトリを取得し、使っているエージェントのスキル機構に合わせて `SKILL.md` を読み込ませます。必要に応じて別コンテキストのサブエージェントを起動し、`agents/emotional-world-model.md` の指示を渡せるよう設定してください。

```sh
git clone https://github.com/nomuman/emotional-world-model-skill.git
```

相談例です。

```text
新しい企画を上司に提案したい。
本実装の承認を求める、小さな実験を提案する、来週まで待つ、
という3案について、相手の受け取り方を分けて比較して。
```

製品ごとのインストーラーやサブエージェントの自動登録処理はありません。JSON Schemaも返却形式の定義で、ホスト側の自動検証を実装するものではありません。

## 判断の扱い

相手の内心は観測できないため、反応は事実と分けた仮説として扱います。固定した性格ラベルを残さず、観測した状況・行動・反応を材料にします。先の展開は基本的に3手程度まで比較し、最終判断はメインエージェントが行います。

## 検証状況と限界

`evals/scenarios.md` は評価シナリオと期待動作の一覧です。実行結果や比較実験の記録ではありません。通常のエージェントに比べて予測や意思決定が改善するかは未検証です。

今回のREADME更新では指示文、返却形式、評価資料を照合しました。モデルの呼び出しやホスト上での動作テストは実行していません。

Large Emotional World Model（LEWM、arXiv:2512.24149）から着想を得た独立した実験です。論文のモデルを学習・再実装したものでも、著者による公式実装でもありません。関連資料は [論文解説](docs/paper-ja.md) と [UI・UXでの使用例](docs/ui-ux-use-cases-ja.md) にあります。

## ライセンス

このリポジトリにはコード・指示文全体のライセンスを設定していません。
