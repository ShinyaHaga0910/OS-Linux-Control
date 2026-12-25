# 第5章 テキストと入出力を組み合わせる

[日本語](05-text-and-streams.md) · [Русский](../../ru/textbook/05-text-and-streams.md) · [O‘zbekcha](../../uz/textbook/05-text-and-streams.md)

> 直近のエラーを2件だけ取り出す。「最後の2行を調べる」と「エラーのうち最後の2行を調べる」は同じ結果になるだろうか。

## 5.1 何度でも試せる小さなログを作る

ログは、処理中に起きた出来事の記録だ。テキストなら一行ずつ表示し、必要な行だけを集められる。新しい一時ディレクトリに移動し、`pwd` で場所を確認してから次の例を試す。この章は同じ端末で続ける。

```bash
work=$(mktemp -d) && cd "$work" && pwd
printf '%s\n' 'INFO start' 'ERROR A' 'ERROR B' 'INFO end' > incident.log
cat incident.log
```

`printf` はここでは引数を一つずつ改行して出力する。`>` は結果をファイルに書く記号だ。`cat` で4行に分かれていれば準備完了。

## 5.2 プログラムには三つの入出力がある

![左から右へ流れる通常の出力と、エラーが表示される経路を分けて読む。](../../../assets/figures/fig08-standard-streams.svg)

**図5-1　左から右へ流れる通常の出力と、エラーが表示される経路を分けて読む。**

| 番号 | 名前 | 通常の役割 |
|---|---|---|
| 0 | 標準入力（stdin） | 端末や前のコマンドから読む |
| 1 | 標準出力（stdout） | 処理した結果を渡す |
| 2 | 標準エラー出力（stderr） | 診断メッセージを伝える |

`cat missing.txt > result.txt` を試そう。存在しないファイルについてのエラーは画面に出る。`>` だけで行き先を変えたのは1番の出力だからだ。

<!-- page -->

## 5.3 grepで条件に合う行を選ぶ

```bash
grep -n 'ERROR' incident.log
grep -F 'ERROR A' incident.log
```

最初は `2:ERROR A` と `3:ERROR B` が出る。`-n` が元の行番号を付けた。通常のgrepはパターンを正規表現として扱う。`-F` は記号も文字どおりに探したいときに使う。

## 5.4 tailで末尾を読む

`tail -n 2 incident.log` は末尾の2行を返す。最後の行は `INFO end` だ。ここでは行の中身を条件にしていない。

## 5.5 出力先はシェルが先に開く

```bash
grep 'ERROR' incident.log > errors.txt
printf '%s\n' 'checked' >> errors.txt
cat errors.txt
```

| 記号 | 動作 | 向いている場面 |
|---|---|---|
| `>` | 新規作成、または内容を空にして書く | 集計結果を作り直す |
| `>>` | 新規作成、または末尾に追加する | 履歴を残す |
| `2>` | エラー出力を別のファイルへ送る | 結果と診断を分ける |

> 入力元と `>` の保存先を同じ名前にすると、プログラムが読む前に元の内容が消える。出力には別の名前を指定する。

## 5.6 パイプで順番を変えてみる

```bash
grep ERROR incident.log | tail -n 2
tail -n 2 incident.log | grep ERROR
```

上はエラーを集めてから2件選ぶのでAとB。下は最後の2行から選ぶのでBだけだ。`|` は左の標準出力を右の標準入力につなぐ。

<!-- page -->

## 5.7 引用符の違いを出力で見分ける

```bash
name='incident.log'
printf '%s\n' '$name'
printf '%s\n' "$name"
current_user="$(id -un)"
printf 'USER=%s\n' "$current_user"
```

| 書き方 | この例での結果 | 理由 |
|---|---|---|
| `'$name'` | `$name` | 一重引用符の中は文字のまま渡す |
| `"$name"` | `incident.log` | 二重引用符の中で変数の値に置き換える |
| `"$(id -un)"` | 現在のユーザー名 | コマンドの標準出力を値として使う |

変数は値に名前を付けたもの。代入の `=` の前後に空白は置かない。二重引用符で囲むと、値に空白が入っても一つの引数として渡せる。第12章では、どちらのホストのシェルが変数を展開するかにも注目する。

## 5.8 成功した場合だけ次へ進む

```bash
grep -q ERROR incident.log && printf '%s\n' 'found'
grep -q WARN incident.log && printf '%s\n' 'found'
```

一行目だけが `found` を表示する。`&&` は左の終了ステータスが0のときだけ右を実行する。`cd` に失敗したまま別の場所で作業を続けるのを防ぐときにも使える。

## 章末問題

### 問1　`grep ERROR incident.log > errors.txt`で、`errors.txt`を開くのは`grep`かシェルか。

### 問2　`>`と`>>`の動作はどう違うか。取り違えると何が起こるか。

### 実践問題　エラーを2行保存する練習を二度行ったところ、同じ2行が重複した。どの記号を確認するか。

<!-- page -->

## 章末解答

### 問1

シェルである。シェルが`errors.txt`を開いて`grep`の標準出力先へ接続してから、`grep`を実行する。

### 問2

`>`はファイルを上書きし、`>>`は末尾へ追記する。`>`を誤って使うと既存の内容が失われる。`>>`を誤って繰り返すと同じ内容が重複する。

### 実践問題

**答え**　保存先の前が `>>` なら、前回の2行に今回の2行が追加される。毎回作り直す目的なら、入力元と異なる出力ファイルを `>` で指定する。

## 読み取り練習　どちらに何が入ったか

5.1の場所で、存在するファイルと存在しないファイルを同時に指定する。

```bash
cat incident.log missing.txt > lines.txt 2> problem.txt
echo $?
cat lines.txt
cat problem.txt
```

`lines.txt` に4行、`problem.txt` に読めなかった理由が入る。最初の `cat` には成功した処理と失敗した処理が混在し、終了ステータスは0以外になる。結果が何行か得られても、全体が成功したとは限らない。

## 参考資料

- Ubuntu 24.04で調べるには `man grep`、`man tail`、`man bash`
- [GNU Bash Reference Manual](https://www.gnu.org/software/bash/manual/bash.html)
