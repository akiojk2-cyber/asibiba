# あそびば 開発メモ（再開用）

2人対戦（iPadを中央に縦置き、上席は180°回転）のこども向けミニゲーム集。単一HTML・外部通信なし・PWAでオフライン動作。

## ファイル
- dev/asobiba_web.html : マスター（Artifact形式。doctype/head/bodyなし）。全16ゲーム+BGM
- dev/build_pwa.py     : マスター → pwa用index.html生成（CSP/manifest/SW登録を付与）、sw.jsのVERSION更新
- index.html / sw.js / manifest.webmanifest / icon-*.png : 公開物（GitHub Pages）

## 更新手順
1. dev/asobiba_web.html を編集
2. build_pwa.py を実行（例: python3 build_pwa.py asobiba-v7）→ pwa/index.html と pwa/sw.js を出力（スクリプト内のパスは作業環境に合わせて調整）
3. 出力の index.html / sw.js をリポジトリ直下へコピー → commit → push（Pages自動デプロイ）
4. sw.jsのVERSIONを必ず上げる（iPadは Wi-Fiで開いて閉じて再度開くと更新）
- 現在: v38（📲 アプリのQRコード表示 showShare/QR_SVG、24ゲーム）

## ゲーム（18）
オセロ / まるばつ / よんもくならべ / しんけいすいじゃく / どうぶつしょうぎ / しょうぎ（駒の動き表示・反則判定・千日手）/ はなふだ こいこい（役判定・SVG札）/ スピード（手札選択→場札タッチ）/ はやおし / つなひき / エアホッケー / ジャストタイム（10秒・7.77秒・ランダム）/ ピコピコ たいけつ / ほうせき さがし（紙コップ3〜5個・激ムズ）/ 10えん はじき / コイン ルーレット / カーけし ずもう（たたみ400mm・mm単位の剛体物理 SAT＋インパルス、たおし/おしだし/はんそく/はずれ2回、3本先取、車8種。CK/ckXxx）/ ころころ ドロップ（ぷよぷよ風。iPad縦を左右に2分割、左は180°回転。連鎖・おじゃま・相殺・3〜5色。PY/pyXxx）

## 設計メモ
- 画面は position:fixed; inset:0。fitBoards()+ResizeObserverでBOARD_AR比に盤面幅を調整（iPadのタッチずれ対策）
- 上席は .side.top{transform:rotate(180deg)}。モーダルは上下2つ。神経衰弱の盤面・コップ台は手番側へ180°回転（.turned）
- 保存は localStorage 'asobiba-bgm' のみ。外部通信・入力欄なし。CSPは build_pwa.py で付与
- BGMはWebAudio（BGM/note()/sfx()）
- 将棋: kBoardMoves, kDropOK（二歩・打ち歩詰め）, kHasLegal
- 10えんはじき: 左右分割（左は180°）。せかい 100×214・8だん（だんかん26）。ランダムゴールは5〜8だんめ
- エアホッケー: HK.cfg（shape/balls/blocks）。パッドは てん/せんぶん/たかっけい＋まるみで あたりはんてい（hkNear/hkBounce）
- 物理（10えんはじき）: hjFlick/hjStep。調整はnodeでシミュレーションして段差ごとに有効な強さ帯を確保
- テストはPlaywright(headless Chromium)。オフライン再読込（setOffline）を各版で確認

## 注意・既知
- スマホ（iPhone）は build_pwa.py の viewport スクリプトで「幅600px・高さ約1020〜1170px」の画面として表示される。レイアウト変更時はこのサイズでもはみ出さないこと（iPadは影響なし）
- Artifact形式のマスターを単体で開くにはdoctype+viewportのラッパーが必要
- ユーザー要望: 低学年にも分かるUI（ひらがな中心）、簡潔な修正指示
- 次の候補: QRコード、ポスター（別途Artifactで3案作成済み）、3年生向けにおとな向けゲームの分離

## 多言語（v34〜）
- 対応: ja / en / uk / zh / ko / es / pt。🌐ボタンで切替、localStorage 'asobiba-lang' に保存（初回は端末の言語）。
- しくみ: 日本語の文字列そのものをキーにして、画面のテキストノード（MutationObserver）と canvas の fillText/strokeText/measureText を置き換える。
  テンプレートの ${...} は {0}{1}… のパターンとして照合し、中身も再帰的に翻訳。
- ゲーム説明（HELP）と「あそびかた」は言語ごとに丸ごと（dev/i18n/help_*.js, howto.js）。
- 翻訳表: dev/i18n/t1〜t6.txt（id¦en¦uk¦zh¦ko¦es¦pt、idは keys3.json）。
  新しい文言を足したら extract.py でキーを抽出 → 表に追記 → build.py → integrate.py（マスターの /*I18N-START*/〜/*I18N-END*/ を差し替え）。
- 翻訳しない: 将棋の駒の漢字、花札の短冊の文字、ことば とりあい の牌（.kttile/.ktslot/.ktwords）。

## 更新の反映（v36〜）
- sw.js：ページ本体（navigate）はネット優先・オフライン時はキャッシュ。登録は updateViaCache:'none'、表示のたびに update()、新SWに切り替わったら1回だけ自動リロード。
- メニュー下の小さな「vNN」（.menuver）を公開のたびに書き換える（どの版が動いているか確認用）。

## セキュリティ方針（v37〜）
- 外部通信なし（CSP connect-src 'self'、外部URLの読み込みゼロ）。データ保存は localStorage の 'asobiba-bgm' と 'asobiba-lang' だけ（値は読み込み時に検証）。
- CSP（pwa/index.html）：default-src 'none'、script-src はインラインスクリプトの sha256 ハッシュだけ（build_pwa.py が自動計算）。'unsafe-inline' のスクリプトは使わない。
  → HTMLに onclick="..." を書かない。ボタンは data-call="関数名" ＋ CALLS ホワイトリストで呼ぶ。
- innerHTML に入れるのは、アプリ内の固定文字列・定数だけ（入力欄なし、URLパラメータ不使用）。翻訳は textNode の data に入れる（HTMLとして解釈しない）。
- ほかのサイトに iframe で埋め込まれたら非表示（クリックジャッキング対策）。referrer は送らない。
- sw.js は同じオリジンの GET だけ扱う。キャッシュするのは正常応答（basic, ok）だけ。


## QRコード（v38〜）
- URL固定なので QR を SVG で埋め込み（QR_SVG、オフラインでも表示）。メニューの「📲 アプリを おしえる」と、ゲーム中は ？ の説明画面の「📲 QR」から showShare()。
