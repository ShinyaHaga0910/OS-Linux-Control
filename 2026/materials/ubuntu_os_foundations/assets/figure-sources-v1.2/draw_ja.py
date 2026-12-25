"""Draw the 20 Japanese textbook figures as accessible vector diagrams."""
from pathlib import Path
from html import escape
from unicodedata import east_asian_width

OUT = Path(__file__).resolve().parents[1] / "figures"
ink,green,blue,red = "#122c46","#00786a","#265d98","#ad4a23"
colors = [("#d8f2ed",green),("#e2edfa",blue),("#ffead8",red),(ink,"white")]
def box(x,y,w,h,fill):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}"/>')

def label(x,y,s,n=23,c=ink,b=600,w=940):
    length=sum(1 if east_asian_width(ch) in "WFA" else .62 for ch in s)
    size=min(n, round(w/length,1))
    assert size>=17,(s,size)
    parts.append(f'<text text-anchor="middle" x="{x}" y="{y}" font-size="{size}" font-weight="{b}" fill="{c}">{escape(s)}</text>')

def arrow(x,y,x2,y2,dotted=False):
    dash='stroke-dasharray="7 5"' if dotted else ''
    parts.append(f'<path d="M{x} {y} L{x2} {y2}" {dash} stroke="{ink}" stroke-width="3" marker-end="url(#tip)"/>')

def card(x,y,w,a,b,k=0):
    bg,c=colors[k]
    box(x,y,w,88,bg)
    label(x+w/2,y+35,a,25,c,700,w-14)
    label(x+w/2,y+69,b,21,ink if k!=3 else 'white',400,w-12)

def row(y,items,order=None,reverse=False):
    w=(968-(len(items)-1)*48)/len(items)
    for i,(a,b) in enumerate(items):
        x=16+i*(w+48)
        card(x,y,w,a,b,order[i] if order else i%3)
        if i:
            if reverse:arrow(x-4,y+44,x-40,y+44)
            else:arrow(x-44,y+44,x-8,y+44)

def strip(y,a,b,k=1):
    bg,c=colors[k]
    box(16,y,968,52,bg)
    label(181,y+34,a,23,c,700,314)
    label(660,y+34,b,22,ink if k!=3 else 'white',500,620)

def start(title,h):
    global parts
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{h}" viewBox="0 0 1000 {h}" font-family="Noto Sans CJK JP,Noto Sans JP,Yu Gothic,sans-serif">',
           f'<title>{escape(title)}</title>',
           f'<defs><marker id="tip" markerWidth="5" markerHeight="5" refX="4" refY="2.5" orient="auto"><path d="M0 0L5 2.5L0 5Z" fill="{ink}"/></marker></defs>']
    box(0,0,1000,h,"#f6f8fa")

def save(fid):
    target,=OUT.glob('fig'+fid+'-*.svg')
    target.write_text('\n'.join(parts+['</svg>','']),encoding='utf8')

start('PCとサーバーの共通点',238)
card(16,14,474,'手元のPC','ブラウザーでページを要求する',0)
card(510,14,474,'サーバー','Webプログラムが要求に応じる',1)
strip(114,'OS','実行・記憶・保護・通信を管理する',3)
strip(174,'ハードウェア','CPU　／　メモリ　／　ストレージ　／　通信装置',1)
save('01')

start('cat がカーネルへ依頼し、結果を受け取る',240)
strip(13,'ユーザー空間','シェルが cat を起動する。cat が内容を表示する',0)
arrow(160,70,160,164)
arrow(835,164,835,70)
label(332,123,'開く・読む',24,green)
label(664,123,'データ・エラー',24,blue)
label(500,94,'システムコール',19,ink)
strip(175,'カーネル空間','パスをたどり、権限を確認し、データを取り出す',1)
save('02')

start('起動の主な段階',165)
row(14,[('ファームウェア','機器の初期化'),('ブートローダー','カーネルの読込'),('カーネル','OSの初期化'),('systemd','PID 1')],[0,0,1,3])
label(500,142,'systemd が依存関係に従い、ログ収集やWebなどのサービスを起動する。',22)
save('02b')

start('操作する場所とSSH接続',176)
row(14,[('学生のPC','ブラウザーを開く'),('CloudShell','ssh jdu-ubuntu'),('Ubuntu Server','ssm-user で操作')])
arrow(820,131,530,131)
label(429,139,'exit で戻る',22,red)
save('02c')

start('設計の影響と技術の由来',274)
card(16,14,264,'Unix','1969年に開発開始')
card(565,14,419,'Linux','独立して実装したカーネル',1)
label(423,44,'設計上の影響',21)
arrow(284,64,553,64,True)
card(16,114,264,'Mach・BSD など','複数の技術')
card(565,114,419,'Darwin','macOSの基盤',1)
label(423,145,'技術を取り入れた',21)
arrow(284,164,553,164)
strip(212,'Windows NT系','独立した系統。現在のWindowsにつながる',2)
save('03')

start('Ubuntuを構成するもの',202)
strip(14,'Ubuntu','一つの環境として配布・更新する',3)
strip(75,'ユーザー空間','Bash・GNU coreutils・ライブラリ・APT・systemd',0)
strip(136,'Linuxカーネル','プロセス・ファイル・機器・通信などを管理する',1)
save('04')

start('操作の二つの経路',222)
row(14,[('GUI','クリック'),('アプリケーション','画面の操作を処理'),('カーネル','ファイルを開く')],[0,1,3])
row(120,[('CLI','端末で入力'),('Bash が cat を起動','文字を解釈して実行'),('カーネル','ファイルを開く')],[0,1,3])
save('05')

