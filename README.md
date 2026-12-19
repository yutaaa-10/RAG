*This project has been created as part of the 42 curriculum by yukurosa.*

# RAG against the machine

## Description

RAG（検索拡張生成）システムを実装する。
与えられたvLLMのソースコードやドキュメントを、効率的に検索できるデータ構造に変換・保存する。
ユーザーの質問に対して、BM25を用いて関連性の高い情報を検索し、取得した情報をLLMに渡すことで、根拠に基づいた回答を生成する。RAG（検索拡張生成）システムを実装する。
与えられたvLLMのソースコードやドキュメントを、効率的に検索できるデータ構造に変換・保存する。
ユーザーの質問に対して、BM25を用いて関連性の高い情報を検索し、取得した情報をLLMに渡すことで、根拠に基づいた回答を生成する。

## Instructions — 実行方法

Python 3.12 以上と uv を使用する。課題で配布された vLLM を `data/raw/vllm-0.10.1/` に配置し、リポジトリのルートで実行する。

```bash
uv sync
uv run python -m src index --max_chunk_size 2000
uv run python -m src search "install CUDA" --k 3
```

`index` は `data/processed/index.json` を作成する。チャンクサイズは1〜2,000文字で、既定値は2,000。索引ができたら、質問を変えて `search` を繰り返せる。`k` は表示する最大件数で、既定値は5。

上の質問を手元の索引で検索したときの出力例：

```text
12.097  data/raw/vllm-0.10.1/docs/contributing/incremental_build.md [0, 1970]
12.040  data/raw/vllm-0.10.1/docs/getting_started/installation/gpu/cuda.inc.md [1025, 2757]
11.770  data/raw/vllm-0.10.1/CMakeLists.txt [0, 1858]
```

左からBM25スコア、元ファイルのパス、文字範囲を示す。位置は0始まりで末尾を含むため、2件目の本文は元ファイルを改行を保って読み込んだ文字列の `content[1025:2758]` にあたる。

## Indexing — 索引を作る

1. **読み込み** — `data/raw/` を再帰的に探索し、対象ファイルの全文とパスを `Document` に格納する。
2. **チャンク化** — 本文が上限を超えるとき、Python は関数・クラス・文の境目、Markdown はコードブロック外の見出し、テキストは空行・改行・句点を優先して切る。各チャンクには元の文字位置を残す。[チャンク分割の実装詳細](CHUNKING.md)
3. **トークン化** — 本文を小文字にして、英字・数字の連続を取り出す。たとえば `CUDA_HOME` は `cuda` と `home` になる。日本語だけの質問からは、現在のルールでは検索語を取り出せない。
4. **転置インデックスの作成と保存** — 全チャンクに通し番号を振り、次の3項目をJSONに保存する。[索引の実装](src/indexer.py)

| 項目 | 記録する内容 |
|---|---|
| `postings` | トークンごとの出現先チャンクIDと、各チャンク内での出現回数 |
| `chunk_lengths` | チャンクIDごとのトークン数 |
| `sources` | チャンクIDごとの元ファイルと開始・終了文字位置 |

## Retrieval — 質問から出典を探す

`search "install CUDA"` は、索引作成時と同じ関数で質問を `install` と `cuda` に分ける。それぞれの語を `postings` から引き、少なくとも一方を含むチャンクを候補にする。

BM25では、各語がいくつのチャンクに現れるか（珍しさ）、候補内での出現回数、平均に対する候補の長さを使って採点する。現在の設定は `k1 = 1.2`、`b = 0.75`。同じ候補に一致した語の点数を足し、合計点の降順、同点ならチャンクIDの昇順に並べる。最後に上位候補のIDで `sources` を引いて出典を表示する。[検索処理](src/__main__.py)

## 今後の実装と評価

- **検索結果のJSON出力** — `search_dataset` で複数の質問を検索し、質問ごとの出典を課題指定の形式で保存する。
- **公開データでの評価** — Recall@5 は、各質問の正解出典のうち上位5件で拾えた割合。目標は Docs 80%以上、Code 50%以上。まず現状を測り、取りこぼした質問を調べ、同じデータで改善前後を比較する。[評価基準と出力例](test_README.md)
- **回答生成と提出確認** — 検索した範囲の本文を LLM に渡して回答と出典を返す。その後、指定コマンドで索引作成から検索・回答・評価までを確認する。

## Resources

本プロジェクトで必要となる概念や技術を理解するために、以下の資料を参考にした。

* LLM（大規模言語モデル）とは？仕組みや生成AIとの違いを解説
    URL: https://www.nec-solutioninnovators.co.jp/sp/contents/column/20240229_llm.html
* ChatGPTとPythonで学ぶLLMのlogits（対数確率）
    URL: https://qiita.com/maskot1977/items/8f9fcdc447a96e60aa46
* 制約付きデコーディング（Constrained Decoding）
    URL: https://aipicks.jp/glossary/constrained-decoding
* PythonでJSONを扱う方法
    URL: https://techplay.jp/column/558
* Pydanticによるデータの構造化
    URL: https://zenn.dev/umi_mori/books/python-programming/viewer/data-structuring-with-pydantic
* Pythonの次世代パッケージマネージャー「uv」の使い方を徹底解説
    URL: https://paiza.jp/works/knowledge/article-python-uv-kn


### Use of AI

本プロジェクトでは、学習および開発を支援するためにAIを活用した。

主に以下の用途で使用した。

* RAG、転置インデックス、BM25、ベクトル検索など、検索システムに関する概念の理解
* Indexing、Chunking、Retrieval、Generationなど、各処理の仕組みの理解
* データ構造や検索アルゴリズムの設計および実装方針についての議論
* Python Fire、Pydantic、pathlib、tqdmなどのライブラリや機能の理解
* コード構造や実装方法のレビュー
* READMEなどのドキュメントの構成や文章表現の改善

AIが生成した回答やコードをそのまま使用するのではなく、内容を確認・理解・検証した上で実装に取り入れることを重視した。

また、単に課題を完成させることを目的とするのではなく、検索システムの仕組みや、その背景にあるコンピュータサイエンスの知識を深めるための学習パートナーとしてAIを活用した。
