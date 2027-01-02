# 草案の作図プログラム（構造力学シリーズ）

「構造設計ナビ」の構造力学シリーズの草案（25本・図401点）と、その後の草案を作ったプログラムです。
図を直すとき、同じ仕上がりで新しい草案を作るときに使います。

- 図（SVG・PNG）は、力学の計算結果から描いています。曲げモーメント図やたわみの形は手で描いていません。
- 書き出した図は `drafts/figures/<草案の名前>/`、Word は `drafts/草案_○○.docx` にあります。

## 準備

| 必要なもの | 使う所 |
|---|---|
| Python 3.11 以上、`pip install numpy sympy python-docx pillow playwright` | 全部 |
| Chromium（`playwright install chromium`） | 図の書き出し |
| Noto Sans JP の `NotoSansJP_400Regular.ttf` と `NotoSansJP_700Bold.ttf` | 図の文字。`~/.fonts` に置く（npm の `@expo-google-fonts/noto-sans-jp` に入っている） |
| LibreOffice（Writer と Math）と poppler | Word の仕上がりを画像で見るとき（`pages.sh`）だけ。Math（`libreoffice-math`）がないと、数式が空白になる |

フォントの場所は環境変数 `KF_FONTDIR`、Chromium の場所は `KF_CHROME` で変えられます。

## 使い方

例：単純梁の図を直すとき

```
cd drafts/kit/d/tanjun-bari
python3 figs.py                        # 図を fig/ に書き出し、文字の重なりなどを自動で検査する
python3 ../../sheet.py .               # 図の一覧 sheet_1.png … を作る（目で全部見る）
python3 check.py                       # 本文と図に出る数値を、別の求め方と照合する
python3 doc.py                         # Word を作る
bash ../../pages.sh .                  # Word の仕上がりを画像にする（任意）
cd ../.. && python3 finalize.py d/tanjun-bari ..   # 図を軽くし、Word と SVG を drafts/ に配る
```

`finalize.py` は、配る前に個人名などが入っていないかを調べます。調べる語は `ng_words.local.txt`（1行に1語）に書きます。このファイルは公開しない設定にしてあり、リポジトリには入りません。

全体の点検は `python3 allcheck.py`（図の数・図番号・置き忘れ）と `python3 linkcheck.py`（リンク先の記事があるか）です。

## 中身

| ファイル | 役目 |
|---|---|
| `kf.py` | 図を描く部品（梁・支点・荷重・寸法・Q図・M図・たわみ・骨組・数式など）と、書き出し・自動検査 |
| `kb.py` | 建物の図の部品（平面図・断面図・通り芯・レベル・身近な物など）。見本は `samples/kb_sheet.png` |
| `ks.py` | 鉄骨の図の部品（H形鋼・ボルト・溶接・柱脚・接合部など）。見本は `samples/ks_sheet.png` |
| `mech.py` | 力学の計算（梁と平面骨組。変位・反力・N・Q・M） |
| `tex.py` | 数式を、図用と Word 用に変換する |
| `kdoc.py` | Word の体裁（要点・囲み・例題・練習問題・FAQ・参考文献など）と自動検査 |
| `samples/figs.py` | 作図部品の見本帳 |
| `d/<草案の名前>/` | 草案ごとの図（`figs.py`）・数値の照合（`check.py`）・本文（`doc.py`） |
| `contact.py`・`showfig.py` | 図の一覧を1枚にまとめる・図1点のプログラムを表示する |
| `dump.py` | 草案の本文を文字で書き出す（読み合わせ用） |

## 図の約束

- 幅は 940px。1つの図で伝えることは1つ。下の帯に、結論を1文で書く。
- 色の意味：荷重＝橙、反力＝緑、Q＝青、M＝赤、N＝紫、たわみ＝橙の破線、部材＝紺、寸法＝灰青。
- 符号：N は引張が＋、M は下側引張が＋。Q図は＋を上に描く。**M図は引張側に描く**。
- M図・Q図・たわみ・影響線・応力度の分布は、必ず計算値から点を作って描く。
- 大きさを比べる図は、縮尺をそろえる。そろえないときは、図の中に断り書きを入れる。
- 図の名前は「接頭辞＋2桁＋_＋英小文字」。番号は本文に出てくる順。

## 文章の約束

- 1文は60字くらいまで。「結論 → 身近なたとえ → 図 → 式 → 数値例」の順に書く。
- 記号と専門用語は、初めて出た所で意味と単位を書く。計算の途中の行を飛ばさない。
- 規準・告示・製品の数値は、原文で確かめたものだけを書く。確かめられないものは「採用する規準で確認」とする。

## 間違えやすかった所（次に作るときの注意）

- 成り立つ条件を書かない言い切り。例：「せん断応力度はどの断面でも中立軸で最大」（幅が変わる断面では違う）、「分布荷重を1本に置き換えても反力は同じ」（静定のときだけ）。要点・図の帯・FAQ・まとめも一緒に直す。
- 途中で丸めた値から計算を続け、最後の桁がずれる。必要な量を小さい側に丸めない。
- 片持ち梁を、両端で支えた形にたわませてしまう。
- 荷重が断面の中心からずれている図を、梁の長さ方向のずれで描いてしまう。
- 連続梁の 9wL²/128 は「端から 3L/8 の最大値」。スパン中央は wL²/16。
- アーチの「支点を外へ押す力」と「支点が内へ押し返す力」を混同する。
- 固定端の斜線と、分布荷重の端の矢印が重なる。荷重を 10px 内側から描き始める。

