# 第6章 ユーザー、グループ、ログイン

[日本語](06-users-groups-sessions.md) · [Русский](../../ru/textbook/06-users-groups-sessions.md) · [O‘zbekcha](../../uz/textbook/06-users-groups-sessions.md)

> グループへ追加したはずの人が、まだ書き込めない。登録が変わったことと、いま使っている端末に反映されたことをどう見分けるか。

## 6.1 誰の権限で動くか

ユーザーアカウントはOSが操作の主体を見分けるための登録だ。人が使うものも、プログラム専用のものもある。

| 種類 | この授業の例 | 役割 |
|---|---|---|
| 一般ユーザー | `ssm-user` | ログインして実習する |
| 管理ユーザー | `root`（UID 0） | システム全体の管理を行う |
| サービス用 | `jdupracticeweb` | Webの処理に必要な範囲でファイルを読む |

## 6.2 主グループと補助グループ

一人ずつに権限を設定すると、担当者が変わる度に多くのファイルを直す必要がある。そこで、共有する人をグループにまとめる。主グループは通常の作成時などに使われる。補助グループには、担当に応じて複数所属できる。

![P2の完成後の例。二人のうち共有グループに所属するのは書き込み担当だけだ。](../../../assets/figures/fig09-user-group-membership.svg)

**図6-1　P2の完成後の例。二人のうち共有グループに所属するのは書き込み担当だけだ。**

```bash
id
id jdupracticewriter
getent group practiceops
```

`id` の `gid` が主グループ、`groups` が主グループを含む一覧だ。`getent group` はグループの登録を調べる。主グループとして所属する人がメンバー欄に並ばないこともある。

<!-- page -->

## 6.3 登録を変えても、既存のシェルは古い情報を持つ

ログイン時にシェルはUID、GID、所属グループなどの資格情報を受け取る。そこから起動するコマンドは通常、この情報を受け継ぐ。登録を書き換えても、すでに動いているシェルの情報はそのままだ。

| 確かめたいこと | 調べ方 | 読む対象 |
|---|---|---|
| 登録は更新されたか | `id jdupracticewriter` | 名前で指定したアカウントの所属 |
| 現在の操作に使えるか | その人のシェルで `id` | 今のプロセスが持つ所属 |
| どんなシェルで入るか | `getent passwd jdupracticewriter` | アカウント情報の最後の欄 |

**P2で登録を変更するとき**　`usermod -aG` は既存の補助グループを残して所属を追加する。`-a` を忘れると他の所属を失うことがある。`gpasswd -d` は指定したグループから一人を外す。変更は練習帳の対象だけに行う。

## 6.4 suで別のユーザーのシェルを開く

`su - ユーザー名` はその人のログインに近い環境でシェルを開く。通常は切り替え先のパスワードを求められる。授業では次のように、許可された `sudo` を通して切り替える。P2の登録変更後に試そう。

```bash
id -un
sudo su - jdupracticewriter
id
pwd
exit
id -un
```

`exit` はここで開いたシェルを一つ閉じる。最後に `ssm-user` と表示されたら元のシェルに戻っている。新しい所属が見えないときは、切り替え直してから登録と比較する。

<!-- page -->

## 6.5 sudoで一つの命令だけを実行する

`sudo` は設定で許された範囲で、別のユーザーとしてコマンドを実行する。実行先を省くと通常はrootになる。次の三行で中央だけ出力が変わることを確かめよう。

```bash
id -un
sudo id -un
id -un
```

| やりたいこと | 選ぶ操作 | 終わったあと |
|---|---|---|
| 一回だけ別の人として調べる | `sudo -u ユーザー名 -- コマンド` | そのまま元のシェルに戻る |
| その人の環境で作業を続ける | `sudo su - ユーザー名` | `exit` で戻る |

## 6.6 ログインできないユーザーも働く

```bash
getent passwd jdupracticeweb
sudo -u jdupracticeweb -- id -un
```

一行目の末尾が `/usr/sbin/nologin` でも、二行目で名前を表示できる。通常の対話ログインを制限したまま、systemdはそのアカウントでサービスを動かせる。`--` はsudoへのオプションが終わる位置を示す。

## 6.7 本人の確認と操作の許可

**認証**は誰かを確かめること。**認可**はその人にどこまで許すかを決めること。SSHでログインに成功しても、すべてのファイルが読めるとは限らない。次の章では、操作ごとにアクセスの可否を予測する。

## 章末問題

### 問1　主グループと補助グループはどう違うか。共有ディレクトリの例で説明しよう。

### 問2　グループ登録を変更しても、開いたままのシェルに反映されないのはなぜか。何を開始し直すか。

### 問3　`sudo -u jdupracticeweb -- test -r FILE`を、rootによる`cat FILE`で代用できないのはなぜか。

### 実践問題　`sudo id -un` の直後に `id -un` を実行した。両方ともrootになるか。

<!-- page -->

## 章末解答

### 問1

主グループはユーザーに必ず一つ設定される基本のグループである。補助グループは追加で所属できるグループである。複数のユーザーが共有ディレクトリを利用するときは、共通の補助グループを作って対象ユーザーを追加できる。

### 問2

動作中のシェルは、開始時に得たUIDとグループの資格情報を保持しているためである。新しくログインするか、新しいセッションを開始して、最新のグループ情報を持つシェルを起動する。

### 問3

rootが読めても、`jdupracticeweb`のプロセスに読み取り権限があるとは限らないためである。`sudo -u jdupracticeweb`は`jdupracticeweb`の権限で読み取り可否を判定する。

### 実践問題

**答え**　一般ユーザーから試すと、最初だけが通常rootになる。二つ目は元のシェルで実行するので、元のユーザー名が出る。

## 参考資料

- Ubuntu Server documentation, [User management](https://ubuntu.com/server/docs/how-to/security/user-management/)（2026-09-24確認。rootと一般・システム用ユーザー、アカウント管理）
- Ubuntu Server documentation, [OpenSSH server](https://ubuntu.com/server/docs/how-to/security/openssh-server/)（2026-09-24確認。公開鍵認証と`authorized_keys`）
- Ubuntu 24.04 man pages, [adduser(8)](https://manpages.ubuntu.com/manpages/noble/man8/adduser.8.html)、[systemd.exec(5)](https://manpages.ubuntu.com/manpages/noble/man5/systemd.exec.5.html)（2026-09-24確認。サービス用ユーザーとプロセスの実行ユーザー）
- Linux man-pages, [passwd(5)](https://man7.org/linux/man-pages/man5/passwd.5.html)、[credentials(7)](https://man7.org/linux/man-pages/man7/credentials.7.html)（2026-09-24確認。UID/GID、ログインシェル、プロセスの資格情報）
- Ubuntu 24.04で調べるには `man id`、`man getent`、`man usermod`、`man gpasswd`、`man su`、`man sudo`

- util-linux公式 [su(1)](https://github.com/util-linux/util-linux/blob/master/login-utils/su.1.adoc)（2026-10-13確認。substitute user、ログインシェル、認証）
- Ubuntu Server公式 [Welcome to the terminal](https://ubuntu.com/server/docs/tutorial/welcome-to-the-terminal/)（2026-10-13確認。sudoをsuperuser doと説明）
- Sudo公式 [sudoマニュアル](https://github.com/sudo-project/sudo/blob/main/docs/sudo.man.in)（2026-10-13確認。許可、対象ユーザー、パスワードと設定）
