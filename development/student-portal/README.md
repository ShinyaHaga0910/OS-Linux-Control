# OS・Linuxの教科書と採点サイト

## 学生の使い方

1. [公開教科書の入口](https://shinyahaga0910.github.io/OS-Linux-Control/)から言語を選ぶ。初期表示は日本語。ウズベク語は [uz.html](https://shinyahaga0910.github.io/OS-Linux-Control/uz.html)、ロシア語は [ru.html](https://shinyahaga0910.github.io/OS-Linux-Control/ru.html)。各章・課題のURLをそのまま共有できる。翻訳は初稿で、日本語の改訂内容と差がある。
2. 初回はLabを準備する。課題のリンクから別の採点サイトを開く。URLがまだ表示されない場合は教員から案内されたサイトを使う。成績やログイン情報は教科書には渡さない。
3. 採点サイトに大学のGoogleアカウントでログインする。最初の1回は、自分のCloudShellで `jdu-my-progress` を実行して本人用ページを開き、表示された使い切りコードだけを入力する。URLやコードは共有しない。Labの登録メールとGoogleの確認済みアドレスが一致する必要がある。
4. 採点時は別タブのCloudShellで `jdu-my-progress --grade` を起動する。タブを開いたまま採点サイトで課題を選び「採点する」を押す。待機は最大60分。Ctrl+Cで止められる。受付が切れたら再度起動する。従来の手動の `jdu-check` も使える。

## Web Infrastructureと共通のレイアウト

[Web InfrastructureのPages版](https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/tree/9245d696911ccd2475b2815babb8ce84d5c07448/development/student-portal) の `build.ps1 -ForGitHubPages` に目次と本文のHTML構造を合わせた。`portal.css` と [教材サイト](https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/tree/9245d696911ccd2475b2815babb8ce84d5c07448/course/textbook/site) の `reading.css`、Mona Sansとライセンスを同じ版からコピーした。デザインを更新する際は両方のCSSとHTML構造を照合し、採点URLや教材は科目ごとに管理する。

学習順は `sequence.json`、表示名は `navigation.json` で管理する。各言語で目次、初回環境構築、教科書、練習問題、ミッション、共通手順、資料、採点案内の静的HTMLを生成する。言語を切り替えても同じ教材を開く。従来の `#ja/07` などのリンクは入口の `legacy.js` が新しいURLに転送する。採点用URLが未設定のときは採点案内を表示する。

## 配信と更新

Python 3.11以降、lxml、Pandoc 3を使用する。ブラウザ試験にはPlaywrightとChromiumを使う。

```bash
cd development/student-portal
python3 build.py
python3 test_browser.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

ブラウザで http://127.0.0.1:8000/ を開く。ブラウザの実行ファイルを指定する場合は環境変数 `CHROMIUM` を使う。テストは外部通信をモックに置き換える。Googleや本物の学生環境には接続しない。

GitHub Pagesの公開元は `gh-pages` の `/ (root)`。配布するのはこのディレクトリの `dist` の中身だけ。原稿更新後は下記スクリプトを使用する。既存の公開ブランチに通常のコミットを追加し、mainは変更しない。先にブランチと差分を確認する。

```bash
bash publish.sh
```

採点サイトを開通した後は、教員が公開を許可したCloudFormation出力の `BaseUrl` を環境変数 `PORTAL_API` に指定して配信する。設定済みのURLは次回も保持する。外す場合は `PORTAL_API="" bash publish.sh`。APIのルートURLだけが公開設定に入る。認証情報、コード、学生用URLは指定しない。

## 採点サイトの有効化

Web Infrastructureの授業用Google Cloudプロジェクトを同一の授業サービスとして利用する場合も、OS・Linux採点用にWebクライアントを分ける。これにより科目ごとにIDトークンの宛先を識別できる。テスト環境と本番環境は別プロジェクトで扱う。Web Infrastructureのクライアントや登録済みリダイレクトURIは編集しない。

1. 教員の既存スタックで `BaseUrl` を確認する。Google Auth PlatformのClientsにOS・Linux用のウェブアプリケーションを追加し、承認済みのJavaScript生成元に採点用のHTTPSオリジンだけを登録する。末尾のスラッシュや `/checks` は付けない。GitHub Pagesの登録は不要。
2. 教員用スタック更新時に、[進捗サーバーのテンプレート](../../2026/lab/teacher/cloudformation/progress-server.json)で `PortalGoogleClientId` をOS・Linuxの公開クライアントIDに設定する。ほかのパラメーターは以前の値を使う。テーブルを置き換える変更がないことを確認する。シークレットは不要。空文字が既定で、新しいルートは無効。無効化は同じパラメーターを空に戻す。既存の提出履歴は残る。
3. 更新したLabのCloudShellに新しい `jdu-my-progress` を配布する。旧版を使う学生は従来どおり手動で提出できる。新機能は教員側と学生側の両方の更新後に試す。
4. `BaseUrl` の末尾に `/checks?lang=ja&task=P2` を付け、別々のテスト学生、非JDUアカウント、連携失敗、期限切れ、P6とM6の両側、教師一覧への反映を実機で確認してから案内する。Googleアカウントのログイン状態と各科目のアプリ内セッションは別である。

## Web Infrastructureとの違い

公開教材と採点サイトの分離、本人のLabとの連携、ブラウザでの採点開始と結果表示を共通にした。OS・Linuxは既存の教員側API GatewayとLambdaを再利用する。GET /checks はログイン画面のみ。採点APIはGoogleの署名・発行元・宛先・期限をAPI Gatewayで検証し、Lambdaで大学の所属ドメイン、確認済みメール、GoogleのsubとLabの紐付けを確認する。教員用の管理キーやダッシュボードは別系統のままである。

Web Infrastructureの学生用Lambdaとは異なり、ここでは学生が明示的に起動したCloudShellが10秒間隔で依頼を取得する。1台につき1件。受付期限は60秒、取得後の期限は210秒。対象はP0〜P6とM1〜M7だけで、任意のコマンドは受け付けない。Ubuntuで既存の判定を実行し、P6とM6はCloudShell側の4項目も確認する。各側の最新結果は従来の提出経路で個別に保存される。通信障害で片側だけ更新された場合は両側を再確認する。学生の管理下で動く従来の採点方式の信頼範囲は変わらない。

採点画面を編集したら `2026/lab/teacher/tools/build-template.py` を実行し、LabのSHA256SUMSを同期する。CloudFormationのサイズ上限はビルド時にも検査する。
