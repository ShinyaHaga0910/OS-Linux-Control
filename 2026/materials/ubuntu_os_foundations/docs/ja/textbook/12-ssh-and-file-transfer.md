# 第12章 SSHによる遠隔操作とファイル転送

[日本語](12-ssh-and-file-transfer.md) · [Русский](../../ru/textbook/12-ssh-and-file-transfer.md) · [O‘zbekcha](../../uz/textbook/12-ssh-and-file-transfer.md)

> CloudShellで一行入力し、Ubuntuの情報をファイルに保存する。どちらのホストにファイルができるだろう。

## 12.1 操作の基準点を決める

この章の入力場所は、特に断らない限り **CloudShell** だ。Ubuntuの対話シェルにいる場合は、作業を終えてから `exit` で戻る。ここでSSHを始める側をローカル、接続先のUbuntuをリモートと呼ぶ。

```bash
hostname
ssh jdu-ubuntu 'hostname'
hostname
```

中央の行だけが接続先のホスト名を返す。SSH（Secure Shell）は離れたコンピューターへ暗号化した経路でコマンドや結果をやり取りする。

## 12.2 二種類の確認を区別する

![どちらが相手を確認しているかに注目する。秘密鍵そのものは相手へ送らない。](../../../assets/figures/fig17-ssh-ssm-path.svg)

**図12-1　どちらが相手を確認しているかに注目する。秘密鍵そのものは相手へ送らない。**

## 12.3 鍵や信頼した記録はどこにあるか

| 確かめる対象 | 秘密鍵のある側 | 相手側が照合する情報 |
|---|---|---|
| 接続先のホスト | Ubuntu | 接続元の `~/.ssh/known_hosts` など |
| 利用者 | CloudShell | 接続先の `~/.ssh/authorized_keys` など |

初回接続時の指紋は信頼できる情報と照合する。予期しない変更の警告が出たら接続を止め、教員に確認する。秘密鍵を提出物やGitに入れない。授業では設定済みの鍵を使う。

<!-- page -->

## 12.4 名前、経路、ログインを分ける

`jdu-ubuntu` は接続元のSSH設定にある別名だ。SSHは `Host` に合う設定から、宛先（`HostName`）、利用者（`User`）、鍵（`IdentityFile`）などを選ぶ。DNSに登録された名前とは限らない。

| 何を確かめるか | この演習での例 |
|---|---|
| 宛先をどう選ぶか | SSH設定の別名 `jdu-ubuntu` |
| どこを通るか | AWSのSession Managerを介した経路 |
| 誰が入れるか | Ubuntu側のアカウントとSSH公開鍵認証 |

AWS側で中継経路を使う許可と、SSHでUbuntuにログインする許可は別に確認される。正しい鍵があっても、接続経路が使えなければ届かない。

## 12.5 引用符の内側と外側を比べる

`ssh jdu-ubuntu` だけなら、接続先のシェルで作業を続ける。後ろに命令を付けると、その処理を実行して戻る。次の二行は保存先を読み分ける例だ。実行すると同名ファイルを上書きするので、ここでは目で追う。

```text
ssh jdu-ubuntu 'printf "%s\n" "$HOME" > home-path.txt'
ssh jdu-ubuntu 'printf "%s\n" "$HOME"' > local-result.txt
```

| 注目する記号 | 一行目 | 二行目 |
|---|---|---|
| `$HOME` | Ubuntuで展開 | Ubuntuで展開 |
| `>` | 一重引用符の内側 | 一重引用符の外側 |
| 保存するシェル | Ubuntu | CloudShell |

第5章で見たように、`>` を解釈したシェルがファイルを開く。二行目では、UbuntuのホームのパスがCloudShellのファイルに残る。

<!-- page -->

## 12.6 SCPでファイルを送る・受け取る

`scp` はコピー元、コピー先の順に書く。`jdu-ubuntu:` の付いたパスだけが接続先だ。両方に `~` があっても、別々のホームを指す。

![どちらのコマンドもCloudShellから実行する。先に書いた側がコピー元になる。](../../../assets/figures/fig18-scp-directions.svg)

**図12-2　どちらのコマンドもCloudShellから実行する。先に書いた側がコピー元になる。**

