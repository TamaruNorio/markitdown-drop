# PDF変換の品質と選択肢

MarkItDown 0.1.10の標準PDF変換では、文字を取得できても元の構造が崩れることがあります。技術文書では次の症状を確認しました。

- 表紙や図に並んだテキストを表として扱う。
- 複数行に折り返した表で、設定値と説明の対応が崩れる。
- ラダー図や手順図の線、矢印、接続関係がMarkdown本文に反映されない。
- 章タイトルが本文の文字列として残り、Markdownの見出しにならない。

設定値、単位、適用条件は元のPDFと照合してください。MarkItDown Dropの画像保存は、埋め込み画像を本文の後ろにページ別で掲載する機能です。本文の読み順や表のセルを修復する処理は含まれません。

## オプションの調査結果

0.1.10の標準ローカル変換には、表や段組みの解析方法を調整するCLIフラグが見当たりませんでした。文字コードのヒントやデータURIの保持は、PDFのレイアウト解析を切り替える機能ではありません。[MarkItDown公式README](https://github.com/microsoft/markitdown#readme)

| 選択肢 | 処理内容と条件 |
| --- | --- |
| `--use-docintel --docintel-model-id prebuilt-layout` | Azure Document Intelligenceで見出し、表、結合セルなどを解析します。Azureの接続先と認証が必要で、PDFはAzureで処理されます。[出力仕様](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/concept/markdown-elements) |
| `--use-cu` | Azure Content Understandingで見出しや表を含む構造を抽出します。Azureの接続先と認証が必要で、PDFはAzureで処理されます。[出力仕様](https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/document/markdown) |
| `markitdown-ocr` | スキャンや画像に含まれる文字を読み取ります。プラグインの有効化に加えて、対応するモデルと接続先の設定が必要です。[プラグインの説明](https://github.com/microsoft/markitdown/tree/main/packages/markitdown-ocr) |

Azureの選択肢は公式仕様を確認したもので、今回の技術文書に対する精度は実測していません。PC内で処理することが条件なら、表とレイアウトを解析する別のローカル変換器も比較対象になります。[Doclingの表解析設定](https://github.com/docling-project/docling/blob/main/docs/usage/advanced_options.md)

## 公開されている関連報告

- 回転した表見出しの文字順が逆になり、隣り合う列の値が結合する例。[MarkItDown Issue #2560](https://github.com/microsoft/markitdown/issues/2560)
- 段組みの読み順がページをまたいで崩れる例。[MarkItDown Issue #2580](https://github.com/microsoft/markitdown/issues/2580)
- 日本語PDFで、ページをまたぐ表などの扱いを複数の変換器で比較した検証。[日本語PDFのMarkdown変換](https://ai-media.co.jp/pdf-markdown-benchmark/)

質問や再現報告は [Issues](https://github.com/TamaruNorio/markitdown-drop/issues) へお寄せください。投稿時は、公開できるサンプルを使い、実際のPCのパスや社内資料が含まれていないかご確認ください。
