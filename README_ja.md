<p align="left">
    <a href="README.md">
        中文
    </a>
    <span> • </span>
    <a href="README_en.md">
        English
    </a>
    <span> • </span>
    <span>
        <b>日本語</b>
    </span>
</p>

<p align="center">
  <a href="https://github.com/AISYLE5/Umi-OCR">
    <img width="200" height="128" src="https://tupian.li/images/2022/10/27/icon---256.png" alt="Umi-OCR">
  </a>
</p>

<h1 align="center">Umi-OCR · PP-OCRv6 文字認識ツール</h1>

<p align="center">
  <a href="https://github.com/AISYLE5/Umi-OCR/releases">
    <img src="https://img.shields.io/badge/PP--OCRv6-Windows_%7C_Linux-blue?style=flat-square" alt="PP-OCRv6 Windows / Linux">
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/github/license/AISYLE5/Umi-OCR?style=flat-square" alt="LICENSE">
  </a>

  <a href="https://hosted.weblate.org/engage/umi-ocr/">
    <img src="https://hosted.weblate.org/widget/umi-ocr/svg-badge.svg" alt="翻訳状況">
  </a>
</p>

<div align="center">
  <h3>
    <a href="#目次">
      使い方
    </a>
    <span> • </span>
    <a href="#リリースのダウンロード">
      ダウンロード
    </a>
    <span> • </span>
    <a href="CHANGE_LOG.md">
      更新履歴
    </a>
    <span> • </span>
    <a href="docs/models.md">
      モデルと GPU（中国語）
    </a>
    <span> • </span>
    <a href="https://github.com/AISYLE5/Umi-OCR/issues">問題を報告</a>
  </h3>
</div>
<br>

<div align="center">
  <strong>無料・オープンソース・バッチ処理対応のオフライン OCR ソフトウェア</strong><br>
  <sub>Windows x64 · CPU / DirectML GPU　|　Linux x86_64 · CPU / WebGPU</sub>
</div>

