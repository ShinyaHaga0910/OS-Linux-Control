# 自力課題　完成条件と確認方法

[日本語](https://github.com/ShinyaHaga0910/OS-Linux-Control/blob/main/2026/materials/ubuntu_os_foundations/docs/ja/missions.md) · [Русский](https://github.com/ShinyaHaga0910/OS-Linux-Control/blob/main/2026/materials/ubuntu_os_foundations/docs/ru/missions.md) · [O‘zbekcha](https://github.com/ShinyaHaga0910/OS-Linux-Control/blob/main/2026/materials/ubuntu_os_foundations/docs/uz/missions.md)

Ubuntu Server 24.04 LTS　／　課題ごとに完成条件を読み、必要なコマンドを自分で選ぼう。手順を復習するときは[練習帳](GUIDED_PRACTICE.md)の同じ番号を見る。統合課題M7には対応する練習はない。

| 課題 | 参照章 | 確認すること |
|---|---|---|
| M1 | 4・5 | ファイルを整理し、ログを抽出する |
| M2 | 6・7 | 共有先の読み書きを分ける |
| M3 | 8・9 | プロセスと導入状態を確認する |
| M4 | 10 | サービスの起動と自動起動を分ける |
| M5 | 6・7・10・11 | 待受・応答・ログを照合する |
| M6 | 5・12 | 二つのホスト間でファイルを渡す |
| M7 | 6・7・10・11 | 学んだ操作を組み合わせる |

P0から始め、P1 → M1 → P2 → M2 の順に進む。P6とM6の次はM7に取り組む。練習と自力課題では別の対象を使うので、一方の合格は他方に引き継がれない。

## 最初にUbuntuへ接続する

AWS Academy Learner Labのセットアップを完了してから、AWSコンソールでCloudShellを開く。CloudShellで次のコマンドを実行し、自分のUbuntu演習サーバーへ接続する。

```bash
ssh jdu-ubuntu
```

接続後、Ubuntuで次を実行する。

```bash
id -un
```

`ssm-user`と表示されることを確認する。この文書のUbuntu側の操作は、この接続先で実行する。CloudShellで操作する課題では、課題中の指示に従って`exit`でCloudShellへ戻る。

## 共通操作

初回構築時に、すべてのMissionは自動で未完成の状態になる。最初にリセットする必要はない。

### 実行ユーザー

Ubuntuへ接続した直後の管理ユーザーは`ssm-user`である。次のコマンドで確認する。

```bash
id -un
```

Ubuntu側では`jdu-check`と`jdu-reset`は、必ず`ssm-user`で実行する。別のユーザーで実行すると、`ssm-user`へ戻る方法を表示して終了する。

演習用ユーザーは`jduops`、`jduviewer`、`jduwriter`である。`ssm-user`から演習用ユーザーへ切り替える例を示す。

```bash
sudo su - jduops
id
```

元の`ssm-user`へ戻る。

```bash
exit
id -un
```

この演習で切り替えるユーザーのうち、パスワードなしで`sudo`を使えるのは`ssm-user`だけである。例えば、`jduwriter`から`jduviewer`へ直接切り替えない。一度`exit`で`ssm-user`へ戻り、そこから`sudo su - jduviewer`を実行する。

`jduapp`、`jduweb`、`jdufinal`、`jduworker`はサービス専用ユーザーである。ログインシェルは`nologin`であり、`su -`による対話ログインは行わない。必要な確認は`ssm-user`から`sudo -u USER COMMAND`で一つのコマンドだけ実行する。

現在の課題を確認する。

```bash
jdu-check M1
```

教員の進捗サーバーが設定されている場合、現在の結果は自動送信される。全問PASSする前でも送信される。

`RESULT`はUbuntu上の課題判定である。`REPORT`はHTTPS送信の成否である。送信に失敗しても、課題のPASS/FAILは変わらない。自分の匿名サーバーIDは次で確認できる。

```bash
jdu-progress id
```

通信を一時的に行わず、手元の判定だけを実行する場合は次を使う。

```bash
jdu-check M1 --no-submit
```

最初からやり直す場合だけ、その課題をリセットする。

```bash
jdu-reset M1
```

リセットすると、その課題の作業結果が初期状態に戻る。これは正常である。LabCheckは状態を修正しない。

## 操作の範囲と困ったときの確認

演習用Ubuntuの、課題で指定された範囲で作業する。PとMの対象を取り違えたときは、変更を重ねる前に現在地とユーザーを確認する。

### 安全上の禁止事項

- `chmod 777`を使わない。
- `/etc/ssh/sshd_config`を変更しない。
- `ssh.service`を停止しない。
- `killall`または広い条件の`pkill`を使わない。
- 秘密鍵を表示、提出、Gitへ追加しない。
- 実習対象外のホストの調査やログインを試さない。

### 判定結果の読み方

| 画面の表示 | 判断 | 次にすること |
|---|---|---|
| 一部の項目だけFAIL | まだ条件を満たしていない項目がある | 課題番号とチェックIDを照合する |
| RESULTはPASS、REPORTは失敗 | 手元の完成状態と送信結果が異なる | ファイルを消さず、接続や登録を確認する |
| M6で片側だけ完了 | 二つの環境を別々に判定する | 未確認の環境を進捗画面で確かめる |

### 教員に状況を伝えるとき

「課題番号」「どの環境で」「何を確認したか」「期待した結果と実際の表示」を伝える。秘密鍵や登録情報は含めない。

> 例　M6のUbuntu側は2件ともPASSになりました。CloudShell側は4件中3件です。どちらからどちらへ転送したかを見直しました。

## M1 ファイルを整理し、ログを抽出する

> コピーした元データと、抜き出した行の内容・順序を見比べる。

### 目的

相対パスと絶対パスを区別する。ディレクトリを作り、ファイルをコピーし、ログから必要な行を取り出す。

### 初期状態

`~/jdu-lab/m1/inbox`に素材がある。`case01`は未完成であり、`staging`に不要な`.tmp` ファイルがある。

### 課題

1. 次のディレクトリ構成を作る。

```text
~/jdu-lab/m1/case01/
├── config/
├── logs/
└── notes/
```

2. `inbox/config/app.conf`を`case01/config/app.conf`へコピーする。
3. `inbox/logs/incident.log`を`case01/logs/incident.log`へコピーする。
4. コピーした二つのファイルの内容を変更しない。
5. `case01`の中から`.tmp` ファイルをすべて除く。
6. `incident.log`から`ERROR`を含む完全な行だけを取り出し、`notes/errors.txt`へ保存する。行番号を付けない。
7. `incident.log`の最後の5行を順序を変えず、`notes/recent.txt`へ保存する。

### 判定

5項目を判定する。ディレクトリ、元ファイル、`.tmp`、`errors.txt`、`recent.txt`がそれぞれ判定に対応する。

```bash
jdu-check M1
```

確認候補: `pwd`, `ls`, `tree`, `mkdir`, `cp`, `rm`, `find`, `grep`, `tail`

## M2 共有先の読み書きを分ける

> 文書を読む操作と、ディレクトリに新しく作る操作を区別する。

### 目的

ユーザーの主グループと補助グループを区別し、共有ディレクトリのアクセス権とsetgidを設定する。

### 初期状態

`jduops`、`jduviewer`、`ops`は存在する。初期状態では、`jduviewer`だけが補助グループ `ops`に誤って所属している。`jduops`は`ops`に所属していない。`/srv/jdu-share`と`README.txt`の所有者、グループ、モードは未完成である。

### 課題

1. `jduops`を補助グループ `ops`へ追加する。
2. `jduviewer`を補助グループ `ops`から削除する。
3. `/srv/jdu-share`を`root:ops`にする。
4. `/srv/jdu-share`をモード `2775`にする。setgidを使う。全員に書き込みを許可しない。
5. `/srv/jdu-share/README.txt`を`root:ops`、モード `664`にする。
6. `ssm-user`から`sudo su - jduops`で切り替える。共有ディレクトリにファイルを作る。新しいファイルのグループが`ops`になることも確認する。
7. `jduviewer`が`README.txt`を読めることを確認する。
8. `jduviewer`が共有ディレクトリにファイルを作れないことを確認する。

`jduops`での確認後は`exit`で`ssm-user`へ戻る。次に`sudo su - jduviewer`で切り替える。`jduviewer`での確認後も`exit`で戻る。最後に`id -un`が`ssm-user`であることを確認してから`jdu-check M2`を実行する。

### 判定

6項目を判定する。新しく作ったファイルの名前や内容は提出物ではない。採点時に`jdu-check`が`jduops`として一時ファイルを作り、作成権限と`ops`グループの継承を確認する。最後の閲覧担当者の判定は、この作成テストが成功した場合だけPASSになる。したがって最後の2項目がFAILなら、先に作成テストを確認する。

| チェックID | 確認する完成状態 |
| --- | --- |
| `M2-ID-01` | `jduops`は`ops`に所属し、`jduviewer`は所属しない。 |
| `M2-PERM-01` | 共有ディレクトリの所有者とグループは`root:ops`。 |
| `M2-PERM-02` | 共有ディレクトリの権限はsetgidを含む`2775`。 |
| `M2-PERM-03` | `README.txt`の所有者・グループ・権限は`root:ops`、`664`。 |
| `M2-PERM-04` | `jduops`が新規ファイルを作れ、そのグループは`ops`。 |
| `M2-PERM-05` | 上の作成テストが成功し、`jduviewer`は`README.txt`を読めるが、新規ファイルを作れない。 |

`M2-ID-01`がFAILなら、両ユーザーの現在の所属グループを確認する。設定が正しいのにFAILが続く場合は、リセットせず、FAILのチェックIDを教員に伝える。`jdu-check M2`は`ssm-user`で実行する。

```bash
jdu-check M2
```

確認候補: `id`, `groups`, `getent passwd`, `getent group`, `stat`, `namei`, `chown`, `chmod`, `usermod`, `sudo -u`

禁止: `chmod 777`

## M3 プロセスと導入状態を確認する

> 対象のPIDとサービス名を照合し、パッケージの導入を別に確かめる。

第8・9章と練習P3の両部分を終えてから取り組む。第10章では、サービスの起動と自動起動を詳しく学ぶ。

### 目的

サービスとプロセスを対応させ、対象のサービスを停止する。Ubuntu パッケージを調査し、インストールする。

### 初期状態

`jdu-m3-process1.service`、`jdu-m3-process2.service`、`jdu-m3-process3.service`が通常のsystemd ユニットとして動いている。`cmatrix`は未インストールである。初期状態を確認するには、次を使う。

```bash
systemctl list-units --type=service 'jdu-m3-*'
systemctl status jdu-m3-process1.service jdu-m3-process2.service jdu-m3-process3.service
```

### 課題A: process2だけを停止する

1. `jdu-m3-process2.service`のMain PIDを調べ、手元にメモする。
2. `ps`で同じPIDのプロセスを確認する。
3. 対象のサービスを停止する。
4. `process2`が停止し、`process1`と`process3`が動いていることを確認する。

メモしたPIDを直接停止するのではなく、systemdが管理するサービスを停止する。

### 課題B: cmatrixをインストールする

1. パッケージ情報を確認する。
2. `apt`で`cmatrix`をインストールする。
3. コマンドを実行する。終了は`Ctrl+C`とする。

### 判定

2課題を判定する。課題A全体で1件、課題B全体で1件である。提出ファイルはない。

```bash
jdu-check M3
```

確認候補: `systemctl status`, `systemctl stop`, `systemctl is-active`, `ps`, `apt show`, `apt install`, `command -v`

## M4 サービスの起動と自動起動を分ける

> 現在の稼働と自動起動の設定を一つずつ見る。

### 目的

ユニットファイルの設定を読み、サービスのactiveとenabledを区別する。

### 初期状態

教師が用意した`jdu-status.service`はloaded、inactive、disabledである。ユニットファイルは完成済みである。

### 課題

1. `systemctl cat jdu-status.service`で`User`、`WorkingDirectory`、`ExecStart`を読む。
2. ユニットファイルを変更せず、サービスを起動する。
3. 起動時に自動で動くよう設定する。
4. activeとenabledを別々に確認する。

### 判定

2課題を判定する。変更されていないユニットのactiveとenabledを別々に確認する。提出ファイルはない。

```bash
jdu-check M4
```

確認候補: `systemctl cat`, `systemctl start`, `systemctl enable`, `systemctl is-active`, `systemctl is-enabled`

## M5 待受・応答・ログを照合する

> 同じサービスのPID、待受、今回の要求と記録を対応させる。

### 目的

サービスの実行状態を、待受アドレス、ポート、HTTP応答、ログの四つから確かめる。

### 初期状態

教師が用意した`jdu-web.service`はloaded、inactive、disabledである。ユニットファイルと配信用ファイルは完成済みである。TCP 8081には待受ソケットがない。

### 課題

1. ユニットファイルの`User`、`ExecStart`、アドレス、ポート、配信ファイルのパスを読む。
2. ユニットファイルを変更せず、`jdu-web.service`を起動する。
3. `127.0.0.1:8081`で通信を待ち受けているソケットを確認する。この状態を待受ソケットという。
4. 待受ソケットを所有するプロセスのPIDと、サービスのMain PIDを比較する。
5. `0.0.0.0:8081`や`[::]:8081`で待ち受けていないことを確認する。
6. `http://127.0.0.1:8081/`へリクエストを送り、HTTP 応答を確認する。
7. サービス用ユーザー `jduweb`が配信用ファイルを読めることを確認する。ファイルと親ディレクトリのアクセス権も確認する。
8. `http://127.0.0.1:8081/m5-check`へリクエストを送る。
9. 現在のサービス起動に対応するジャーナルで`REQUEST path=/m5-check`を確認する。
10. TCP 18081に待受ソケットがなく、HTTP リクエストが失敗することを確認する。

### 判定

4課題を判定する。待受とPID、HTTPとファイルの読み取り、学生が送ったリクエストのログ、待受のあるポートとないポートの比較が対応する。LabCheckが送る`/` リクエストは、学生の`/m5-check`を代行しない。

```bash
jdu-check M5
```

## M6 二つのホスト間でファイルを渡す

> 最初に実行場所を確認する。Ubuntu側2件とCloudShell側4件を両方見る。

### 目的

CloudShellを接続元、Ubuntuを接続先として区別する。SSHリモートコマンドと`scp`のアップロード、ダウンロードを使う。

### 初期状態

SSH鍵、接続名 `jdu-ubuntu`、Session Managerの中継設定は構築済みである。これらは課題点に含めない。CloudShellとUbuntuのMission ファイルは存在しない。

### 課題

1. CloudShellで`id -un`、`hostname`、`pwd`を確認する。
2. `ssh jdu-ubuntu`またはSSHリモートコマンドで、Ubuntu側の同じ3項目を確認する。
3. CloudShellの`~/jdu-lab/m6/local-source.txt`へ、次の一行だけを書く。

```text
JDU SSH transfer test
```

4. `scp`で、Ubuntuの`~/jdu-lab/m6/upload.txt`へアップロードする。
5. SSHリモートコマンドを使い、Ubuntuに`~/jdu-lab/m6/remote-result.txt`を作る。値を手入力しない。

```text
REMOTE_USER=<Ubuntuで取得したuser>
REMOTE_HOST=<Ubuntuで取得したhostname>
REMOTE_PATH=<Ubuntuで取得したhome directory>
```

6. `scp`で、Ubuntuの`remote-result.txt`をCloudShellの`~/jdu-lab/m6/downloaded-result.txt`へダウンロードする。
7. 送信前後と受信前後の内容を`sha256sum`で比較する。

### 判定

| M6の実行場所 | 進捗画面の欄 | 満点 |
|---|---|---|
| Ubuntu | `M6 Ubuntu` | 2件 |
| CloudShell | `M6 CloudShell` | 4件 |

Ubuntu側は2課題を判定する。UbuntuへSSHで入った状態で実行する。この結果は進捗画面の`M6 Ubuntu`へ送られる。

```bash
jdu-check M6
```

CloudShell側は4課題を判定する。Ubuntuから`exit`してCloudShellへ戻った後に実行する。この結果は進捗画面の`M6 CloudShell`へ送られる。

```bash
jdu-check M6
```

進捗画面のM6欄は、Ubuntu `2/2`、CloudShell `4/4`、合計`6/6`を別々に表示する。M6のMission完了は両方が全件PASSになった時点である。どちらか一方だけを再実行しても、もう一方の最新結果は保持される。

両方で全件`PASS`にする。秘密鍵を表示、提出、移動しない。SSH サービス、SSH設定、`authorized_keys`を変更しない。

確認候補: `ssh`, `scp`, `sha256sum`, `id`, `hostname`, `pwd`, `printf`

## M7 学んだ操作を組み合わせる

> 変更した結果を、利用者とサービス双方の立場から確かめる。

### 目的

M2、M4、M5の知識を、新しいサービスへ自力で適用する。新しいコマンドは追加しない。

### 初期状態

- 教師配布の`jdu-final.service`はloaded、inactive、disabledである。
- `/srv/jdu-final`と`index.txt`は存在しない。
- `jduwriter`と`jduviewer`は`finalops`に所属していない。

### 課題

1. `systemctl cat jdu-final.service`で`User`、`WorkingDirectory`、`ExecStart`を読む。
2. `/srv/jdu-final`を`root:finalops`、モード `2775`で作る。
3. `/srv/jdu-final/index.txt`を作る。内容は`/etc/jdu-lab/final-marker`と同じ一行にする。
4. `index.txt`を`root:finalops`、モード `664`にする。
5. `jduwriter`を`finalops`へ追加する。`jduviewer`は追加しない。
6. 書き込み担当者が内容を更新でき、閲覧担当者が更新できないことを確認する。
7. ユニットファイルを変更せず、サービスを起動し、自動起動を有効にする。
8. サービスが`jdufinal`で動き、`127.0.0.1:8090`だけで待ち受けることを確認する。
9. HTTP 応答がステータス 200で、指定識別文字列を返すことを確認する。
10. `http://127.0.0.1:8090/m7-check`へリクエストを送る。
11. 現在のサービス起動に対応するジャーナルで`REQUEST path=/m7-check`を確認する。

ユーザーを切り替える場合は、`ssm-user`から`sudo su - jduwriter`または`sudo su - jduviewer`を使う。各確認後は`exit`で`ssm-user`へ戻る。最後に`id -un`を確認してから`jdu-check M7`を実行する。

### 判定

6課題を判定する。ファイル構成、writer/viewer、サービス、ソケット、HTTP、ジャーナルが対応する。ユニットファイル、SSH設定、LabCheckを変更しない。

```bash
jdu-check M7
```

確認候補: `id`, `getent`, `stat`, `chown`, `chmod`, `systemctl`, `ps`, `sudo ss -lntp`, `curl`, `sudo journalctl`