start('ルートからホームと設定ファイルをたどる',237)
for x,y,s,w,k in [(16,93,'/',80,3),(169,18,'etc',130,1),(372,18,'os-release',223,1),(169,93,'home',130,0),(372,93,'ssm-user',222,0),(660,93,'jdu-lab',165,0),(891,93,'p0',92,0),(169,168,'srv',130,1),(372,168,'jdu-practice-share',310,1)]:
    box(x,y,w,50,colors[k][0])
    label(x+w/2,y+34,s,23,colors[k][1],700,w-12)
parts.append(f'<path d="M96 118H130 M130 43V193" fill="none" stroke="{ink}" stroke-width="3"/>')
for y in [43,118,193]:
    arrow(130,y,162,y)
    arrow(299,y,365,y)
arrow(594,118,653,118)
arrow(825,118,884,118)
label(480,85,'ホーム（~）',18,green)
label(809,196,'P2の共有先',21,blue)
save('06')

start('nanoで保存する手順',167)
row(14,[('nano','文字を入力'),('Ctrl + O','書き出す'),('Enter','名前を確定'),('Ctrl + X','エディタを閉じる')],[1,0,0,1])
label(500,141,'保存後に cat observation.env で内容を確認する。',23,green)
save('07')

start('標準入出力とエラー出力',240)
row(16,[('0  標準入力','端末や前の処理'),('grep ERROR','行を選ぶ'),('1  標準出力','| で tail へ渡せる')],[0,3,0])
arrow(500,107,500,162)
strip(171,'2  標準エラー出力','診断は通常端末へ。2> で別の保存先を選べる',2)
save('08')

start('共有グループの参加者を比べる',211)
strip(14,'P2の完成状態','主グループとは別に、共有用の補助グループを見る',3)
strip(77,'jdupracticewriter','主グループ ＋ practiceops に所属する',0)
strip(140,'jdupracticeviewer','主グループあり ／ practiceops には所属しない',2)
save('09')

start('基本のモードビットから該当する欄を選ぶ',247)
for x,title,ans,k in [(16,'所有者と同じ？','所有者　u',0),(365,'所有グループの一員？','グループ　g',1),(714,'どちらにも該当しない','その他　o',2)]:
    box(x,15,270,65,ink)
    label(x+135,56,title,23,'white',700,258)
    arrow(x+135,84,x+135,162)
    if k!=2:
        label(x+194,129,'はい',21,green)
        arrow(x+274,55,x+342,55)
        label(x+309,33,'いいえ',18,red)
    box(x,173,270,58,colors[k][0])
    label(x+135,211,ans,25,colors[k][1])
save('10')

start('新規ファイルのグループを比較する',212)
strip(15,'作成者は同じ','主グループ staff の aki が新しい文書を作る例',3)
strip(78,'通常の場所','所有者 aki　／　グループ staff（通常）',1)
strip(141,'setgid あり・親が team','所有者 aki　／　グループ team（親から継承）',0)
save('11')

start('プログラムとプロセスの関係',202)
row(14,[('パッケージ','配布する単位'),('プログラム','保存された命令'),('プロセス','実行中の実体')])
arrow(831,148,831,109)
label(475,159,'サービスとして管理する場合は、systemd が起動や停止を担う。',22)
save('12')

start('apt updateとinstallの対象',220)
row(16,[('リポジトリ','配布元'),('apt update','一覧を取得'),('インデックス','探せる状態')],[3,1,1])
row(117,[('配布元など','本体と依存先'),('apt install','取得して導入'),('手元のファイル','実行できる状態へ')],[3,0,0])
save('13')

start('ユニットからプロセスの照合へ',193)
row(16,[('ユニットファイル','User / ExecStart'),('systemd','起動・停止を管理'),('プロセス','PID / USER')],[1,3,0])
strip(122,'照合する','systemctl cat の User= と ps の USER を見比べる',0)
save('14')

start('通信の経路と管理の経路',212)
row(104,[('curl','HTTPの要求'),('待受ソケット','127.0.0.1:8181'),('Webプロセス','要求を処理')],[0,1,3])
arrow(838,46,838,95)
label(838,33,'systemd が起動',22,blue)
arrow(673,58,167,58)
label(425,40,'接続を通じてHTTP応答を返す',22,green)
save('15')

start('ssの表示を分解する',197)
for x,w,a,b,c,k in [(16,232,'LISTEN','State','接続を待つ',1),(260,470,'127.0.0.1:8181','Local Address:Port','Ubuntu内の8181番',0),(742,242,'pid=2451','Process','Main PIDと照合',2)]:
    box(x,14,w,65,ink)
    label(x+w/2,56,a,27,'white')
    arrow(x+w/2,83,x+w/2,114)
    label(x+w/2,143,b,21,colors[k][1])
    label(x+w/2,176,c,21)
save('16')

start('ホストとユーザーの二つの確認',206)
for y,s1,s2,s3,r in [(14,'接続元で照合','ホスト公開鍵','Ubuntuが提示',True),(107,'接続元で署名','ユーザー認証の署名','Ubuntuで照合',False)]:
    card(16,y,278,'CloudShell',s1,0)
    card(706,y,278,'Ubuntu',s3,1)
    label(500,y+36,s2,23)
    arrow(692 if r else 309,y+59,309 if r else 692,y+59)
save('17')

start('scpの転送方向',216)
for y,s,t,a,r in [(14,'notes.txt','~/notes.txt','アップロード',False),(115,'returned.txt','~/notes.txt','ダウンロード',True)]:
    card(16,y,300,'CloudShell',s,0)
    card(684,y,300,'jdu-ubuntu',t,1)
    label(500,y+34,a,23)
    arrow(668 if r else 331,y+59,331 if r else 668,y+59)
save('18')
