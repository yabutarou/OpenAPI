import os
import json
import requests
from flask import Flask, request, redirect, session, url_for, render_template_string
from urllib.parse import urlencode
import webbrowser
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # 本番環境では安全な秘密鍵を使用してください

# Box API設定
BOX_CLIENT_ID = 'cp6yholn583qe74ed8vfftv1fhaplcnt'  # Box Developer Consoleから取得
BOX_CLIENT_SECRET = 'aIZiiksc9VMbeacBz8YlVSrFKOJA9EmE'  # Box Developer Consoleから取得
BOX_REDIRECT_URI = 'http://localhost:8000/callback'
BOX_AUTH_URL = 'https://account.box.com/api/oauth2/authorize'
BOX_TOKEN_URL = 'https://api.box.com/oauth2/token'
BOX_API_BASE = 'https://api.box.com/2.0'

class BoxAPI:
    def __init__(self, access_token=None):
        self.access_token = access_token
        self.headers = {
            'Authorization': f'Bearer {access_token}' if access_token else '',
            'Content-Type': 'application/json'
        }
    
    def get_user_info(self):
        """現在のユーザー情報を取得"""
        print("=== DEBUG: get_user_info() 開始 ===")
        url = f'{BOX_API_BASE}/users/me'
        print(f"DEBUG: ユーザー情報取得URL: {url}")
        print(f"DEBUG: ヘッダー: {self.headers}")
        
        response = requests.get(url, headers=self.headers)
        print(f"DEBUG: ユーザー情報レスポンスステータス: {response.status_code}")
        
        if response.status_code == 200:
            user_data = response.json()
            print(f"DEBUG: ユーザー情報: {json.dumps(user_data, indent=2, ensure_ascii=False)}")
            print("=== DEBUG: get_user_info() 終了 ===")
            return user_data
        else:
            print(f"DEBUG: ユーザー情報エラーレスポンス: {response.text}")
            print("=== DEBUG: get_user_info() エラー終了 ===")
            return None
    
    def get_notes(self, limit=100, offset=0):
        """Box Noteファイルを取得"""
        print("=== DEBUG: get_notes() 開始 ===")
        
        # まず、ルートフォルダの内容を取得 Get メソッドを使用
        url = f'{BOX_API_BASE}/folders/0/'
        params = {
            'fields': 'id,name,created_at,modified_at,size,owned_by,type',
            'limit': limit,
            'offset': offset
        }
        
        print(f"DEBUG: リクエストURL: {url}")
        print(f"DEBUG: リクエストパラメータ: {params}")
        print(f"DEBUG: ヘッダー: {self.headers}")
        
        response = requests.get(url, headers=self.headers, params=params)
        
        print(f"DEBUG: レスポンスステータス: {response.status_code}")
        print(f"DEBUG: レスポンスヘッダー: {dict(response.headers)}")
        
        if response.status_code == 200:
            response_data = response.json()
            print(f"DEBUG: レスポンスデータ: {json.dumps(response_data, indent=2, ensure_ascii=False)}")
            
            items = response_data.get('entries', [])
            print(f"DEBUG: 取得したアイテム数: {len(items)}")
            
            notes = []
            all_files = []
            
            for i, item in enumerate(items):
                print(f"DEBUG: アイテム {i+1}: {item}")
                if item.get('type') == 'file':
                    all_files.append(item)
                    file_name = item.get('name', '').lower()
                    print(f"DEBUG: ファイル名: {file_name}")
                    
                    # Box Noteファイルの可能性があるファイルを検索
                    if (file_name.endswith('.boxnote') or 
                        'note' in file_name or 
                        'document' in file_name or
                        file_name.endswith('.txt') or
                        file_name.endswith('.md')):
                        notes.append(item)
                        print(f"DEBUG: Box Noteとして追加: {item.get('name')}")
            
            # デバッグ情報を出力
            print(f"DEBUG: 総ファイル数: {len(all_files)}")
            print(f"DEBUG: 見つかったBox Note数: {len(notes)}")
            
            # 見つかったファイルの一覧を表示（デバッグ用）
            if not notes and all_files:
                print("DEBUG: 利用可能なファイル:")
                for file in all_files[:10]:  # 最初の10個のみ表示
                    print(f"  - {file.get('name')} (ID: {file.get('id')}, Type: {file.get('type')})")
            
            print("=== DEBUG: get_notes() 終了 ===")
            return notes
        else:
            print(f"DEBUG: エラーレスポンス: {response.text}")
            print("=== DEBUG: get_notes() エラー終了 ===")
        
        # 検索APIも試す
        print("DEBUG: 検索APIを試行中...")
        search_response = requests.get(
            f'{BOX_API_BASE}/search',
            headers=self.headers,
            params={
                'query': 'note',
                'type': 'file',
                'fields': 'id,name,created_at,modified_at,size,owned_by,type',
                'limit': limit,
                'offset': offset
            }
        )
        
        print(f"DEBUG: 検索APIレスポンスステータス: {search_response.status_code}")
        
        if search_response.status_code == 200:
            search_data = search_response.json()
            print(f"DEBUG: 検索APIレスポンス: {json.dumps(search_data, indent=2, ensure_ascii=False)}")
            search_items = search_data.get('entries', [])
            return [item for item in search_items if item.get('type') == 'file']
        
        print("=== DEBUG: get_notes() 検索APIエラー終了 ===")
        return []
    
    def _get_note_files(self):
        """Box NoteファイルのIDリストを取得（デバッグ用）"""
        try:
            # より広範囲な検索を実行
            response = requests.get(
                f'{BOX_API_BASE}/search',
                headers=self.headers,
                params={
                    'query': 'note',
                    'type': 'file',
                    'fields': 'id,name,type',
                    'limit': 1000
                }
            )
            
            if response.status_code == 200:
                items = response.json().get('entries', [])
                note_ids = []
                for item in items:
                    if item.get('type') == 'file':
                        name = item.get('name', '').lower()
                        if ('note' in name or 
                            name.endswith('.boxnote') or 
                            name.endswith('.txt') or
                            'document' in name):
                            note_ids.append(item.get('id'))
                return note_ids
        except Exception as e:
            print(f"Note search error: {e}")
        
        return []
    
    def get_note_content(self, note_id):
        """特定のBox Noteの内容を取得"""
        response = requests.get(f'{BOX_API_BASE}/files/{note_id}/content', headers=self.headers)
        if response.status_code == 200:
            return response.text
        return None
    
    def get_note_metadata(self, note_id):
        """Box Noteのメタデータを取得"""
        response = requests.get(f'{BOX_API_BASE}/files/{note_id}', headers=self.headers)
        return response.json() if response.status_code == 200 else None

