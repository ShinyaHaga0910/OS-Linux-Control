# 第10章 systemdとサービス

[日本語](10-services-and-systemd.md) · [Русский](../../ru/textbook/10-services-and-systemd.md) · [O‘zbekcha](../../uz/textbook/10-services-and-systemd.md)

> 今日サービスを起動できた。明日サーバーを起動し直したときも、自動で動くだろうか。

## 10.1 サービスは誰が起動するか

個人のシェルから起動した処理は、ログアウト後も動く保証がない。サーバーでは、人がログインする前から必要な機能がある。UbuntuではPID 1のsystemdが起動順序や停止を管理する。管理対象をユニットと呼び、サービスの名前には `.service` が付く。

![設定を読むsystemdと、要求に応じるサービスプロセスの役割を分ける。](../../../assets/figures/fig14-systemd-service-lifecycle.svg)

**図10-1　設定を読むsystemdと、要求に応じるサービスプロセスの役割を分ける。**

## 10.2 ファイルから起動条件を読む

```bash
systemctl cat jdu-practice-status.service
```

P4で使うユニットファイルを表示する。`systemctl cat` は追加の上書き設定（ドロップイン）も表示する。ファイルは完成済みなので編集しない。

| 探す行 | P4での読み方 |
|---|---|
| `User=` | `jdupracticeapp` の権限で実行する |
| `WorkingDirectory=` | `/srv/jdu-practice-status` から開始する |
| `ExecStart=` | `jdu-http-service` の起動命令。引数にポート `8180` がある |
| `Restart=on-failure` | 異常終了した場合に再起動する設定 |
| `WantedBy=multi-user.target` | 有効化したとき、どの起動対象に結び付くか |

この時点で分かったのは起動の条件だ。今プロセスが存在するかは別に調べる。

<!-- page -->

## 10.3 現在の状態と起動時の設定

```bash
systemctl is-active jdu-practice-status.service
systemctl is-enabled jdu-practice-status.service
```

一行目は現在の状態、二行目は起動の設定を読む。下の表はP4のように常駐し、自動起動の設定を持つサービスの例だ。

| 今の状態 | `disabled` 自動起動の設定なし | `enabled` 自動起動の設定あり |
|---|---|---|
| `inactive` 停止中 | P4の開始時 | 停止中のまま有効化した例 |
| `active` 稼働中 | 手動で起動した直後の例 | P4の目標 |

**観察**　練習帳で `start` を実行したあと、上の二行をもう一度試す。続いて `enable` の後にも比べる。どの列、どの行へ移ったかを指で追おう。再起動して試す必要はない。

## 10.4 どこに変更を加えるか

| 操作 | 変わるもの |
|---|---|
| `start` / `stop` | 今のサービスを起動する／停止する |
| `enable` / `disable` | 起動時の依存関係を登録する／外す |
| `restart` | サービスを起動し直す |
| `reload` | 対応するサービスに自身の設定を読み直させる |
| `daemon-reload` | systemdにユニットファイルなどを読み直させる |

`enabled` でも設定ミスなどで起動に失敗することがある。`disabled` でも手動起動やほかのユニットからの要求で動く場合がある。`failed` が表示されたら、失敗の記録を確認する。

<!-- page -->

## 10.5 設定と実際の動きを照合する

P4の起動後に、主プロセスの番号を変数に入れる。`0` や空欄が返ったときは次に進まず、状態を見直す。

```bash
unit=jdu-practice-status.service
pid=$(systemctl show -p MainPID --value "$unit")
printf '%s\n' "$pid"
```

番号が確認できたら、同じ端末で次を実行する。

```bash
ps -p "$pid" -o pid,user,comm,args
sudo readlink -f "/proc/$pid/cwd"
```

`USER` と `User=`、二行目の出力と `WorkingDirectory=` を見比べる。一般には起動したあとで作業場所が変わることもある。不一致の場合は、同じプロセスを見ているか確認する。

## 10.6 activeの先を調べる

起動中でも、想定したポートで待ち受けていなかったり、応答用のファイルを読めなかったりする。次章では通信とログを使って確かめる。

## 10.7 プロセスが一覧で見つからないとき

`systemctl status` に表示されるのは特定のユニットに関する情報だ。端末で始めた処理まで含む全体像は `ps -e`、特定のサービスの状態は `systemctl status ユニット名 --no-pager` で見る。

## 章末問題

### 問1　ユニットファイル、systemd、サービスプロセスの3者の役割の違いを説明しよう。

### 問2　サービスの状態において「active かつ disabled」という組み合わせは成立し得るか。その状態が何を意味するかを含めて説明しよう。

### 問3　ユニットファイルに定義された `WorkingDirectory` の設定が、実際の稼働プロセスへ正しく反映されているかを `/proc` 配下の情報を用いて確認する方法を説明しよう。

### 実践問題　サービスが `inactive` で `enabled` だった。起動の設定を変えずに今すぐ動かすには何を使うか。

<!-- page -->

## 章末解答

### 問1

ユニットファイルは起動方法などの設定を記す。systemdはその設定を使ってサービスを管理する。サービスプロセスは、実際の処理を行う稼働中のプログラムである。

### 問2

成立する。`active`は現在動いていること、`disabled`はそのユニットの自動起動が有効化されていないことを示す。手動の`start`で起動したサービスが、その状態になり得る。

### 問3

稼働中サービスのMain PIDを`systemctl show --property MainPID --value ユニット名`で調べる。`readlink -f /proc/PID/cwd`で、そのプロセスの現在の作業ディレクトリを確認する。表示されたパスをユニットファイルの`WorkingDirectory=`と照合する。

### 実践問題

**答え**　`systemctl start` で起動し、`is-active` で結果を確かめる。`enable` を繰り返す必要はない。

## 読み取り練習　変化したのはどちらか

| 時点 | `is-active` | `is-enabled` |
|---|---|---|
| 操作前 | inactive | disabled |
| 操作後 | inactive | enabled |

この変化を説明できるのは、例えば `enable` だけを実行した場合だ。すぐに動かす操作はまだ行っていない。

## 参考資料

- Ubuntu 24.04 [systemctl(1)](https://manpages.ubuntu.com/manpages/noble/man1/systemctl.1.html)、[systemd.exec(5)](https://manpages.ubuntu.com/manpages/noble/man5/systemd.exec.5.html)、[proc_pid_cwd(5)](https://manpages.ubuntu.com/manpages/noble/man5/proc_pid_cwd.5.html)（2026-09-24確認）
- 公開Lab v1.0.0のP4/M4 unitとchecker（Lab固有値の正本）
