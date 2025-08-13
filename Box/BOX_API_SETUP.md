# Box API認証情報の取得手順

## 1. Box Developer Consoleにアクセス

1. [Box Developer Console](https://app.box.com/developers/console) にアクセス
2. Boxアカウントでログイン

## 2. 新しいアプリケーションを作成

1. **「Create New App」**をクリック
2. **「Custom App」**を選択
3. **「Standard OAuth 2.0 (User Authentication)」**を選択
4. アプリケーション名を入力（例：「Box Notes API」）
5. **「Create App」**をクリック

## 3. アプリケーション設定

### 3.1 基本情報の確認

- **Client ID**: アプリケーション作成時に自動生成される
- **Client Secret**: 「View Client Secret」をクリックして表示

### 3.2 権限の設定

1. **「Configuration」**タブをクリック
2. **「Application Scopes」**セクションで以下を有効化：
   - ✅ **Read all files and folders stored in Box**
   - ✅ **Read and write all files and folders stored in Box**（必要に応じて）

### 3.3 リダイレクトURIの設定

1. **「OAuth 2.0 Redirect URI」**セクションで：
   - `http://localhost:3000/callback` を追加
   - **「Save Changes」**をクリック

## 4. Access Tokenの取得

### 4.1 開発者トークンの生成（推奨）

1. **「Configuration」**タブで**「Developer Token」**セクションを確認
2. **「Generate Developer Token」**をクリック
3. 生成されたトークンをコピー（60分間有効）

### 4.2 または、OAuth 2.0認証フローを使用

1. **「Authorization」**タブをクリック
2. **「Generate Token」**をクリック
3. Boxアカウントで認証
4. 生成されたアクセストークンをコピー

## 5. 環境変数の設定

`.env`ファイルを編集して、取得した認証情報を設定：

```env
# Box API設定
BOX_CLIENT_ID=your_actual_client_id_here
BOX_CLIENT_SECRET=your_actual_client_secret_here
BOX_ACCESS_TOKEN=your_actual_access_token_here

# サーバー設定
PORT=3000
```

## 6. 認証情報の確認

```bash
# 仮想環境を有効化
source .venv/bin/activate

# テスト実行
python box_notes.py
```

## 注意事項

- **Developer Token**は60分間のみ有効です
- 本番環境では**OAuth 2.0認証フロー**を使用することを推奨
- 認証情報は絶対に公開リポジトリにコミットしないでください
- `.env`ファイルは`.gitignore`に含まれているため、Gitにコミットされません

## トラブルシューティング

### よくあるエラー

1. **「Invalid client_id or client_secret」**
   - Client IDとClient Secretが正しく設定されているか確認

2. **「Invalid access token」**
   - Access Tokenが有効期限切れの可能性があります
   - 新しいDeveloper Tokenを生成してください

3. **「Insufficient permissions」**
   - アプリケーションに適切な権限が設定されているか確認
   - 「Read all files and folders stored in Box」権限が必要

## 参考リンク

- [Box API Documentation](https://developer.box.com/)
- [Box SDK for Python](https://github.com/box/box-python-sdk)
- [OAuth 2.0 Authentication](https://developer.box.com/guides/authentication/oauth2/) 