## 草案の一覧

| フォルダ | 草案 | 図の接頭辞 |
|---|---|---|
| kouzou-rikigaku | 構造力学とは | rkg |
| shiten-setten | 支点と節点 | sts |
| model-ka | 構造物のモデル化 | mdl |
| bunpu-kajuu | 分布荷重と置き換え | bkj |
| tanjun-bari | 単純梁 | tb |
| haridashi-gerber | 張り出し梁とゲルバー梁 | hdg |
| seitei-rahmen | 静定ラーメン | srm |
| eikyousen | 影響線 | eik |
| danmen-niji-hankei | 断面二次半径 | dnh |
| sendan-ouryokudo | せん断応力度 | sot |
| kumiawase-ouryokudo | 組合せ応力度と断面の核 | kao |
| mohr-ouryokuen | モールの応力円 | moe |
| nejiri | ねじり | njr |
| mohr-teiri | モールの定理 | moj |
| kasou-shigoto | 仮想仕事法 | ksg |
| ryoutan-kotei-bari | 両端固定梁 | rkb |
| fuseitei-tokikata | 不静定構造の解き方 | fst |
| kotei-moment-hou | 固定モーメント法 | kmh |
| ondo-ouryoku | 温度応力 | ond |
| suihei-gousei | 水平剛性と力の分担 | sgs |
| zensosei-moment | 全塑性モーメント | zsm |
| houkai-kajuu | 崩壊荷重 | hkj |
| arch-cable | アーチとケーブル構造 | arc |
| shoene-kouzou | 省エネ化と構造 | sek |
| hekiryou-2025 | 2025年改正の壁量計算と柱の小径 | hkr |
| danmen-koushiki | 断面性能の公式一覧 | dmk |
| gousei | 剛性 | gse |
| hizumi | ひずみ | hzm |
| hosonagahi | 細長比 | hsn |
| jikuryoku | 軸力 | jkr |
| katamochi-koushiki | 片持ち梁の公式 | ktk |
| kn-kansan | kNとkgの換算 | knk |
| kouzou-keishiki | 構造形式 | kzk |
| mage-moment | 曲げモーメント | mgm |
| mage-ouryokudo | 曲げ応力度 | mgo |
| mitsudo-hijuu | 密度と比重 | mth |
| mpa-kansan | MPaとN／mm2の換算 | mpk |
| sendan-ryoku | せん断力 | sdr |
| shukushaku | 縮尺の計算 | sks |
| tani-juuryou | 単位体積重量 | tjr |
| truss-shurui | トラスの種類 | trc |
| young-keisu | ヤング係数 | yng |
| gl-fl-sl | GL・FL・SLの違い | gfl |
| hari-shurui | 梁の種類 | hrs |
| hashira-shurui | 柱の種類 | hsr |
| kouzouzu | 構造図 | kzz |
| toorishin | 通り芯 | trs |
| bane-teisuu | ばね定数 | bnt |
| chikara-tsuriai | 力のつり合い | cta |
| enchoku-suichoku | 鉛直と垂直の違い | ens |
| harima-ketayuki | 梁間方向と桁行方向 | hrk |
| koubai | 勾配の計算 | kbi |
| kyoyo-kouzai | 鋼材の許容応力度と基準強度 | kkz |
| ss400 | SS400 | ssy |
| henshinritsu | 偏心率 | hsk |
| kajuu-shurui | 荷重の種類 | kjs |
| kouzou-kigou | 構造計算の記号 | kzg |
| anchor-bolt | アンカーボルト | acb |
| chuukyaku-shurui | 柱脚の種類 | cks |
| bolt-haichi | 高力ボルトの孔径とピッチ | blh |
| bolt-sekou | 高力ボルトの締付け | bls |
| bolt-shurui | 高力ボルトの種類 | blt |
| kaisaki | 完全溶込み溶接と開先 | ksk |
| suminiku-yousetsu | 隅肉溶接 | smy |
| kouzai-juuryou | 鋼材の重量計算 | kjk |
| tekkin-danmenseki | 鉄筋の断面積一覧 | tdm |
| diaphragm | ダイアフラム | dfr |
| gusset | ガセットプレート | gsp |
| doubuchi | 胴縁 | dbc |
| setsugou-shurui | 剛接合とピン接合 | stg |
| hippari-zai | 引張材の設計 | hpz |
| brace-shurui | 鉄骨ブレースの種類 | brs |
| yousetsu-shurui | 溶接の種類 | yst |
| tekkotsu-tsugite | 鉄骨の継手と仕口 | tkt |
| tekkotsu-buzai | 鉄骨の部材名称 | tkb |
| mukuri | むくり | mkr |
| keiryou-juuryou | 軽量鉄骨と重量鉄骨の違い | kjt |
| h-taikajuu | H鋼の耐荷重の計算 | hth |

計算例の数値は説明用です。実際の設計には、採用する規準と最新の資料を使ってください。
