# Emotional World Model Skill

[日本語](#日本語) / [English](#english)

---

# 日本語

人が関わる判断で、相手の反応をひとつに決めつけず、いくつかの可能性に分けて先を考えるためのSkillです。

Large Emotional World Model (LEWM, arXiv:2512.24149) の考え方を、普段使っているコーディングエージェントでも試せる形にしました。

論文の内容を先に読みたい場合は、[日本語の詳しい解説](docs/paper-ja.md) があります。

たとえば、こんな相談で使います。

- 上司に今提案するか、もう少し材料を揃えるか
- 反対している相手にどう話すか
- 新しい施策を一気に進めるか、小さく試すか
- 顧客が変更をどう受け取りそうか

相手の感情を当てるSkillではありません。「こう受け取っているなら次はこう動くかもしれない」という仮説を複数出し、それぞれの先を比べます。

## 仕組み

```text
Main Agent
   ↓
SKILL.md
   ↓  人の反応が結果を左右するか？
   ├─ No  → そのまま回答
   └─ Yes
        ↓
Emotional World Model Sub-agent
        ↓
複数の反応仮説
        ↓
A / B / 何もしない場合を数手先まで比較
        ↓
Main Agent が最終判断
```

Skillは「いつこの考え方を使うか」を決めます。Sub-agentはシミュレーションだけを担当します。最終判断はMain Agentに残します。

## インストール

### いちばん簡単な方法

このリポジトリをcloneします。

```bash
git clone https://github.com/nomuman/emotional-world-model-skill.git
```

使っているエージェントに `SKILL.md` を読み込ませ、必要になったら `agents/emotional-world-model.md` の指示で別コンテキストのSub-agentを実行するよう設定してください。

エージェントごとにSkillやSub-agentの置き場所・呼び出し方が違うため、このリポジトリでは特定製品のディレクトリ構成に固定していません。

### OpenAI APIのSkillsとして登録する

OpenAI APIにはSkillを登録するAPIがあります。Skillはディレクトリ一式またはzipとしてアップロードできます。

このリポジトリをSkill用のディレクトリとして整えたうえで、Skills APIから登録できます。APIの仕様は変更される可能性があるため、実際に登録するときはOpenAI公式のSkills API Referenceを確認してください。

https://developers.openai.com/api/reference/python/resources/skills/methods/create

### Codex / Claude Code / その他のエージェント

このリポジトリの中心は `SKILL.md` と `agents/emotional-world-model.md` です。

各エージェントで次の2点を設定できれば動かせます。

1. `SKILL.md` を必要なときに参照できること
2. Skillから別コンテキストのSub-agentを起動し、`agents/emotional-world-model.md` を渡せること

製品ごとの正式なSkill/Sub-agent機構に合わせたインストーラーはまだ用意していません。対応方法が固まったものから追加する予定です。

## 30秒で試す

Skillを読み込ませた状態で、Main Agentにこう聞きます。

```text
新しい企画を上司に提案したい。
今すぐ本実装の承認を取りにいくか、
小さなPoCを提案するか、来週まで待つかで迷っている。
それぞれどうなりそう？
```

この相談では人の反応が結果を左右するので、Skillの対象です。

Sub-agent側では、たとえば「慎重になっている」「興味はあるが判断材料が足りない」「単に余裕がない」といった仮説を分けます。そのうえで、各案を選んだ後に何が起きそうかを数手先まで比較します。

逆に、次のような質問では呼ばない想定です。

```text
FlutterでListViewのスクロール位置を保存する方法は？
```

人の反応を考える必要がないからです。

## ファイル構成

```text
.
├── README.md
├── SKILL.md
├── SKILL.ja.md
├── agents/
│   └── emotional-world-model.md
├── docs/
│   └── paper-ja.md
├── schemas/
│   └── simulation.schema.json
├── examples/
│   ├── management.md
│   └── negotiation.md
└── evals/
    └── scenarios.md
```

`SKILL.md` は呼び出し条件と手順、`agents/emotional-world-model.md` はSub-agentの役割、`simulation.schema.json` はSub-agentから返すデータ形式を定義しています。

## 大事にしていること

感情は事実ではなく仮説として扱います。

「Aさんは怒りっぽい」のような人物ラベルは残しません。残すなら「この状況で、この働きかけをしたところ、こういう反応があった」という観測事実です。

ひとつの未来を言い切るのではなく、A案、B案、何もしない場合を比べます。先を読みすぎると作り話が増えるので、基本は3手程度までにしています。

## まだやっていないこと

これはLEWMそのものを学習・再実装したモデルではありません。論文の「感情状態を挟んで未来を予測する」という考え方を、既存のLLMとSub-agentで試すための小さな実装です。

今後は、感情状態を入れない通常のエージェントと比較し、本当に判断や予測が良くなるのかをevalで確認します。

## 元になった研究

Large Emotional World Model (LEWM) — arXiv:2512.24149

詳しくは [論文解説](docs/paper-ja.md) を参照してください。

このリポジトリは論文から着想を得た独立した実験で、著者による公式実装ではありません。

---

# English

A small agent skill for decisions where human reactions can change what happens next.

It is inspired by the Large Emotional World Model (LEWM, arXiv:2512.24149). Instead of jumping straight from the current situation to a recommendation, it keeps several plausible reaction hypotheses alive and compares what may follow from each action.

It is useful for management, negotiation, stakeholder alignment, persuasion, organizational decisions, and customer response. It is not meant to guess what someone is secretly feeling.

## How it works

```text
Main Agent
   ↓
SKILL.md
   ↓  Do human reactions materially affect the outcome?
   ├─ No  → answer normally
   └─ Yes
        ↓
Emotional World Model Sub-agent
        ↓
multiple reaction hypotheses
        ↓
compare A / B / no-op over a short horizon
        ↓
Main Agent makes the final decision
```

## Install

Clone the repository:

```bash
git clone https://github.com/nomuman/emotional-world-model-skill.git
```

Load `SKILL.md` into your agent's skill or instruction system. When the skill decides a simulation is useful, run a separate sub-agent with `agents/emotional-world-model.md` as its instructions.

Agent products differ in how they install skills and spawn sub-agents, so this repository does not assume one product-specific directory layout yet.

### OpenAI Skills API

OpenAI provides a Skills API that accepts skill files as a directory upload or zip bundle. This repository can be packaged and registered through that API. Check the current API reference before installing because the interface may change:

https://developers.openai.com/api/reference/python/resources/skills/methods/create

### Codex, Claude Code, and other agents

The portable contract is simple:

1. Make `SKILL.md` available to the main agent.
2. Allow it to start a separate context using `agents/emotional-world-model.md` when the routing conditions match.

Product-specific installers are not included yet. They can be added once each integration is tested against the product's current skill and sub-agent behavior.

## Quick test

Ask the main agent:

```text
I want to propose a new project to my manager.
Compare asking for full approval now, proposing a small reversible pilot,
and waiting another week. What is likely to happen in each case?
```

This should trigger the skill because another person's reaction materially affects the result.

A question such as this should not trigger it:

```text
How do I preserve ListView scroll position in Flutter?
```

## Files

```text
.
├── README.md
├── SKILL.md
├── SKILL.ja.md
├── agents/
│   └── emotional-world-model.md
├── docs/
│   └── paper-ja.md
├── schemas/
│   └── simulation.schema.json
├── examples/
│   ├── management.md
│   └── negotiation.md
└── evals/
    └── scenarios.md
```

`SKILL.md` defines routing and procedure. `agents/emotional-world-model.md` defines the simulator. `schemas/simulation.schema.json` defines the return format.

## Rules

Treat emotions as hypotheses, not facts. Do not turn observations into permanent personality labels. Compare alternatives rather than producing one confident future. Keep simulations short; three transitions is usually enough.

The sub-agent simulates. The main agent decides.

## Research

Large Emotional World Model (LEWM) — arXiv:2512.24149

A Japanese walkthrough of the paper is available at [`docs/paper-ja.md`](docs/paper-ja.md).

This is an independent experiment inspired by the paper, not an official implementation.