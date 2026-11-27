# append-only-csv

[![ci](https://github.com/B221393/append-only-csv/actions/workflows/ci.yml/badge.svg)](https://github.com/B221393/append-only-csv/actions/workflows/ci.yml)

一言で: 追記専用の計測ログCSVが，黙って壊れていないかを1コマンドで確認する．

計測ログは「追記するだけ」の運用が多い一方で，列ずれ・二重追記・時計の巻き戻しはどれもエラーにならず，数字だけがおかしい形で入り込む．行数が増えるほど目視では追えなくなる．

## きっかけ

研究の計測ログを追記専用CSVで運用している．追記のみの運用は，壊れてもエラーにならないため，検査を機械化した．

## 使い方

```console
$ pip install -e ".[dev]"
$ append-only-csv examples/sample.csv --time-col timestamp --key-col id
rows=5 issues=3
line 4 duplicate-key 2
line 5 time-order 2026-11-01T09:00:07 < 2026-11-01T09:00:10
line 6 column-count 2 != 3
```

- `--json` で機械可読な出力
- 終了コード: `0` 問題なし，`1` 問題あり，`2` 読み込み・列名のエラー

## 検査項目

| kind | 意味 |
| --- | --- |
| `column-count` | 列数がヘッダと一致しない |
| `duplicate-key` | `--key-col` の値が重複している |
| `time-order` | `--time-col` の時刻が前の行より古い |
| `unparsable-time` | 時刻が ISO 8601 として読めない |

## 設計の要点

行番号はヘッダを1行目として数えるので，エディタの行番号とそのまま対応する．列数が合わない行は，キーや時刻を見ずに `column-count` だけを出す（ずれた行を正しく比較できないため）．時刻が読めない行は `unparsable-time` を出して以降の比較から外す．終了コードを分けたので，日次バッチやCIにそのまま挿せる．

## 検証

`pytest -q` で6件パス．正常系，重複と時刻逆転，列ずれ，時刻不正，存在しない列名，終了コードを確認している．

## 制約

- UTF-8，カンマ区切りのみ
- 時刻は ISO 8601（`2026-11-01T09:00:00`）前提
- 引用符内に改行があると，表示する行番号が実際とずれる
- 重複判定はキー列の文字列一致のみで，正規化はしない
- データを直さない．検出だけを行う

## ライセンス

MIT
