# MarkItDown Drop

**ファイルをドロップして、Markdownに。**

Microsoft [MarkItDown](https://github.com/microsoft/markitdown) を日本語のデスクトップ画面から使える、Python製のシンプルなGUIです。Windowsを主な対象にしています。Microsoft公式のアプリではありません。

> **独立した非公式GUIです。** MarkItDownの公開CLIを利用していますが、このアプリ自体がMicrosoftまたはMarkItDownの開発者から公認・認定・承認を受けたものではありません。

質問・不具合報告・改善アイデアなど、何かありましたらお気軽に [Issues](https://github.com/TamaruNorio/markitdown-drop/issues) へお寄せください！

![MarkItDown Drop](docs/screenshot.png)

## 公式との関係・利用方法とライセンス

### どのようにMarkItDownを利用しているか

[公式READMEのインストール手順](https://github.com/microsoft/markitdown#installation)では `pip install 'markitdown[all]'` が、[CLIの利用例](https://github.com/microsoft/markitdown#command-line)では次の形式が案内されています。

```text
markitdown input.pdf -o output.md
```

本アプリは、この公開CLIをPythonの別プロセスから呼び出します。実際の呼び出しは `python -m markitdown 入力ファイル -o 出力ファイル` です。モジュール起動の入口は公式ソースの [`markitdown/__main__.py`](https://github.com/microsoft/markitdown/blob/main/packages/markitdown/src/markitdown/__main__.py)にあります。MarkItDown本体を改変した独自版は同梱せず、利用するPython環境へpipでインストールします。

日本語GUI、一括処理、停止、連番保存は本プロジェクトが追加した機能です。PDF画像のPNG保存とMarkdownへの画像リンク追加は **pypdf・pypdfium2を使った本プロジェクト独自の処理**であり、MarkItDown公式の画像保存機能として案内するものではありません。

### ライセンスによる利用許諾と、公認・承認の違い

MarkItDownはMicrosoftが[MITライセンス](https://github.com/microsoft/markitdown/blob/main/LICENSE)で公開しています。同ライセンスは、ソフトウェアのコピーまたは重要な部分に著作権表示と許諾文を保持することを条件として、使用・改変・再配布などを認めています。無保証で提供されることも規定されています。

本プロジェクトは、このライセンスの下で公開されているMarkItDownを利用します。**ライセンス上の利用許諾は、このGUIに対するMicrosoftの審査・公認・品質保証を意味しません。** Microsoft公式の製品・サポート窓口として提供するものではありません。

本プロジェクトのコードにも[MITライセンス](LICENSE)を適用しています。これはMarkItDownや他の依存ライブラリの著作権・ライセンスを置き換えるものではありません。依存ライブラリを含む実行ファイルなどを作成して再配布する場合は、含める各ライブラリの著作権表示とライセンス条件も確認・保持してください。

GUI・画像保存機能についての不具合は[このリポジトリのIssues](https://github.com/TamaruNorio/markitdown-drop/issues)へお寄せください。

## できること

- ファイルをドラッグ＆ドロップ、またはファイル選択で追加
- 複数ファイルを順番に変換。エラーが起きても後続を処理
- 元ファイルと同じフォルダー、または指定フォルダーへ `.md` を保存
- 既存ファイルは上書きせず、`資料 (2).md` のように連番を付ける
- PDFの画像をPNGで保存し、Markdown末尾にページ別の画像リンクを追加
- 進捗・エラー詳細の表示、変換中の停止、保存フォルダーを開く
- 日本語や空白を含むパスに対応

## Windowsで使う

### 事前に必要なもの

- **Python 3.10〜3.14**（[MarkItDown公式の対応範囲](https://github.com/microsoft/markitdown#prerequisites)。Tcl/Tkを含むWindows版。Python 3.10／3.14でテストしています）
- **Microsoft MarkItDown**：このGUIの変換エンジンです。下記の `setup.bat` で一緒にインストールされるため、あらかじめ別途インストールする必要はありません。
- 初回セットアップ時のインターネット接続（Pythonパッケージのダウンロード用）

### ダブルクリックでセットアップ

1. [Python](https://www.python.org/downloads/) 3.10〜3.14をインストールします（Tcl/TkとPython Launcherを含めてください）。
2. このリポジトリをclone、または **Code → Download ZIP** でダウンロードして展開します。
3. `setup.bat` をダブルクリックします。専用の `.venv` を作り、**MarkItDown・D&D用ライブラリ・PDF画像抽出用ライブラリをインストール**します。
4. `start.bat` をダブルクリックします。
5. ファイルを画面にドロップし、**Markdown に変換** を押します。

`py` が見つからない場合はPythonのインストールを確認してください。`python --version` が使える場合は、次の手順の `py -3` を `python` に置き換えられます。

### PowerShellで手動セットアップ

展開した `markitdown-drop` フォルダーでPowerShellを開き、以下を実行します。管理者権限や仮想環境のActivateは不要です。

```powershell
py -3 --version
py -3 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m markitdown --version
& .\.venv\Scripts\python.exe .\app.py
```

`requirements.txt` には `markitdown[all]` が含まれています。MarkItDownだけを先にインストールしたい場合は、仮想環境の作成後に次を実行します（GUIを使うには、その後上記の `requirements.txt` もインストールしてください）。

```powershell
& .\.venv\Scripts\python.exe -m pip install 'markitdown[all]>=0.1.10,<0.2'
```

2回目以降は `start.bat` で起動できます。ソースを更新したときは `setup.bat` を再実行するか、`pip install -r requirements.txt` を再実行します。

### 保存先

**変換結果は実行しているPC内へ保存します。** 保存先が空欄なら元ファイルと同じフォルダーです。「選択…」からPC内の別フォルダーを指定することもできます。アプリが変換結果をGitHubへアップロードすることはありません。

変換結果はUTF-8です。保存先が空欄なら入力と同じフォルダーになります。完了したファイルは再実行時にスキップされます。再変換するときは一覧から削除して追加し直してください。停止・エラーになったファイルは再実行できます。フォルダーの一括追加・再帰検索には対応していません。

## 既存のMarkItDown環境を使う

既にMarkItDownが入っている場合は、同じ環境へD&D・PDF画像抽出用ライブラリを追加できます。リポジトリのフォルダーでPowerShellを開いて実行してください。最初の行で、使用する仮想環境の `python.exe` のパスを入力します。入力するパスは自分のPC内で使用するもので、公開ファイルに記載する必要はありません。

```powershell
$existingPython = Read-Host '既存の仮想環境にある python.exe のフルパス'
& $existingPython -m pip install 'tkinterdnd2>=0.7,<0.8' 'pypdf[image]>=6.21.4,<7' 'pypdfium2>=5.15.2,<6'
& $existingPython .\app.py
```

または環境変数 `MARKITDOWN_PYTHON` にPython実行ファイルの絶対パスを設定し、`start.bat` を実行します。起動時の優先順位は、この環境変数 → リポジトリの `.venv` → PATH上の `python` です。

## PDFの画像を保存する

**PDFの画像も保存** は初期状態でオンです。PDFの各ページに埋め込まれた写真・図をPNGにし、Markdownの末尾にページ別の画像一覧を追加します。画像抽出には [pypdf](https://pypdf.readthedocs.io/en/stable/user/extract-images.html) を使用します。

JBIG2画像などの個別抽出で外部デコーダーが不足する場合は、[pypdfium2（PDFium）](https://pypdfium2.readthedocs.io/en/stable/python_api.html) で**該当ページ全体をPNGとして保存**します。`jbig2dec` を手動で追加しなくても、この代替処理を利用できます。代替画像は `page01_full.png` のような名前になり、Markdownにも「ページ全体を画像として保存」と明記します。OCRや個々の写真の切り出しを行うものではありません。

```text
作業報告書.md
作業報告書_images/
  page01_image01.png
  page01_image02.png
  page02_image01.png
```

Markdown対応ビューアーで画像を表示できます。共有・移動するときは、`.md` と `_images` フォルダーをセットで扱ってください。日本語・空白・括弧を含む名前も使えるよう、リンクのパスはURLエンコードしています。

- 本文中の元の位置へ画像を復元する機能ではありません。画像はページごとにまとめ、ページ内の順序はPDF内部の画像順になります。
- 写真以外にロゴや画像化された表も保存されます。ベクトル図形・注釈の個別抽出、OCR、AIによる写真の説明は対象外です。
- 通常の個別抽出ではPDF上の回転・切り抜き・重ね合わせを再現せず、埋め込まれた画像を保存します。デコーダー不足時の代替処理はページの表示をPNGにします（通常144dpi、大きなページは最大約2,000万画素）。
- `.pdf`（大文字も可）のファイルが対象です。他形式の画像抽出は行いません。画像がないPDFでは空フォルダーを作りません。
- 同名のMarkdownまたは画像フォルダーがある場合、両方に同じ連番を付けます。例：`作業報告書 (2).md` と `作業報告書 (2)_images/`。
- 画像保存で失敗した場合はそのファイル全体をエラーにし、今回作成した出力を取り消します。文字だけ必要な場合はチェックを外して再変換できます。

## 対応形式と制限

複雑なPDFでは、変換が成功しても表の列や読み順が崩れる場合があります。標準のローカル変換で確認した制限と、公式の追加オプションは [PDF変換の品質と選択肢](docs/pdf-conversion-quality.md) を参照してください。

PDF、Word、Excel、PowerPoint、HTML、CSV、テキストなど、利用しているMarkItDown環境で変換できる形式を扱います。対応形式・追加依存は[MarkItDown公式README](https://github.com/microsoft/markitdown#readme)を参照してください。

- Markdownは文書の構造とテキストの抽出が中心です。元の見た目を完全に再現するものではありません。
- スキャンPDFのOCRや画像のAI説明は、このGUIでは設定しません。画像だけのPDFでは文字を取得できない場合があります。
- 音声など一部の形式は、追加ソフトウェアや外部サービスが必要になる場合があります。機密ファイルを扱うときは利用するコンバーターの動作を確認してください。
- このGUIはローカルファイルをMarkItDownの標準CLIへ渡します。Azure・LLM・外部プラグインを有効にするオプションは付けません。
- 1ファイルの変換が10分を超えると停止し、エラーとして表示します。
- D&Dライブラリが読み込めない環境でも、ファイル選択ボタンで利用できます。
- Windowsで動作確認しています。macOS/Linuxは未検証です（Linuxでは別途 `python3-tk` などが必要な場合があります）。

## お問い合わせ・不具合報告・改善要望

**何かありましたら [このリポジトリのIssues](https://github.com/TamaruNorio/markitdown-drop/issues) で受け付けます！** 使い方の質問、不具合、追加してほしい機能など、お気軽にお知らせください。[新しいIssueを作成](https://github.com/TamaruNorio/markitdown-drop/issues/new/choose)すると、不具合報告または質問・改善要望のテンプレートを選べます。

不具合の場合は、使用したPython・MarkItDownのバージョン、対象ファイルの形式、操作手順、期待した結果と実際の結果があると調査しやすくなります。元の文書の添付は必須ではありません。

**Issuesは公開されます。** アプリの画面やエラー詳細にはファイル名・PCのパスが含まれることがあります。投稿前に、ユーザー名、実際のパス、顧客名・社内情報、APIキーやパスワードなどを伏せてください。必要なサンプルは、公開してよい内容で作成してください。

この窓口はMarkItDown Dropの開発者が設けたもので、Microsoft公式のサポート窓口ではありません。

## 開発

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m unittest discover -s tests -v
.\.venv\Scripts\python app.py
```

`app.py` はTkinterの画面とキュー制御、`converter.py` は変換処理を担当します。変換は別プロセスで実行し、GUIの更新はメインスレッドで行います。停止時は実行中のMarkItDownプロセスを終了し、一時ファイルを削除します。保存先ファイルは排他的に作成して既存の入力・出力を保護します。

## License

[MIT License](LICENSE) © 2026 TamaruNorio。依存ライブラリにはそれぞれのライセンスが適用されます。MarkItDownはMicrosoftのオープンソースプロジェクトです。
