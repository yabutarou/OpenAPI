#!/usr/bin/env python3
"""
Box Notes API - Flask Webアプリケーション

このアプリケーションは、BoxのクラウドストレージからBox noteファイルの情報を
取得・管理するためのRESTful APIを提供します。

主な機能:
- Box noteの一覧取得
- 特定のBox noteの詳細情報取得
- Box noteの検索
- Box noteの内容取得
"""

# Flask関連のインポート
from flask import Flask, jsonify, request
# Box note管理クラスのインポート
from box_notes import BoxNotesManager
# システム関連のインポート
import os
# 環境変数管理のためのインポート
from dotenv import load_dotenv

# .envファイルから環境変数を読み込み
# これにより、APIキーなどの機密情報を安全に管理できます
load_dotenv()

# Flaskアプリケーションのインスタンスを作成
# __name__は現在のモジュール名を表し、Flaskがテンプレートや静的ファイルの場所を特定するために使用
app = Flask(__name__)

# BoxNotesManagerのインスタンスを作成
# このインスタンスがBox APIとの通信を担当します
try:
    # BoxNotesManagerクラスのインスタンス化
    # 環境変数（BOX_CLIENT_ID, BOX_CLIENT_SECRET, BOX_ACCESS_TOKEN）が必要
    notes_manager = BoxNotesManager()
except ValueError as e:
    # 環境変数が設定されていない場合のエラーハンドリング
    print(f"BoxNotesManager初期化エラー: {e}")
    notes_manager = None

@app.route('/')
def index():
    """
    APIのルートエンドポイント
    
    このエンドポイントは、APIの基本情報と利用可能なエンドポイントの一覧を返します。
    ブラウザで http://localhost:3000/ にアクセスした際に表示される内容です。
    
    Returns:
        JSON: APIの基本情報とエンドポイント一覧
    """
    return jsonify({
        'message': 'Box Notes API',
        'version': '1.0.0',
        'endpoints': {
            '/notes': 'すべてのBox noteを取得',
            '/notes/<note_id>': '特定のBox noteの情報を取得',
            '/notes/search': 'Box noteを検索',
            '/notes/<note_id>/content': 'Box noteの内容を取得'
        }
    })

@app.route('/notes', methods=['GET'])
def get_all_notes():
    """
    すべてのBox noteを取得するエンドポイント
    
    このエンドポイントは、指定されたフォルダ内（デフォルトはルートフォルダ）の
    すべてのBox noteファイルの情報を取得します。
    
    Query Parameters:
        folder_id (str, optional): 取得対象のフォルダID（デフォルト: '0'）
    
    Returns:
        JSON: Box noteの一覧と件数
    """
    # BoxNotesManagerが初期化されていない場合のエラーハンドリング
    if not notes_manager:
        return jsonify({'error': 'BoxNotesManagerが初期化されていません'}), 500
    
    try:
        # リクエストからfolder_idパラメータを取得（デフォルトは'0'=ルートフォルダ）
        folder_id = request.args.get('folder_id', '0')
        # BoxNotesManagerを使用してBox noteの一覧を取得
        notes = notes_manager.get_all_notes(folder_id)
        
        # 成功レスポンスを返す
        return jsonify({
            'success': True,
            'count': len(notes),
            'notes': notes
        })
        
    except Exception as e:
        # 予期しないエラーが発生した場合のエラーハンドリング
        return jsonify({'error': str(e)}), 500

@app.route('/notes/<note_id>', methods=['GET'])
def get_note_info(note_id):
    """
    特定のBox noteの情報を取得するエンドポイント
    
    このエンドポイントは、指定されたIDのBox noteファイルの詳細情報を取得します。
    
    Args:
        note_id (str): 取得対象のBox noteのID（URLパラメータ）
    
    Returns:
        JSON: Box noteの詳細情報
    """
    # BoxNotesManagerが初期化されていない場合のエラーハンドリング
    if not notes_manager:
        return jsonify({'error': 'BoxNotesManagerが初期化されていません'}), 500
    
    try:
        # BoxNotesManagerを使用して特定のBox noteの情報を取得
        note_info = notes_manager.get_note_info(note_id)
        
        if note_info:
            # Box noteが見つかった場合の成功レスポンス
            return jsonify({
                'success': True,
                'note': note_info
            })
        else:
            # Box noteが見つからなかった場合のエラーレスポンス
            return jsonify({'error': 'Box noteが見つかりません'}), 404
            
    except Exception as e:
        # 予期しないエラーが発生した場合のエラーハンドリング
        return jsonify({'error': str(e)}), 500

