# 第9章 パッケージとソフトウェアの導入

[日本語](09-packages-and-apt.md) · [Русский](../../ru/textbook/09-packages-and-apt.md) · [O‘zbekcha](../../uz/textbook/09-packages-and-apt.md)

> パッケージ一覧に名前がある。もうコマンドを使えるだろうか。使えたとしたら、今も動いているだろうか。

## 9.1 ソフトウェアをまとめて扱う

プログラムを一つ動かすために、別のライブラリや設定が必要になることがある。Ubuntuでは、ファイルに版や依存関係などの情報を添えた**パッケージ**として配布する。APTは必要なパッケージを調べて導入を助ける。

![配布元から一覧を得る段階と、本体を導入する段階を分けて読む。](../../../assets/figures/fig13-apt-flow.svg)

**図9-1　配布元から一覧を得る段階と、本体を導入する段階を分けて読む。**

## 9.2 一覧を更新する操作と本体を変える操作

配布元をリポジトリ、手元の一覧をインデックスと呼ぶ。`apt show figlet` で説明と版を読む。`figlet` は入力した文字を大きな形で表示する道具だ。

| コマンド | 変わるもの |
|---|---|
| `sudo apt update` | 手元の一覧。これだけでは本体は入らない |
| `sudo apt install figlet` | 指定したパッケージと必要な依存先 |
| `sudo apt upgrade` | 更新対象となる導入済みパッケージ。授業では実行不要 |

## 9.3 P3で導入前後を比較する

導入前に `command -v figlet` を試し、出力と直後の `echo $?` を確認する。練習帳P3で導入後に同じ操作を繰り返し、`figlet JDU` を実行する。表示が終わればプロセスも終了する。

<!-- page -->

## 9.4 実行場所から配布元のパッケージをたどる

Ubuntuに入っている `apt` 自身を例に、三つの質問を順に確かめる。

```bash
command -v apt
dpkg -S /usr/bin/apt
dpkg-query -W -f='${Package} ${Version}\n' apt
```

| 出力例 | 答えられる問い |
|---|---|
| `/usr/bin/apt` | シェルが実行するファイルはどれか |
| `apt: /usr/bin/apt` | そのパスをどのパッケージが提供したか |
| `apt 2.…` | 手元のパッケージの版は何か |

`command -v` は別名や組み込みを返すこともある。パスが別ファイルへのリンクなら `readlink -f` で実体も確認する。導入状態の確認には `dpkg-query -s apt` の `Status: install ok installed` を探す。

## 9.5 削除する前に範囲を見る

`apt remove` はパッケージを削除し、一部の設定が残る。`apt purge` はパッケージ管理下の設定も削除する。`apt autoremove` は不要になった自動導入パッケージを整理する。どれも他の処理に影響し得るので、授業用サーバーではこの比較のために実行しない。

> 切り分け　一覧にある、導入済み、コマンドが見つかる、プロセスが動いている。この四つはそれぞれ別の情報から確認する。

## 章末問題

### 問1　`apt update`、`apt upgrade`、`apt install` の役割の違いを説明しよう。

### 問2　`command -v figlet` と `dpkg -S /usr/bin/apt` がそれぞれ何を調べるか。

### 問3　パッケージが正常に導入されていても、対応するプロセスが動いていない状況を一例挙げよう。

### 実践問題　`figlet JDU` を実行できたのに、その直後の `ps` にfigletがない。導入に失敗したのか。

<!-- page -->

## 章末解答

### 問1

`apt update` は利用可能なパッケージの一覧を更新する。`apt upgrade` は導入済みパッケージを新しいバージョンへ更新する。`apt install` は指定したパッケージを導入する。

### 問2

`command -v figlet` はシェルが実行するコマンドのパスを調べる。`dpkg -S /usr/bin/apt` は、そのファイルを提供するパッケージを調べる。公開パスがシンボリックリンクなら、実体のパスを確認してから所属を調べる。

### 問3

`figlet` を導入して、まだ実行していない場合。

### 実践問題

**答え**　表示を終えて正常に終了した可能性が高い。パッケージの導入状態は `dpkg-query -s figlet`、実行場所は `command -v figlet` で別々に確認できる。

## 読み取り練習　どこまで確認できたか

| 観察したこと | まだ確認していないこと |
|---|---|
| `apt show` に説明が出た | 手元に導入されているか |
| `dpkg-query -s` で導入済みと出た | 今のシェルでコマンド名が見つかるか |
| `command -v` で場所が分かった | 指定した入力で期待する結果が返るか |

P3では最後に短い文字列を渡し、表示される形を確かめる。

## 参考資料

- Ubuntu Server documentation, [Install and manage packages](https://ubuntu.com/server/docs/how-to/software/package-management/)（2026-09-24確認）
- Ubuntu Server documentation, [Managing your software](https://ubuntu.com/server/docs/tutorial/managing-software/)（2026-09-24確認）
- Ubuntu 24.04で調べるには `man apt`、`man dpkg-query`、`man dpkg`
