# RSS Shortlist

[English](README.en.md) · **日本語**

[ブラウザで試す](https://toaruswim-bot.github.io/rss-shortlist/) — サンプルや自分の見出しで採点・除外・JSON保存を試せます。インストール不要で、実際のRSSは取得しません。

Rank recent RSS 2.0 headlines by keyword and export a deduplicated JSON shortlist.
Python 3.12, standard library only. No API key required.

[ダウンロード（最新版）](https://github.com/toaruswim-bot/rss-shortlist/releases/latest) · [日本語チュートリアル](https://qiita.com/toaruswim-bot/items/c4141f4b6d61d9d1ca19) · [使ってみた感想を共有](https://github.com/toaruswim-bot/rss-shortlist/discussions/1)

## 使い方

複数のRSSから見出しを集め、キーワードの合計点が高い順、同点なら新着順に並べます。本文の取得や記事の自動公開は行いません。

```sh
python -m unittest -v
python collect.py example.json
```

最初のコマンドは通信不要です。次のコマンドは公開RSSに接続し、実行した場所に candidates.json を保存します。Windowsでは python を py に置き換えられます。

## 実際の配信で動作確認する（main ブランチ限定）

[main のソース](https://github.com/toaruswim-bot/rss-shortlist/archive/refs/heads/main.zip)を展開し、`python check_live.py` を実行します。v0.2.0 の配布ZIPにはこの確認用スクリプトは含まれません。

example.json の先頭の配信元に1回だけ接続し、見出しとURLの重複、採点、除外を確認します。candidates.json は変更しません。成功すると件数と `scoring and exclusion OK` が表示されます。

2026年12月21日の検証では、Python 3.12 と標準設定でBBCの世界ニュースから19件を取得しました。件数は配信状況によって変わります。0件の場合は配信元の更新日時と hours を確認してください。

## 設定例

example.json を local.json にコピーし、feeds に信頼できるHTTPSのRSSを追加します。country は手動で付ける分類名です。hours は遡る時間、limit は出力上限です。いずれも正の整数を指定します。

```json
{"hours": 72, "limit": 10, "weights": {"trade": 3, "Japan": 5},
 "feeds": [{"country":"World","url":"https://feeds.bbci.co.uk/news/world/rss.xml"}]}
```

python collect.py local.json で実行します。上の例で「Japan trade」の見出しは8点です。大文字小文字を区別せず部分一致で各語を一度加点します。weights が空なら全件を対象にします。

## 不要な見出しを除く（v0.2.0 以降）

たとえば日本の貿易ニュースからスポーツ関連の記事を外す場合は、local.json を次のように設定します。

```json
{
  "hours": 72,
  "limit": 10,
  "weights": {"Japan": 5, "trade": 3},
  "exclude": ["baseball", "football"],
  "feeds": [{"country": "World", "url": "https://feeds.bbci.co.uk/news/world/rss.xml"}]
}
```

「Japan football news」は採点前に除外し、「Japan trade talks」は8点です。英字の大小を区別せず、いずれかの語が見出しに含まれると除外します。weights が空でも有効です。exclude は省略または空配列で無効になります。空白だけの語は指定できません。

## 出力の読み方

- utc は実行日時、raw は分類ごとの条件一致数（重複込み）、failed は取得失敗の分類とエラー種別です。
- candidates に見出し、記事URL、リンク先ドメイン、公開日時、分類、点数、一致語を記録します。同じURL（フラグメントを除く）または同じ見出しは上位だけ残します。
- タイムゾーン付きpubDateがない記事や未来の記事は除外します。Atomには未対応です。1配信あたり3.5 MBまで読み取ります。
- 全配信失敗時は前回ファイルを保持して異常終了します。一部成功時は成功分で更新し、該当なしなら空の一覧になります。利用前に utc と failed を確認してください。

配信元の利用条件を確認し、取得間隔に配慮してください。MITはコードに適用されます。配信元のコンテンツは対象外です。

## Contributing

Please include your Python version, a minimal synthetic RSS sample and expected output in issues. Run the offline tests before submitting changes. Do not include private feed URLs or credentials.