@app.route('/notes/search', methods=['GET'])
def search_notes():
    """
    Box noteを検索するエンドポイント
    
    このエンドポイントは、指定されたキーワードでBox noteファイルを検索します。
    
    Query Parameters:
        q (str, required): 検索クエリ（必須）
    
    Returns:
        JSON: 検索結果のBox note一覧
    """
    # BoxNotesManagerが初期化されていない場合のエラーハンドリング
    if not notes_manager:
        return jsonify({'error': 'BoxNotesManagerが初期化されていません'}), 500
    
    try:
        # リクエストから検索クエリを取得
        query = request.args.get('q', '')
        
        # 検索クエリが空の場合のエラーハンドリング
        if not query:
            return jsonify({'error': '検索クエリが必要です'}), 400
        
        # BoxNotesManagerを使用してBox noteを検索
        search_results = notes_manager.search_notes(query)
        
        # 成功レスポンスを返す
        return jsonify({
            'success': True,
            'query': query,
            'count': len(search_results),
            'notes': search_results
        })
        
    except Exception as e:
        # 予期しないエラーが発生した場合のエラーハンドリング
        return jsonify({'error': str(e)}), 500

@app.route('/notes/<note_id>/content', methods=['GET'])
def get_note_content(note_id):
    """
    Box noteの内容を取得するエンドポイント
    
    このエンドポイントは、指定されたIDのBox noteファイルの内容（テキスト）を取得します。
    
    Args:
        note_id (str): 取得対象のBox noteのID（URLパラメータ）
    
    Returns:
        JSON: Box noteの内容
    """
    # BoxNotesManagerが初期化されていない場合のエラーハンドリング
    if not notes_manager:
        return jsonify({'error': 'BoxNotesManagerが初期化されていません'}), 500
    
    try:
        # BoxNotesManagerを使用してBox noteの内容を取得
        content = notes_manager.get_note_content(note_id)
        
        if content is not None:
            # Box noteの内容が取得できた場合の成功レスポンス
            return jsonify({
                'success': True,
                'note_id': note_id,
                'content': content
            })
        else:
            # Box noteの内容が取得できなかった場合のエラーレスポンス
            return jsonify({'error': 'Box noteの内容を取得できませんでした'}), 404
            
    except Exception as e:
        # 予期しないエラーが発生した場合のエラーハンドリング
        return jsonify({'error': str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    """
    404エラーハンドラー
    
    存在しないエンドポイントにアクセスされた場合に呼び出されます。
    
    Args:
        error: エラーオブジェクト
    
    Returns:
        JSON: 404エラーメッセージ
    """
    return jsonify({'error': 'エンドポイントが見つかりません'}), 404

@app.errorhandler(500)
def internal_error(error):
    """
    500エラーハンドラー
    
    サーバー内部でエラーが発生した場合に呼び出されます。
    
    Args:
        error: エラーオブジェクト
    
    Returns:
        JSON: 500エラーメッセージ
    """
    return jsonify({'error': '内部サーバーエラー'}), 500

# アプリケーションのエントリーポイント
if __name__ == '__main__':
    # 環境変数からポート番号を取得（デフォルトは3000）
    port = int(os.getenv('PORT', 3000))
    # Flaskアプリケーションを起動
    # debug=True: 開発モードで起動（エラーメッセージが詳細に表示される）
    # host='0.0.0.0': すべてのネットワークインターフェースでリッスン
    # port=port: 指定されたポートでリッスン
    app.run(debug=True, host='0.0.0.0', port=port) 