このプロジェクトは [Umi-OCR v2.1.5](https://github.com/hiroi-sora/Umi-OCR) をベースに開発され、ONNX Runtime を使用して PP-OCRv6 をローカルで実行します。**現在のバージョンは v3.1.0 です。**

- スクリーンショット、画像のバッチ処理、スキャンした文書で共通の認識設定を使用し、コマンドラインや HTTP インターフェースから呼び出すこともできます。
- 検出と認識にはそれぞれ Tiny、Small、Medium の 3 段階があり、自由に組み合わせられます。モデルはインストール後、オフラインで使用できます。
- 既定では CPU を使用し、GPU による高速化も選択できます。スクリーンショットの通知には、今回使用したデバイスと処理時間が表示されます。

<p align="center"><img src="https://tupian.li/images/2023/11/19/65599097ab5f4.png" alt="1-タイトル-1.png" style="width: 80%;"></p>

![1-タイトル-2.png](https://tupian.li/images/2023/11/19/6559909fdeeba.png)

## 目次

- [リリースのダウンロード](#リリースのダウンロード) · [Windows](docs/Windows.md) · [Linux](docs/Linux.md)
- [使い方](#使い方)
- [モデルのインストール・アンインストールと GPU 設定](docs/models.md)
- [スクリーンショット OCR](#スクリーンショット-ocr)
  - [レイアウト解析](#テキスト後処理) - さまざまなレイアウトを解析し、正しい順序でテキストを出力します
- [バッチ OCR](#バッチ-ocr)
  - [無視領域](#無視領域) - スクリーンショットの透かし部分のテキストを除外します
- [QR コード](#qr-コード) コードの読み取りや QR コード画像の生成に対応
- [ドキュメント OCR](#ドキュメント-ocr) PDF スキャンからテキストを抽出したり、検索可能な二層 PDF に変換したりできます
- [グローバル設定](#グローバル設定)
- [コマンドライン呼び出し](docs/README_CLI.md)
- [HTTP インターフェース](docs/http/README.md)
- [プロジェクトのビルド（Windows / Linux）](#プロジェクトのビルド)

## リリースのダウンロード

| プラットフォーム | v3.1.0 ポータブル版 | インストールと実行 |
| --- | --- | --- |
| Windows x64 | [ZIP をダウンロード](https://github.com/AISYLE5/Umi-OCR/releases/download/v3.1.0/Umi-OCR_v3.1.0_win_x64.zip) | [Windows ガイド](docs/Windows.md) |
| Linux x86_64 | [tar.gz をダウンロード](https://github.com/AISYLE5/Umi-OCR/releases/download/v3.1.0/Umi-OCR_v3.1.0_linux_x64.tar.gz) | [Linux ガイド](docs/Linux.md) |

どちらのポータブル版にも実行環境と OCR エンジンが含まれており、モデルは必要に応じてダウンロードされます。GitHub の Source code アーカイブにはソースコードのみが含まれます。開発者は[プロジェクトのビルド](#プロジェクトのビルド)を参照してください。

## 使い方

1. ポータブル版を書き込み可能な新しいディレクトリにすべて展開します。Windows では `Umi-OCR.exe` を、Linux ではルートディレクトリの `./Umi-OCR.sh` を実行します。
2. 初回起動時に、セットアップウィンドウで PP-OCRv6 の検出モデルと認識モデルをそれぞれ選択し、「ダウンロードして有効化」をクリックします。「後で」を選び、「グローバル設定 → テキスト認識」から後でインストールすることもできます。
3. 「スクリーンショット OCR」を開いて文字認識を行います。Wayland では、システムのスクリーンショット画面で範囲を選択して確定します。
4. 既定では CPU を使用します。GPU による高速化が必要な場合は、「グローバル設定 → テキスト認識 → 推論デバイス」で [Windows DirectML](docs/Windows.md#directml-推理) または [Linux WebGPU](docs/Linux.md#webgpu-推理) を設定します。

詳しくは[モデルサイズ](docs/models.md#选择模型)、[デバイスのフォールバック](docs/models.md#推理设备)をご覧ください。

## インターフェース言語

Umi-OCR は、インターフェースの多言語に対応しています。ソフトウェアを初めて開くと、お使いのコンピューターのシステム設定に従って言語が自動的に切り替わります。

言語を手動で切り替えたい場合は、下の図を参照してください。`グローバル設定` → `言語 / Language`。

<p align="center"><img src="https://tupian.li/images/2023/11/19/65599c3f9e600.png" alt="1-タイトル-1.png" style="width: 80%;"></p>

## タブインターフェース

Umi-OCR v2 は、柔軟で使いやすい**タブインターフェース**で構成されています。好みに応じて、必要なタブインターフェースを開くことができます。

タブバーの左上隅から**ウィンドウを常に最前面に表示**するかを切り替えられます。右上隅からは**タブをロック**でき、普段の使用で誤ってタブを閉じるのを防げます。

### スクリーンショット OCR

<p align="center"><img src="https://tupian.li/images/2023/11/19/65599097aba8e.png" alt="2-スクリーンショット-1.png" style="width: 80%;"></p>

**スクリーンショット OCR**：このページを開くと、ショートカットキーでスクリーンショットを呼び出し、画像内のテキストを認識できます。
- 左側の画像プレビュー欄では、マウスで選択してそのままコピーできます。
- 右側の認識履歴欄では、テキストを編集したり、複数の履歴を選択してコピーしたりできます。
- 他の場所でコピーした画像を Umi-OCR に貼り付けて認識することもできます。
- 上流のディスカッション：[数式認識](https://github.com/hiroi-sora/Umi-OCR/issues/254)

#### テキスト後処理

<p align="center"><img src="https://tupian.li/images/2023/11/19/6559909f3e378.png" alt="2-スクリーンショット-2.png" style="width: 80%;"></p>

**OCR テキスト後処理 - レイアウト解析**について：OCR 結果のレイアウトと順序を整理し、テキストをより読みやすく扱いやすくします。プリセット：
- `複数カラム - 自然な段落で改行`：ほとんどの場面に適しています。複数カラムのレイアウトを自動的に認識し、自然な段落の規則に従って改行します。
- `複数カラム - 常に改行`：各文を改行します。
- `複数カラム - 改行なし`：すべての文を強制的に同じ行に結合します。
- `単一カラム - 自然な段落で改行`／`常に改行`／`改行なし`：上記と同様ですが、複数カラムのレイアウトを区別しません。
- `単一カラム - インデントを保持`：コードのスクリーンショットを解析するのに適しており、行頭のインデントと行中の空白を保持します。
- `処理なし`：OCR エンジンの生の出力で、既定では各文が改行されます。

上記のプリセットはどれも、横書きと縦書き（右から左）のレイアウトを自動的に処理できます。（縦書きテキストには OCR エンジン自体の対応も必要です。）

---

### バッチ OCR

<p align="center"><img src="https://tupian.li/images/2023/11/19/655990a2511e0.png" alt="3-バッチ-1.png" style="width: 80%;"></p>

**バッチ OCR**：このページでは、ローカルの画像をまとめてインポートして認識できます。
- 対応形式：`jpg, jpe, jpeg, jfif, png, webp, bmp, tif, tiff`。
- 認識結果の保存形式：`txt, jsonl, md, csv(Excel)`。
- スクリーンショット OCR と同様に、`テキスト後処理` で OCR テキストのレイアウトと順序を整理できます。
- 枚数の上限はなく、一度に数百枚の画像をインポートして処理できます。
- タスク完了後に自動でシャットダウン／スタンバイできます。
- 画素数の極めて大きい長い画像や大きな画像を認識する場合は、**ページの設定 → テキスト認識 → 画像の辺長を制限 →【値を大きくする】**を調整してください。
- 特別な機能として `無視領域` があります。

#### 無視領域

<p align="center"><img src="https://tupian.li/images/2023/11/19/6559911d28be7.png" alt="3-バッチ-2.png" style="width: 80%;"></p>

**OCR テキスト後処理 - 無視領域**について：バッチ OCR の特別な機能で、画像内の不要なテキストを除外するために使います。
- バッチ OCR ページの右側の設定欄から、無視領域エディターを開けます。
- 上の例のように、画像の上部や右下角に複数の透かし／ロゴがあります。そのような画像をまとめて認識すると、透かしが認識結果に干渉します。
- 右ボタンを押したまま、複数の矩形を描きます。これらの領域内のテキストはタスク中に無視されます。
- 矩形は、透かしがあり得るすべての位置を完全に囲むように、できるだけ大きめに描いてください。
- 注意：無視領域の枠内に完全に収まっているテキストブロック（個々の文字ではなく）のみが無視されます。下の図では、黄色い枠の付いた濃色の矩形が無視領域です。`key_mouse` だけが無視され、`pubsub_connector.py` と `pubsub_service.py` の 2 つのテキストブロックは残ります。
<p align="center"><img src="https://tupian.li/images/2024/05/30/66587bf03ae15.png" alt="無視領域の範囲の例.png" style="width: 80%;"></p>

---

### ドキュメント OCR

<p align="center"><img src="https://github.com/hiroi-sora/Umi-OCR/assets/56373419/fc2266ee-b9b7-4079-8b10-6610e6da6cf5" alt="" style="width: 80%;"></p>

**ドキュメント OCR**：
- 対応形式：`pdf, xps, epub, mobi, fb2, cbz`。
- スキャンした文書に OCR を実行するか、元のテキストを抽出します。**テキスト検索可能な二層 PDF** として出力できます。
- **無視領域**を設定でき、ヘッダーやフッターのテキストを除外するのに使えます。
- タスク完了後に**自動でシャットダウン／スリープ**するよう設定できます。

---

### QR コード

<p align="center"><img src="https://tupian.li/images/2023/11/19/655991268d6b1.png" alt="4-QRコード-1.png" style="width: 80%;"></p>

**コードの読み取り**：
- スクリーンショットを撮る、貼り付ける、ローカル画像をドラッグする、のいずれかで、画像内の QR コードやバーコードを読み取ります。
- 1 枚の画像に複数のコードがある場合にも対応します。
- 次の 19 種類のプロトコルに対応します：

`Aztec`,`Codabar`,`Code128`,`Code39`,`Code93`,`DataBar`,`DataBarExpanded`,`DataMatrix`,`EAN13`,`EAN8`,`ITF`,`LinearCodes`,`MatrixCodes`,`MaxiCode`,`MicroQRCode`,`PDF417`,`QRCode`,`UPCA`,`UPCE`

<p align="center"><img src="https://tupian.li/images/2023/11/19/6559911cda737.png" alt="4-QRコード-2.png" style="width: 80%;"></p>

**コードの生成**：
- テキストを入力して QR コード画像を生成します。
- 19 種類のプロトコルと、**誤り訂正レベル**などのパラメーターに対応します。

---

### グローバル設定

<p align="center"><img src="https://tupian.li/images/2023/11/19/655991252e780.png" alt="5-グローバル設定-1.png" style="width: 80%;"></p>

**グローバル設定**：ソフトウェア全体のパラメーターをここで調整できます。主な機能は次のとおりです：
- ショートカットの追加や起動時の自動起動をワンクリックで設定。
- インターフェースの**言語**を変更。Umi は繁体字中国語、英語、日本語などに対応しています。
- インターフェースの**テーマ**を切り替え。Umi には複数のライト／ダークテーマがあります。
- インターフェースの**文字サイズ**と**フォント**を調整。
- 「テキスト認識」で PP-OCRv6 モデルと推論デバイスを管理。下のインターフェース描画設定は、インターフェースの表示にのみ影響します。
- **レンダラー**：ソフトウェアのインターフェースは、既定で GPU アクセラレーションによる描画に対応しています。お使いのマシンで画面のちらつきや UI のずれが発生する場合は、`インターフェースと外観` → `レンダラー` を調整し、別の描画方式に切り替えるか、ハードウェアアクセラレーションをオフにしてみてください。

## API の使用

- [コマンドラインマニュアル](docs/README_CLI.md)
- [HTTP API マニュアル](docs/http/README.md)

---

## プロジェクト構造について

### 各リポジトリ：

- [本フォークのリポジトリ](https://github.com/AISYLE5/Umi-OCR)
- [上流リポジトリ](https://github.com/hiroi-sora/Umi-OCR)
- [プラグインリポジトリ](https://github.com/hiroi-sora/Umi-OCR_plugins)
- [Windows ランタイムライブラリ](https://github.com/hiroi-sora/Umi-OCR_runtime_windows)
- [Linux ランタイムライブラリ](https://github.com/hiroi-sora/Umi-OCR_runtime_linux)

### プロジェクト構成：

`**` の接尾辞は、本リポジトリに含まれる内容を示します。

```
Umi-OCR
├─ Umi-OCR.exe（Windows）
├─ dev-tools/linux/Umi-OCR.sh **（Linux のソース入口。パッケージ後はポータブル版のルートに配置）
└─ UmiOCR-data
   ├─ main.py **
   ├─ about.json **
   ├─ qt_res **
   │  └─ プロジェクトの Qt リソース（アイコンと QML ソースを含む）
   ├─ py_src **
   │  └─ プロジェクトの Python ソース
   ├─ plugins
   │  └─ PP_OCRv6 **（エンジンの実行ライブラリとモデルファイルは別途取得）
   └─ i18n **
      └─ 翻訳ファイル
```

Windows と Linux はどちらも ONNX Runtime を使用して、ローカルで文字認識を行います。

Windows 実行環境のフレームワーク：

- [PyStand](https://github.com/skywind3000/PyStand) のカスタマイズ版

## プロジェクトのビルド

- **Windows x64** — [ソースからビルド（中国語）](docs/Windows.md#从源码构建)。`-AllModels` を指定すると、ビルド時に 6 つのモデルをすべてプリインストールできます。指定しない場合は、初回使用時に設定ページから必要に応じてインストールします。
- **Linux x86_64** — [ソースから実行（中国語）](docs/Linux.md#从源码运行)。ポータブル版のビルドにはモデルが含まれず、初回起動時に必要に応じてインストールします。

---

## ソフトウェアのローカライゼーション：

本プロジェクトでは、UI のローカライズを Weblate プラットフォームで共同作業しています。翻訳にご協力いただける方を歓迎します。[Weblate: Umi-OCR](https://hosted.weblate.org/engage/umi-ocr/) にアクセスし、既存の言語の校正・補完や、新しい言語の追加をオンラインで行えます。

Umi-OCR のローカライズにご協力いただいた翻訳者の皆様を紹介します：

| 翻訳者                                                                               | 対応言語                  |
| ------------------------------------------------------------------------------------ | ------------------------- |
| [bob](https://hosted.weblate.org/user/q021)                                          | English, 繁體中文, 日本語 |
| [Qingzheng Gao](https://github.com/QZGao)                                            | English, 繁體中文         |
| [Weng, Chia-Ling](https://hosted.weblate.org/user/ChiaLingWeng)                      | English, 繁體中文         |
| [linzow](https://hosted.weblate.org/user/linzow)                                     | English, 繁體中文         |
| [Marcos i](https://hosted.weblate.org/user/ultramarkorj9)                            | English, Português        |
| [Eric Guo](https://hosted.weblate.org/user/qwedc001)                                 | English                   |
| [steven0081](https://hosted.weblate.org/user/steven0081)                             | English                   |
| [Brandon Cagle](https://hosted.weblate.org/user/random4t4x14)                        | English                   |
| [plum7x](https://hosted.weblate.org/user/plum7x)                                     | 繁體中文                  |
| [hugoalh](https://hosted.weblate.org/user/hugoalh)                                   | 繁體中文                  |
| [Anarkiisto](https://hosted.weblate.org/user/Anarkiisto)                             | 繁體中文                  |
| [ドコモ光](https://hosted.weblate.org/user/umren190402)                              | 日本語                    |
| [杨鹏](https://hosted.weblate.org/user/ypf)                                          | Português                 |
| [Вячеслав Анатольевич Малышев](https://hosted.weblate.org/user/1969)                 | Русский                   |
| [Muhammadyusuf Kurbonov](https://hosted.weblate.org/user/muhammadyusuf.kurbonov2002) | Русский                   |
| [தமிழ்நேரம்](https://hosted.weblate.org/user/TamilNeram/)                                | தமிழ்                       |

情報に誤りや記載漏れがありましたら、[こちらのディスカッション](https://github.com/hiroi-sora/Umi-OCR/discussions/449) までご連絡ください。

---

## [更新履歴](CHANGE_LOG.md)

## 開発計画

以下のリストには、上流プロジェクトのこれまでの作業と計画が含まれています。本フォークのリリース範囲については[更新履歴](CHANGE_LOG.md)をご覧ください。

<details>
<summary>完了した作業</summary>

- タブページのフレームワーク。
- OCR API コントローラー。
- OCR タスクコントローラー。
- テーママネージャー（ライト／ダークテーマの切り替えに対応）。
- **バッチ OCR** を実装。
- **スクリーンショット OCR** を実装。
- ショートカットキーの仕組み。
- システムトレイメニュー。
- テキストブロックの後処理（レイアウト最適化）。
- エンジンのメモリ解放。
- PP-OCRv6 モデル管理、Windows DirectML および Linux WebGPU による高速化。
- ソフトウェアインターフェースの多言語対応。
- コマンドラインモード。
- Windows 7 互換。
- Excel（csv）出力形式。
- `Esc` でスクリーンショット操作を中断。
- 外部テーマファイル。
- フォントの切り替え。
- ローディングアニメーション。
- 無視領域。
- QR コードの認識。
- バッチ認識ページの画像プレビューウィンドウ。
- PDF 認識。
- ローカルの画像ビューアーで画像を開く。 [#335](https://github.com/hiroi-sora/Umi-OCR/issues/335)
- 前回のスクリーンショットを繰り返す。 [#357](https://github.com/hiroi-sora/Umi-OCR/issues/357)
- バグ修正：Windows 7 でのドキュメント OCR の互換性問題。
- HTTP／コマンドラインインターフェースに QR コードの認識／生成機能を追加。 (#423)
- QR コード API のドキュメント。
- Linux プラットフォームへの移植。
- HTTP ドキュメント OCR インターフェース。

</details>

<!-- ##### 進行中の作業 -->

##### 長期計画

<details>
<summary>展開</summary>

これらは想定上の機能であり、開発初期にインターフェースが用意され、長期的にゆっくりと実装されていく予定です。

ただし開発の途中で実際の状況により、機能設計の変更や機能の追加・中止が行われる場合があります。

- [ ] 基盤のプラグイン機構をリファクタリングする。
- [ ] オンライン OCR API プラグイン。
- [ ] 独立した数式認識プラグイン。
- [ ] 「数式」タブページ：独立した数式認識／LaTeX レンダリングを提供。
- [ ] アップデート確認の仕組み。
- [ ] レイアウト解析以外のテキスト後処理モジュール（数字の保持、半角・全角文字の変換、テキストの誤り訂正など）。
- [ ] 主要なインターフェース関数にイベントトリガー方式を追加。

- 画像翻訳
- オフライン翻訳。
- 固定領域の認識。
- 表形式の画像を認識し、Excel として出力。
- 履歴システム。
- MacOS / Ubuntu などのプラットフォームに対応。

</details>
