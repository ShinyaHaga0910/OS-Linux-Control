# 第2章 Unixから現在のOSへ

[日本語](02-unix-linux-os-history.md) · [Русский](../../ru/textbook/02-unix-linux-os-history.md) · [O‘zbekcha](../../uz/textbook/02-unix-linux-os-history.md)

> macOSでもUbuntuでも `ls` が使えた。二つのOSは同じカーネルを使っているのだろうか。

## 2.1 Unixから続く操作の考え方

1969年、ベル研究所でUnixの開発が始まった。現在のLinuxを使うときにも、当時から発展してきた考え方に出会う。ファイルを階層で整理し、複数のユーザーを区別し、小さな道具を組み合わせるという考え方だ。

![初期Unixの開発に使われた機種DEC PDP-7の保存機](../../../assets/historical/dec-pdp-7-computergeek7066-cc-by-sa-4.0.jpg)

**写真2-1　初期Unixの開発に使われた機種DEC PDP-7の保存機。2018年、米国の博物館で撮影。撮影: ComputerGeek7066、[Wikimedia Commons](https://commons.wikimedia.org/wiki/File:DEC_PDP-7.jpg)、[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)（無加工）。**

写真は同じ機種の保存機で、ベル研究所で実際に使われた個体とは異なる。

**試す**　次の二行を比べる。最初は全文を表示し、次は `|` で出力を別の道具に渡す。`head -n 2` は受け取った先頭2行を表示する。

```bash
cat /etc/os-release
cat /etc/os-release | head -n 2
```

## 2.2 GNUの道具とLinuxカーネル

1983年に発表されたGNUプロジェクトは、自由に利用できるUnix互換の環境を目指した。入力を解釈するBashや、`ls`、`cp` などを含むGNU coreutilsは、この取り組みから生まれた。Linuxカーネルは1991年に独立して開発が始まった。由来の違う道具を一つの環境で使っている。

<!-- page -->

## 2.3 似た操作と、同じ由来を区別する

![LinuxはUnixの設計から影響を受けた。矢印ごとに何が伝わったかを読む。](../../../assets/figures/fig03-os-history-map.svg)

**図2-1　LinuxはUnixの設計から影響を受けた。矢印ごとに何が伝わったかを読む。**

Unixのような操作や設計を持つ環境を広くUnix系と呼ぶ。歴史上のソースコードの継承や、製品が受けるUNIX商標の認証は、それぞれ別に確認する必要がある。

## 2.4 Ubuntuを構成するもの

![Ubuntuに含まれる道具の例。どの道具を採用し、どう更新するかは配布元が決める。](../../../assets/figures/fig04-linux-distribution-stack.svg)

**図2-2　Ubuntuに含まれる道具の例。どの道具を採用し、どう更新するかは配布元が決める。**

同じLinuxカーネルを使うUbuntu、Debian、Fedoraでも、ソフトウェアの導入方法や初期設定は異なる。検索で見つけた手順を試す前に、対象のディストリビューションと版を確認しよう。

## 2.5 macOSとWindowsにも共通する仕事

macOSの基盤DarwinにはMachやBSD由来の技術がある。現在のWindowsはWindows NT系であり、初期のMS-DOSを土台にした系列と区別する。どのOSでもファイルや実行中の処理を管理する必要がある。

| 比べる点 | Ubuntu | macOS | Windows |
|---|---|---|---|
| ホームの例 | `/home/aki` | `/Users/aki` | `C:\Users\aki` |
| シェルの例 | Bash | zsh | PowerShell |
| 基盤 | Linux | Darwin | Windows NT |

<!-- page -->

## 2.6 同じ目的を、違う環境で達成する

別のOSへ移ったときは、まず目的を言葉にしよう。例えば「ホームにある文書を一覧にしたい」。そこから、そのOSでのホームの位置、今のシェル、一覧を表示するコマンドを順に調べる。WindowsでWSLを使ってLinuxのコマンドが動いても、Windows全体のカーネルを判定する根拠にはならない。

## 2.7 手元の環境で三つの名前を集める

```bash
uname -s
grep '^NAME=' /etc/os-release
printf '%s\n' "$BASH_VERSION"
```

| 結果の例 | 分かったこと | この行だけでは分からないこと |
|---|---|---|
| `Linux` | カーネルの種類 | UbuntuかFedoraか |
| `NAME="Ubuntu"` | 配布元が付けたOS名 | 実行中のシェル |
| `5.2.…` | Bashが持つ版情報 | カーネルの版 |

最後の行はBashの変数を表示する。別のシェルで空欄になったら、Bash用の変数が設定されているかを考えよう。変数と引用符は第5章で試す。

## 章末問題

### 問1　LinuxとUbuntuの違いを、「カーネル」と「ディストリビューション」という用語を用いて説明しよう。

### 問2　シェルとは何か。Bashを例に説明しよう。

### 問3　macOSをLinuxディストリビューションと呼べない理由を説明しよう。

### 問4　Windowsにもプロセスやアクセス権が存在することは、WindowsがUnixから直接派生した証拠になるか。理由とともに答えよう。

### 実践問題　別のPCで `uname -s` が `Linux` だった。Ubuntu用のパッケージ導入手順をすぐ使えるか。

<!-- page -->

## 章末解答

### 問1

Linuxはプロセス、メモリ、デバイスなどを管理するカーネルである。UbuntuはLinuxカーネルに、GNUツール群、シェル、ライブラリ、パッケージ管理、設定などを組み合わせたLinuxディストリビューションである。

### 問2

シェルは、利用者が入力した文字列をコマンドとして解釈し、プログラムの起動、引数の受け渡し、リダイレクト、パイプ、変数展開、スクリプト実行などを行うユーザー空間のプログラムである。BashはGNUプロジェクトが開発するシェルの一つであり、Linuxカーネルそのものではない。

### 問3

macOSはDarwinを基盤とし、その中核にはMachやBSD由来の技術が使われている。Linuxカーネルを中核としていないため、Linuxディストリビューションではない。

### 問4

証拠にはならない。プロセスやアクセス権は、現代のOSが共通して必要とする機能である。Windows NT系はUnix系とは別の系統であり、`cmd.exe`やPowerShellの構文、コマンド、パス、管理方法もBashを中心とするUnix系環境とは異なる。

### 実践問題

**答え**　まだ判断できない。`/etc/os-release` でディストリビューションと版を調べ、使えるパッケージ管理ツールを確認する。

## 参考資料

- Dennis M. Ritchie, [The Evolution of the Unix Time-sharing System](https://www.nokia.com/bell-labs/about/dennis-m-ritchie/hist.html)（2026-09-18確認）
- Bell Labs, [A history of computing at Bell Research Laboratories (1937-1975)](https://archive.computerhistory.org/resources/access/text/2022/08/102804421-05-01-acc.pdf)（2026-09-24確認。初期UnixとPDP-7の関係）
- Wikimedia Commons, [DEC PDP-7.jpg](https://commons.wikimedia.org/wiki/File:DEC_PDP-7.jpg)（2026-09-24確認。ComputerGeek7066撮影、CC BY-SA 4.0。2018年に保存機を撮影）
- GNU Project, [Initial Announcement](https://www.gnu.org/gnu/initial-announcement.en.html)（2026-09-18確認）
- GNU Project, [What is a shell?](https://www.gnu.org/software/bash/manual/html_node/What-is-a-shell_003f.html)（2026-09-21確認）
- GNU Project, [What is Bash?](https://www.gnu.org/software/bash/manual/html_node/What-is-Bash_003f.html)（2026-09-21確認）
- Linux Kernel Documentation, [Introduction](https://cdn.kernel.org/doc/html/latest/process/1.Intro.html)（2026-09-18確認）
- Apple, [Kernel Architecture Overview](https://developer.apple.com/library/archive/documentation/Darwin/Conceptual/KernelProgramming/Architecture/Architecture.html)（2026-09-18確認。旧archiveであるため歴史・構成の確認に限定）
- Microsoft, [Windows NT Build History](https://learn.microsoft.com/en-us/sysinternals/resources/archive/v02n03)（2026-09-18確認。歴史資料）
- Microsoft Learn, [Windows commands](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/windows-commands)（2026-09-21確認）
