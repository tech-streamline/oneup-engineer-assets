# oneup-engineer

Assets for connpass, note, SNS, and event pages.

## 画像URL一覧

**[IMAGE_URLS.md](IMAGE_URLS.md)** に全画像の直リンクをまとめている。note記事ごと＋アイコン等で章立て。

URLの形式は以下の通り。

```
https://raw.githubusercontent.com/tech-streamline/oneup-engineer-assets/main/images/<パス>
```

## 構成

```
images/
├── yyyy-MM-dd/   ← note記事の画像（Actionが自動追加）
│   ├── thumbnail_<記事key>.png   サムネイル
│   └── <記事key>_body<n>.png     本文画像（掲載順）
└── icon/         ← アイコン等、記事に紐づかない画像
```

## スクリプト

| スクリプト | 役割 |
| --- | --- |
| `scripts/sync_note.py` | note の新規記事を検出し、画像をダウンロードして Discord に通知する |
| `scripts/gen_image_urls.py` | `images/` を走査して `IMAGE_URLS.md` を再生成する |

GitHub Actions `note-sync` が毎日 09:00(JST) に両方を実行する。手動で画像を追加・削除・リネームしたときは、`python3 scripts/gen_image_urls.py` を実行して一覧を更新する。