def get_auth_url():
    """OAuth2.0認証URLを生成"""
    params = {
        'response_type': 'code',
        'client_id': BOX_CLIENT_ID,
        'redirect_uri': BOX_REDIRECT_URI,
        'state': 'random_state_string'  # セキュリティのためランダムな文字列を使用
    }
    return f'{BOX_AUTH_URL}?{urlencode(params)}'

def get_access_token(auth_code):
    """認証コードを使用してアクセストークンを取得"""
    data = {
        'grant_type': 'authorization_code',
        'code': auth_code,
        'client_id': BOX_CLIENT_ID,
        'client_secret': BOX_CLIENT_SECRET,
        'redirect_uri': BOX_REDIRECT_URI
    }
    
    response = requests.post(BOX_TOKEN_URL, data=data)
    if response.status_code == 200:
        token_data = response.json()
        return token_data.get('access_token'), token_data.get('refresh_token')
    return None, None

@app.route('/')
def index():
    """メインページ"""
    print("=== DEBUG: index() 開始 ===")
    
    if 'access_token' in session:
        print(f"DEBUG: セッションにアクセストークンが存在: {session['access_token'][:20]}...")
        
        # 既に認証済みの場合
        box_api = BoxAPI(session['access_token'])
        user_info = box_api.get_user_info()
        print(f"DEBUG: ユーザー情報取得結果: {user_info}")
        
        notes = box_api.get_notes()
        
        
        # すべてのファイルも取得（デバッグ用）
        all_files = []
        try:
            print("DEBUG: すべてのファイルを取得中...")
            response = requests.get(
                f'{BOX_API_BASE}/folders/0/items',
                headers=box_api.headers,
                params={
                    'fields': 'id,name,created_at,modified_at,size,owned_by,type',
                    'limit': 100
                }
            )
            print(f"DEBUG: 全ファイル取得レスポンスステータス: {response.status_code}")
            
            if response.status_code == 200:
                items = response.json().get('entries', [])
                all_files = [item for item in items if item.get('type') == 'file']
                print(f"DEBUG: 全ファイル数: {len(all_files)}")
            else:
                print(f"DEBUG: 全ファイル取得エラー: {response.text}")
        except Exception as e:
            print(f"DEBUG: 全ファイル取得例外: {e}")
        
        print("=== DEBUG: index() 認証済みユーザー処理終了 ===")
        
        html = '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Box Note Viewer</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; }
                .container { max-width: 1200px; margin: 0 auto; }
                .header { background: #0061d5; color: white; padding: 20px; border-radius: 5px; margin-bottom: 20px; }
                .note-item { border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 5px; }
                .note-title { font-weight: bold; color: #0061d5; }
                .note-meta { color: #666; font-size: 0.9em; }
                .logout { background: #dc3545; color: white; padding: 10px 20px; text-decoration: none; border-radius: 3px; }
                .content { background: #f8f9fa; padding: 15px; border-radius: 3px; margin-top: 10px; }
                .debug-info { background: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0; }
                .file-item { border: 1px solid #eee; padding: 10px; margin: 5px 0; border-radius: 3px; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Box Note Viewer</h1>
                    <p>Welcome, {{ user_info.name if user_info else "User" }}!</p>
                    <a href="/logout" class="logout">Logout</a>
                </div>
                
                <h2>Your Box Notes ({{ notes|length }} found)</h2>
                {% for note in notes %}
                <div class="note-item">
                    <div class="note-title">{{ note.name }}</div>
                    <div class="note-meta">
                        Created: {{ note.created_at[:10] }} | 
                        Modified: {{ note.modified_at[:10] }} | 
                        Size: {{ (note.size / 1024)|round(2) }} KB
                    </div>
                    <a href="/note/{{ note.id }}">View Content</a>
                </div>
                {% endfor %}
                
                {% if not notes %}
                <div class="debug-info">
                    <h3>No Box Notes found. Here are all available files:</h3>
                    <p>Total files found: {{ all_files|length }}</p>
                    {% for file in all_files %}
                    <div class="file-item">
                        <strong>{{ file.name }}</strong> (ID: {{ file.id }})
                        <br>
                        <small>Type: {{ file.type }} | Size: {{ (file.size / 1024)|round(2) }} KB | Modified: {{ file.modified_at[:10] }}</small>
                        <br>
                        <a href="/note/{{ file.id }}">View Content</a>
                    </div>
                    {% endfor %}
                </div>
                {% endif %}
            </div>
        </body>
        </html>
        '''
        return render_template_string(html, user_info=user_info, notes=notes, all_files=all_files)
    else:
        print("DEBUG: セッションにアクセストークンが存在しません")
        # 未認証の場合
        auth_url = get_auth_url()
        print(f"DEBUG: 認証URL: {auth_url}")
        
        html = '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Box OAuth Login</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; text-align: center; }
                .container { max-width: 600px; margin: 0 auto; }
                .login-btn { background: #0061d5; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; font-size: 18px; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Box Note Viewer</h1>
                <p>このアプリケーションはBox Noteから情報を取得します。</p>
                <a href="{{ auth_url }}" class="login-btn">Boxでログイン</a>
            </div>
        </body>
        </html>
        '''
        print("=== DEBUG: index() 未認証ユーザー処理終了 ===")
        return render_template_string(html, auth_url=auth_url)

@app.route('/callback')
def callback():
    """OAuth2.0コールバック処理"""
    error = request.args.get('error')
    if error:
        return f'認証エラー: {error}'
    
    auth_code = request.args.get('code')
    if not auth_code:
        return '認証コードが取得できませんでした。'
    
    access_token, refresh_token = get_access_token(auth_code)
    if access_token:
        session['access_token'] = access_token
        if refresh_token:
            session['refresh_token'] = refresh_token
        return redirect(url_for('index'))
    else:
        return 'アクセストークンの取得に失敗しました。'

@app.route('/note/<note_id>')
def view_note(note_id):
    """特定のBox Noteの内容を表示"""
    if 'access_token' not in session:
        return redirect(url_for('index'))
    
    box_api = BoxAPI(session['access_token'])
    note_metadata = box_api.get_note_metadata(note_id)
    note_content = box_api.get_note_content(note_id)
    
    if not note_metadata:
        return 'Note not found or access denied.'
    
    html = '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>{{ note_metadata.name }} - Box Note Viewer</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            .container { max-width: 1000px; margin: 0 auto; }
            .header { background: #0061d5; color: white; padding: 20px; border-radius: 5px; margin-bottom: 20px; }
            .note-content { background: white; padding: 20px; border: 1px solid #ddd; border-radius: 5px; }
            .back-btn { background: #6c757d; color: white; padding: 10px 20px; text-decoration: none; border-radius: 3px; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>{{ note_metadata.name }}</h1>
                <p>Created: {{ note_metadata.created_at[:10] }} | Modified: {{ note_metadata.modified_at[:10] }}</p>
                <a href="/" class="back-btn">Back to Notes</a>
            </div>
            
            <div class="note-content">
                <h3>Note Content:</h3>
                <pre>{{ note_content if note_content else "Content not available or empty." }}</pre>
            </div>
        </div>
    </body>
    </html>
    '''
    return render_template_string(html, note_metadata=note_metadata, note_content=note_content)

@app.route('/logout')
def logout():
    """ログアウト処理"""
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8000)
