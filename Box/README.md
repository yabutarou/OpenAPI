# Box Notes API

BoxからBox noteの情報を取得するPythonアプリケーションです。

## 機能

- Box noteの一覧取得
- 特定のBox noteの詳細情報取得
- Box noteの検索
- Box noteの内容取得
- Web API（Flask）によるRESTfulインターフェース

## セットアップ

### 1. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 2. 環境変数の設定

`env.example`ファイルを参考に`.env`ファイルを作成してください：

```bash
cp env.example .env
```

`.env`ファイルを編集して、以下の情報を設定してください：

```env
# Box API設定
BOX_CLIENT_ID=your_box_client_id
BOX_CLIENT_SECRET=your_box_client_secret
BOX_ACCESS_TOKEN=your_box_access_token

# サーバー設定
PORT=3000
```

### 3. Box API認証情報の取得

1. [Box Developer Console](https://app.box.com/developers/console)にアクセス
2. 新しいアプリケーションを作成
3. アプリケーションの設定から以下を取得：
   - Client ID
   - Client Secret
4. アプリケーションに適切な権限を設定（Files Read権限が必要）
5. Access Tokenを生成

## 使用方法

### コマンドラインでの実行

```bash
# すべてのBox noteを取得
python box_notes.py
```

### Web APIの実行

```bash
# Flaskアプリケーションを起動
python app.py
```

サーバーが起動したら、以下のエンドポイントにアクセスできます：

- `GET /` - API情報
- `GET /notes` - すべてのBox noteを取得
- `GET /notes/<note_id>` - 特定のBox noteの情報を取得
- `GET /notes/search?q=<query>` - Box noteを検索
- `GET /notes/<note_id>/content` - Box noteの内容を取得

### API使用例

```bash
# すべてのBox noteを取得
curl http://localhost:3000/notes

# 特定のBox noteの情報を取得
curl http://localhost:3000/notes/123456789

# Box noteを検索
curl http://localhost:3000/notes/search?q=test

# Box noteの内容を取得
curl http://localhost:3000/notes/123456789/content
```

## ファイル構成

```
Box/
├── box_notes.py          # メインのBox note管理クラス
├── app.py               # Flask Web API
├── requirements.txt     # Python依存関係
├── env.example         # 環境変数設定例
├── README.md           # このファイル
└── .env               # 環境変数（要作成）
```

## 注意事項

- Box APIの利用制限に注意してください
- Access Tokenは定期的に更新が必要です
- 大量のBox noteがある場合、取得に時間がかかる可能性があります

## トラブルシューティング

### よくあるエラー

1. **環境変数が設定されていません**
   - `.env`ファイルが正しく作成されているか確認
   - 必要な環境変数がすべて設定されているか確認

2. **Box API認証エラー**
   - Client ID、Client Secret、Access Tokenが正しいか確認
   - アプリケーションに適切な権限が設定されているか確認

3. **Box noteが見つかりません**
   - 指定したフォルダにBox noteが存在するか確認
   - ファイル名が`.boxnote`で終わっているか確認

## ライセンス

MIT License 