# MarkItDown Drop

**ファイルをドロップして、Markdownに。**

Microsoft [MarkItDown](https://github.com/microsoft/markitdown) を日本語のデスクトップ画面から使える、Python製のシンプルなGUIです。Windowsを主な対象にしています。Microsoft公式のアプリではありません。

![MarkItDown Drop](docs/screenshot.png)

## できること

- ファイルをドラッグ＆ドロップ、またはファイル選択で追加
- 複数ファイルを順番に変換。エラーが起きても後続を処理
- 元ファイルと同じフォルダー、または指定フォルダーへ `.md` を保存
- 既存ファイルは上書きせず、`資料 (2).md` のように連番を付ける
- 進捗・エラー詳細の表示、変換中の停止、保存フォルダーを開く
- 日本語や空白を含むパスに対応

## Windowsで使う

1. [Python](https://www.python.org/downloads/) 3.10以上をインストールします（Tcl/TkとPython Launcherを含めてください）。
2. このリポジトリをclone、または **Code → Download ZIP** でダウンロードして展開します。
3. `setup.bat` をダブルクリックします。専用の `.venv` と依存ライブラリを用意します。
4. `start.bat` をダブルクリックします。
5. ファイルを画面にドロップし、**Markdown に変換** を押します。

変換結果はUTF-8です。保存先が空欄なら入力と同じフォルダーになります。完了したファイルは再実行時にスキップされます。再変換するときは一覧から削除して追加し直してください。停止・エラーになったファイルは再実行できます。フォルダーの一括追加・再帰検索には対応していません。

## 既存のMarkItDown環境を使う

既にMarkItDownが入っている場合は、同じ環境へD&D用ライブラリだけ追加できます。PowerShellで実行してください（パスは環境に合わせて変更）。

```powershell
& '.\.venv\Scripts\python.exe' -m pip install 'tkinterdnd2>=0.4.4,<0.5'
& '.\.venv\Scripts\python.exe' .\app.py
```

または環境変数 `MARKITDOWN_PYTHON` にPython実行ファイルの絶対パスを設定し、`start.bat` を実行します。起動時の優先順位は、この環境変数 → リポジトリの `.venv` → PATH上の `python` です。

## 対応形式と制限

PDF、Word、Excel、PowerPoint、HTML、CSV、テキストなど、利用しているMarkItDown環境で変換できる形式を扱います。対応形式・追加依存は[MarkItDown公式README](https://github.com/microsoft/markitdown#readme)を参照してください。

- Markdownは文書の構造とテキストの抽出が中心です。元の見た目を完全に再現するものではありません。
- スキャンPDFのOCRや画像のAI説明は、このGUIでは設定しません。画像だけのPDFでは文字を取得できない場合があります。
- 音声など一部の形式は、追加ソフトウェアや外部サービスが必要になる場合があります。機密ファイルを扱うときは利用するコンバーターの動作を確認してください。
- このGUIはローカルファイルをMarkItDownの標準CLIへ渡します。Azure・LLM・外部プラグインを有効にするオプションは付けません。
- 1ファイルの変換が10分を超えると停止し、エラーとして表示します。
- D&Dライブラリが読み込めない環境でも、ファイル選択ボタンで利用できます。
- Windowsで動作確認しています。macOS/Linuxは未検証です（Linuxでは別途 `python3-tk` などが必要な場合があります）。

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
