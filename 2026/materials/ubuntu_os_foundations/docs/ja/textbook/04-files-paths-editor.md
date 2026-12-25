# 第4章 ファイル、ディレクトリ、パス、編集

[日本語](04-files-paths-editor.md) · [Русский](../../ru/textbook/04-files-paths-editor.md) · [O‘zbekcha](../../uz/textbook/04-files-paths-editor.md)

> さっき保存したはずのファイルが見つからない。もう一度作る前に、どの場所を探しているか確かめよう。

## 4.1 名前、内容、属性を見分ける

```bash
ls -l /etc/passwd
stat /etc/passwd
```

`ls -l` は権限、所有者、グループ、サイズ、更新日時、名前を並べる。`stat` は対象の詳しい情報を表示する。こうした属性をメタデータと呼ぶ。内容が同じファイルでも、所有者や権限が違えば、編集できる人は変わる。

## 4.2 パスを左からたどる

ディレクトリは名前と対象を対応付ける。最上位の `/` がルートディレクトリだ。ここから途中の名前を順にたどって目的のファイルを指定する文字列が**パス**である。

![P0の保存先をたどる。ホームを示すチルダは、今のユーザーによって指す場所が変わる。](../../../assets/figures/fig06-path-tree.svg)

**図4-1　P0の保存先をたどる。ホームを示すチルダは、今のユーザーによって指す場所が変わる。**

## 4.3 同じファイルを二通りで指定する

```bash
cd /etc
pwd
head -n 1 os-release
head -n 1 /etc/os-release
cd -
```

`/` で始まる絶対パスは常にルートからたどる。相対パスは現在地からたどる。`.` は現在地、`..` は親。Bashでは `~/jdu-lab` の先頭の `~` は自分のホームに展開される。

<!-- page -->

## 4.4 目的から場所を選ぶ

| 場所 | 探すもの | 例 |
|---|---|---|
| `/home` | 個人の作業場所 | `/home/ssm-user` |
| `/etc` | システムの設定 | `/etc/passwd` |
| `/var/log` | ログファイル | サービスが残した記録 |
| `/srv` | サービス用データなど | このLabの共有ファイル |
| `/tmp` | 一時的な作業用ファイル | 長期保存には使わない |
| `/usr/bin` | 多くの外部コマンド | `/usr/bin/grep` |
| `/proc`、`/dev` | 実行中の情報や機器への窓口 | `/proc/1/comm`、`/dev/null` |

別のディスクなどをツリーの途中に接続することを**マウント**という。`/proc` のように、カーネルが現在の情報をファイルの形で見せる仕組みもこのツリーに加わる。

## 4.5 練習用の場所で作成・複製・移動・削除を試す

`mktemp -d` は毎回新しい一時ディレクトリを作る。最初の行が成功してから続けよう。`"$work"` は作成した場所のパスだ。`>` で文字を保存する。

```bash
work=$(mktemp -d)
mkdir -p "$work/notes"
printf '%s\n' hello > "$work/a.txt"
cp "$work/a.txt" "$work/notes/b.txt"
mv "$work/notes/b.txt" "$work/notes/c.txt"
find "$work" -type f -name '*.txt' -print
```

結果に `a.txt` と `notes/c.txt` があることを確かめる。`cp` は元を残し、`mv` は名前や場所を変える。次の `rm` は作ったコピーだけを削除する。通常はごみ箱に入らない。

```bash
rm "$work/notes/c.txt"
ls -la "$work/notes"
```

<!-- page -->

## 4.6 一覧とディレクトリ自身を見分ける

| 入力 | 見る対象 |
|---|---|
| `ls -l /srv` | 配下の各項目 |
| `ls -ld /srv` | `/srv` 自身の所有者や権限 |
| `ls -la` | 現在地の隠しファイルを含む一覧 |
| `tree ~/jdu-lab` | 配下の階層。導入済みのときに使える |

## 4.7 nanoで保存し、開き直して確かめる

練習P0で記録する6項目を用意してから進める。`mkdir -p` は途中のディレクトリも作る。`pwd` の末尾が `jdu-lab/p0` であることを確認しよう。

```bash
mkdir -p ~/jdu-lab/p0
cd ~/jdu-lab/p0
pwd
nano observation.env
```

![nanoの画面下に出る「^」はCtrlキーを表す。保存時にはファイル名も確認する。](../../../assets/figures/fig07-nano-workflow.svg)

**図4-2　nanoの画面下に出る「^」はCtrlキーを表す。保存時にはファイル名も確認する。**

閉じたら `cat observation.env` で保存内容を確認する。

## 4.8 読み取れないときは途中の経路も見る

`namei -l /srv/jdu-practice-web/index.txt` で、経路を一段ずつ表示できる。ファイルを開くには途中の各ディレクトリを通過できる必要がある。第7章で `x` の意味を確かめる。

## 章末問題

### 問1　ルートディレクトリとホームディレクトリは何が違うか。

### 問2　`ls -l DIR` と `ls -ld DIR` では、何を表示するか。

### 問3　ファイル自身に読み取り権限 `r` があるのに読めない場合、`namei -l` の何を確認するか。

### 実践問題　`cd /tmp` の後に `cat observation.env` が失敗した。ホームの下に保存したP0のファイルをどう確認するか。

<!-- page -->

## 章末解答

### 問1

ルートディレクトリ `/` はシステム全体のディレクトリツリーの出発点である。ホームディレクトリはユーザーごとの作業場所であり、たとえば `ssm-user` なら `/home/ssm-user` である。`~` は現在のユーザーのホームディレクトリを表す。

### 問2

`ls -l DIR` は `DIR` の中にある項目を詳細に表示する。`ls -ld DIR` は `DIR` というディレクトリ自身の情報を表示する。

### 問3

パスの先頭から対象ファイルまでの各親ディレクトリについて、操作中のユーザーが通り抜ける権限 `x` を持つかを確認する。途中の一つでも通過できなければ、ファイルに `r` があっても読めない。

### 実践問題

**答え**　`pwd` で現在地を確認し、`cat ~/jdu-lab/p0/observation.env` を試す。相対パスで指定した `observation.env` は `/tmp` の下で探されていた。

## もう一歩　ファイル名を変えたらリンクはどうなるか

新しい一時ディレクトリで試す。最初の行が成功してから続けよう。`ln` は同じファイルに別の名前を付け、`ln -s` はパスを記録するシンボリックリンクを作る。

```bash
work=$(mktemp -d) && cd "$work" && pwd
printf '%s\n' hello > original
ln original hard
ln -s original soft
ls -li
mv original renamed
cat hard
cat soft
```

`ls -li` の左端はファイルシステム内で実体を識別するinode番号だ。`original` と `hard` は同じ番号なので、改名後も `hard` から読める。`soft` は以前の名前を探すため、最後の行は意図どおり失敗する。

## 参考資料

- Linux man-pages, [path_resolution(7)](https://man7.org/linux/man-pages/man7/path_resolution.7.html)（2026-09-18確認）
- Ubuntu 24.04で調べるには `man hier`、`man find`、`man stat`、nanoの画面
