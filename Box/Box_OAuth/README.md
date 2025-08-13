# Box Note Viewer

Box APIとのOAuth2.0認証を使用してBox Noteから情報を取得するPythonアプリケーションです。

## 機能

- Box OAuth2.0認証
- Box Noteファイルの一覧表示
- Box Noteの内容表示
- ユーザー情報の表示

## 認証の流れ

### OAuth2.0認証プロセス

1. **アプリケーション起動**
   - ユーザーが `http://localhost:8001` にアクセス
   - アプリケーションが未認証状態を検出

2. **認証URL生成**
   - アプリケーションがBox OAuth2.0認証URLを生成
   （https://account.box.com/api/oauth2/authorize?response_type=code&client_id=cp6yholn583qe74ed8vfftv1fhaplcnt&redirect_uri=http%3A%2F%2Flocalhost%3A8000%2Fcallback&state=random_state_string）
   - クライアントID、リダイレクトURI、スコープを含む

3. **Box認証ページへのリダイレクト**
   - ユーザーが"Boxでログイン"ボタンをクリック
   - Box認証ページ（`https://account.box.com/api/oauth2/authorize`）にリダイレクト
   - ユーザーがBoxアカウントでログイン

4. **認証コードの取得**（@app.route('/callback')のところ） @app.route() → このURLにアクセスしたら、この関数を実行する
   - ユーザーがアプリケーションへのアクセスを許可
   - Boxが認証コードを生成
   - アプリケーションのコールバックURL（`http://localhost:8001/callback`）にリダイレクト

5. **アクセストークンの取得**（@app.route('/callback')のところ）@app.route() → このURLにアクセスしたら、この関数を実行する
   - アプリケーションが認証コードを受け取る
   - 認証コード(auth_code)、クライアントID(BOX_CLIENT_ID)、クライアントシークレット(BOX_CLIENT_SECRET)を使用してアクセストークンを要求
   - Box API（`https://api.box.com/oauth2/token`）にPOSTリクエスト

6. **セッション管理**
   - 取得したアクセストークンをセッションに保存
   - ユーザーが認証済み状態になる

7. **API呼び出し**
   - アクセストークンを使用してBox APIにリクエスト(@app.route('/')のところ)@app.route() → このURLにアクセスしたら、この関数を実行する
   - Box Noteファイルの一覧取得
   - ファイル内容の取得

### 認証フローの詳細図

```
ユーザー → アプリケーション → Box認証ページ → ユーザー認証 → コールバック → アクセストークン取得 → API呼び出し
    ↓           ↓                ↓              ↓           ↓              ↓                ↓
  アクセス   認証URL生成      認証ページ表示   ログイン    認証コード    トークン要求    ファイル取得
```

## セットアップ

### 1. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 2. Box Developer Consoleでの設定

1. [Box Developer Console](https://app.box.com/developers/console) にアクセス
2. 新しいアプリケーションを作成
3. 以下の設定を行う：
   - **Application Type**: Standard OAuth 2.0
   - **Redirect URI**: `http://localhost:8001/callback`
   - **Scopes**: `Read all files and folders` を有効化

### 3. アプリケーション設定

`app.py`ファイル内の以下の変数を実際の値に置き換えてください：

```python
BOX_CLIENT_ID = 'your-box-client-id'  # Box Developer Consoleから取得
BOX_CLIENT_SECRET = 'your-box-client-secret'  # Box Developer Consoleから取得
```

### 4. アプリケーションの起動

```bash
python3 app.py
```

ブラウザで `http://localhost:8001` にアクセスしてください。

## 使用方法

1. アプリケーションにアクセス
2. "Boxでログイン"ボタンをクリック
3. Boxアカウントで認証
4. Box Noteファイルの一覧が表示されます
5. 各Noteをクリックして内容を確認

## 認証関連のファイル構造

```
Box_OAuth/
├── app.py              # メインアプリケーションファイル（OAuth2.0認証処理含む）
├── requirements.txt    # 依存関係ファイル
└── README.md          # このファイル
```

### 主要な認証関数

- `get_auth_url()`: OAuth2.0認証URLを生成
- `get_access_token()`: 認証コードからアクセストークンを取得
- `BoxAPI`クラス: Box APIとの通信を管理

## セキュリティ考慮事項

### 本番環境での注意点

- **秘密鍵の管理**: `app.secret_key`を安全な値に変更
- **HTTPS通信**: 本番環境ではHTTPSを使用
- **トークン管理**: アクセストークンをデータベース等で安全に保存
- **スコープ制限**: 必要最小限のスコープのみを要求

### 開発環境での注意点

- **ローカルホスト**: 開発時はlocalhostのみでアクセス
- **ポート管理**: 使用するポートが他のアプリケーションと競合しないよう注意
- **環境変数**: 機密情報は環境変数で管理

## トラブルシューティング

### 認証エラーが発生する場合

1. **Box Developer Consoleでの設定確認**
   - アプリケーションが正しく作成されているか
   - リダイレクトURIが `http://localhost:8001/callback` に設定されているか
   - クライアントIDとクライアントシークレットが正しいか

2. **ネットワーク接続の確認**
   - インターネット接続が正常か
   - Box APIサーバーにアクセス可能か

3. **アプリケーション設定の確認**
   - `app.py`のクライアントIDとシークレットが正しく設定されているか
   - ポート8001が使用可能か

### Box Noteが見つからない場合

1. **Boxアカウントの確認**
   - BoxアカウントにBox Noteファイルが存在するか
   - ファイルが共有されているか

2. **権限の確認**
   - アプリケーションに適切な権限が付与されているか
   - スコープが `Read all files and folders` に設定されているか

### よくあるエラーと対処法

| エラー | 原因 | 対処法 |
|--------|------|--------|
| `invalid_client` | クライアントIDが間違っている | Box Developer ConsoleでクライアントIDを確認 |
| `invalid_redirect_uri` | リダイレクトURIが間違っている | リダイレクトURIを `http://localhost:8001/callback` に設定 |
| `invalid_grant` | 認証コードが無効 | 再度認証を実行 |
| `access_denied` | ユーザーがアクセスを拒否 | ユーザーに再度認証を依頼 |

## ライセンス

このプロジェクトはMITライセンスの下で公開されています。 