次の二行は読み方の例だ。実際の練習ではP6で指定した名前と場所を使う。

```text
scp notes.txt jdu-ubuntu:~/notes.txt
scp jdu-ubuntu:~/notes.txt returned.txt
```

## 12.7 内容の一致と属性の一致を分ける

`sha256sum` はファイルの内容から比較用の値を計算する。転送前後で先頭の長い値を見比べる。ファイル名が違っても内容が同じなら同じ値になる。所有者と権限は `stat` で別に調べる。

| P6の確認場所 | 確認する内容 | 判定数 |
|---|---|---|
| Ubuntu | 受信ファイルの内容・属性と、接続先で調べた値 | 2 |
| CloudShell | 送信元、送信結果、リモートの値、受信結果 | 4 |

`jdu-check P6` は両方の環境で実行する。片側だけ終わった場合は、もう片方の実行場所を確かめる。練習帳には、それぞれに移る手順がある。

<!-- page -->

## 例題　どちらのファイルを見ているか

CloudShellで `pwd` を実行したあと、`ssh jdu-ubuntu 'pwd'` を試す。二つの出力はそれぞれのシェルの作業場所だ。同じ文字列が出た場合でも、ホストが違えば別の場所である。

> 結果を説明するときは、「どこから実行したか」「どこで値を調べたか」「どこに残したか」を一つずつ答えよう。

## 章末問題

### 問1　ブラウザで開いたクラウド上のターミナルから別のサーバーへSSH接続する。このとき、ローカルとリモートはそれぞれどの環境か。

### 問2　SSHのユーザー鍵とホスト鍵は、それぞれ何を確認するために使うか。また、ユーザー秘密鍵はどちらに置くか。

### 問3　SSH設定のホストエイリアスとDNSホスト名はどう違うか。正しい鍵を持っていても接続できない場合がある理由も述べよう。

### 問4　次の二つのコマンドでは、`$HOME` の展開と結果の保存はそれぞれどちらの環境で行われるか。

```text
ssh jdu-ubuntu 'printf "%s\n" "$HOME" > "$HOME/home-path.txt"'
ssh jdu-ubuntu 'printf "%s\n" "$HOME"' > local-result.txt
```

### 問5　`scp` で転送した二つのファイルのSHA-256ハッシュ値が一致した。所有者とアクセス権モードも同じだと言えるか。

### 実践問題　CloudShellから `scp jdu-ubuntu:~/report.txt copy.txt` を実行した。新しいコピーはどこにあるか。

<!-- page -->

## 章末解答

### 問1

SSHコマンドを実行するクラウド上のターミナル環境がローカルで、接続先のサーバーがリモートである。ブラウザを表示する物理PCが必ずローカルになるわけではない。

### 問2

ユーザー鍵は接続する利用者を認証し、ホスト鍵は接続先サーバーを確認する。ユーザー秘密鍵は接続元に保管し、接続先へ渡さない。

### 問3

ホストエイリアスは接続元のSSH設定で使う別名であり、DNSホスト名とは限らない。鍵が正しくても、接続先まで通信できる経路がなければSSH接続は成立しない。

### 問4

どちらも `$HOME` は接続先で展開される。一行目の `>` は引用符の内側にあるため接続先で保存する。二行目の `>` は引用符の外側にあるため接続元で保存する。

### 問5

言えない。ハッシュ値はファイルの内容を比較するものであり、所有者とアクセス権モードは含まない。これらは転送先で `stat` などを使って別に確認する。

### 実践問題

**答え**　CloudShellの現在のディレクトリに `copy.txt` として残る。`jdu-ubuntu:` が付いているのはコピー元だけだ。

## 参考資料

- Ubuntu Server documentation, [OpenSSH server](https://ubuntu.com/server/docs/how-to/security/openssh-server/)（2026-09-24確認）
- OpenBSD manual pages, [ssh(1)](https://man.openbsd.org/ssh)、[ssh_config(5)](https://man.openbsd.org/ssh_config)、[scp(1)](https://man.openbsd.org/scp)（2026-09-24確認）
- GNU Coreutils, [sha256sum(1)](https://man7.org/linux/man-pages/man1/sha256sum.1.html)（2026-09-24確認）
