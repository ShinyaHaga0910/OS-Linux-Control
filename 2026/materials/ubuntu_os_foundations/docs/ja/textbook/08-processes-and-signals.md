# 第8章 プログラム、プロセス、PID、シグナル

[日本語](08-processes-and-signals.md) · [Русский](../../ru/textbook/08-processes-and-signals.md) · [O‘zbekcha](../../uz/textbook/08-processes-and-signals.md)

> 同じコマンドを二度起動した。片方だけに終了を頼むには、名前のほかに何を見ればよいか。

## 8.1 一つのプログラムから複数のプロセスが生まれる

例えば `sleep` は、指定した秒数だけ待つプログラムだ。二度起動すれば、それぞれにPIDが付く。プログラムのファイルは一つのままだ。

![配布する単位、保存された命令、動いている実体、起動を管理する単位を分ける。](../../../assets/figures/fig12-program-process-service.svg)

**図8-1　配布する単位、保存された命令、動いている実体、起動を管理する単位を分ける。**

## 8.2 PIDとPPIDを見比べる

Bashで次を続けて入力する。`$$` は今のシェルのPID、`&` は終了を待たずに次の入力を受け付ける指定、`$!` は直前にバックグラウンドで開始した処理のPIDだ。

```bash
echo "$$"
sleep 120 &
first=$!
sleep 120 &
second=$!
ps -p "$first,$second" -o pid,ppid,user,stat,comm
```

| 欄 | 読み取ること |
|---|---|
| PID / PPID | 各行のPIDは異なる。親の番号PPIDはどちらも今のBashのPID |
| USER / COMM | 実行ユーザーとコマンド名。二行で同じでもよい |
| STAT | 状態。`S` は割り込み可能な待機、`R` は実行中または実行可能 |

<!-- page -->

## 8.3 サービスの主プロセスを特定する

```bash
systemctl status systemd-journald.service --no-pager
```

ログを集めるサービスの `Main PID` を探そう。`ps -e -o pid,ppid,user,stat,comm` ではシステム全体から同じ番号の行を探せる。P3でも、似た名前のどのサービスが対象かを見分けてから操作する。ログ収集サービスは観察だけに使う。

## 8.4 手前で待つか、裏で進めるか

フォアグラウンドでは通常、処理が終わるまでシェルは次の命令を待つ。バックグラウンドでは並行して入力できる。`jobs -l` でこのシェルのジョブ番号とPIDを確認しよう。`fg` はジョブを手前に戻し、`bg` は一時停止したジョブを裏で再開する。ジョブ番号とPIDは別の番号だ。

## 8.5 シグナルを送る前に対象を確認する

次の操作は8.2の直後、同じ端末で行う。`jobs -l` で二つとも自分が始めた `sleep` で、まだ実行中であることを確認する。終わっていたらシグナルを送る必要はない。

```bash
jobs -l
ps -p "$first,$second" -o pid,user,comm,args
```

**一つ目がまだ自分のsleepなら**、`kill -TERM "$first"` を実行し、もう一度 `jobs -l` を見る。残った二つ目は時間が来ると自動で終了する。

TERMは終了を求める通知で、プログラムが後片付けを行える。KILLは強制終了で、後片付けの機会を奪う。サービスを止める目的なら、管理しているsystemdを通した操作が基本になる。

<!-- page -->

## 8.6 終了すると何が残るか

`command -v sleep` でプログラムの場所を確かめる。二つの処理が終わってもファイルは残る。`top` ではプロセス一覧の変化を観察できる。`q` で終了する。

サービスによってはプロセスの終了後にsystemdが再起動する。`Restart=` はその条件を指定する。同じ名前が再び表示されたときは、PIDが前と同じかも確認しよう。

## 8.7 ファイルの形で実行状態を読む

```bash
printf 'PID=%s\n' "$$"
cat "/proc/$$/comm"
readlink -f "/proc/$$/cwd"
pwd -P
```

`/proc` は実行中の状態を見せる仮想ファイルシステムだ。`comm` には名前、`cwd` にはそのプロセスの作業場所へのリンクがある。最後の二行は通常同じ場所を指す。

| 観察したいこと | 選ぶ道具 |
|---|---|
| 端末で始めたジョブ | `jobs -l` |
| 指定した時点の一覧 | `ps` |
| 状態の変化を見続ける | `top` |
| 一つのプロセスの作業場所 | `/proc/PID/cwd` |

## 章末問題

### 問1　パッケージ、プログラム、プロセス、サービスはどう違うか。

### 問2　シグナルを送る前に、PIDを`ps`で照合するのはなぜか。

### 問3　TERM送信後にサービスが再び動いたら、ユニットファイルの何を確認するか。

### 実践問題　`ps` で二行の `sleep` のPPIDが同じだった。同じプロセスを二度表示したのか。

<!-- page -->

## 章末解答

### 問1

パッケージはプログラムや設定を配布・導入する単位である。プログラムは保存された命令群である。プロセスはプログラムの実行中の状態である。サービスは継続的な機能を提供し、systemdなどが管理する単位である。

### 問2

PIDは起動のたびに変わり、終了後に別のプロセスへ再利用されることがあるためである。PIDだけでなく、実行ユーザー、コマンド名、引数を照合し、意図したプロセスか確認する。

### 問3

`Restart=`などの再起動設定を確認する。プロセスが終了しても、systemdがその設定に従って再起動する場合がある。

### 実践問題

**答え**　PIDが異なればその時点で別々のプロセスだ。PPIDの一致は同じ親から起動されたことを示す。

## 読み取り練習　同じ名前のプロセスを区別する

```text
  PID  PPID USER      STAT COMMAND
 4100  3900 ssm-user S    bash
 4108  4100 ssm-user S    sleep
 4112  4100 ssm-user S    sleep
```

PID 4108の親はどの行だろう。PPIDの4100をPID欄から探すと、1行目のBashに戻る。4112も同じ親を持つ。これらは説明用の番号で、実際の操作には現在の表示を使う。

## 参考資料

- Linux man-pages / Ubuntu 24.04の`man ps`、`man kill`、`man proc`
- [GNU Bash Reference Manual](https://www.gnu.org/software/bash/manual/bash.html), [Special Parameters](https://www.gnu.org/software/bash/manual/html_node/Special-Parameters.html)（2026-09-24確認。`$$`はシェルのPID）
- Ubuntu 24.04 man page, [systemd.service(5)](https://manpages.ubuntu.com/manpages/noble/man5/systemd.service.5.html)（2026-09-24確認。`Restart=`）
- Ubuntu 24.04 man page, [systemctl(1)](https://manpages.ubuntu.com/manpages/noble/man1/systemctl.1.html)（2026-09-24確認。`status`と`show`）
