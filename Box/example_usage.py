#!/usr/bin/env python3
"""
Box Notes API 使用例

このスクリプトは、BoxNotesManagerクラスの使用方法を示すサンプルコードです。
実際のBox noteファイルに対して各種操作を実行し、結果を表示します。

主な機能:
- Box noteの一覧取得と表示
- 特定のBox noteの詳細情報取得
- Box noteの検索機能
- Box noteの内容取得
- 特定フォルダ内のBox note取得
"""

# Box note管理クラスのインポート
from box_notes import BoxNotesManager
# JSON形式での出力のためのインポート
import json

def example_usage():
    """
    Box Notes APIの使用例
    
    この関数は、BoxNotesManagerクラスの主要な機能を実際に使用して
    結果を表示する例を示します。
    """
    
    try:
        # BoxNotesManagerのインスタンスを作成
        # 環境変数（BOX_CLIENT_ID, BOX_CLIENT_SECRET, BOX_ACCESS_TOKEN）が必要
        notes_manager = BoxNotesManager()
        
        print("=== Box Notes API 使用例 ===\n")
        
        # 1. すべてのBox noteを取得
        print("1. すべてのBox noteを取得")
        print("-" * 40)
        # get_all_notes()メソッドを使用してすべてのBox noteを取得
        # デフォルトではルートフォルダ（ID: '0'）から検索開始
        all_notes = notes_manager.get_all_notes()
        print(f"見つかったBox note数: {len(all_notes)}")
        
        if all_notes:
            # 最初のnoteの詳細情報を表示
            first_note = all_notes[0]
            print(f"\n最初のBox note:")
            print(f"  ID: {first_note['id']}")
            print(f"  名前: {first_note['name']}")
            print(f"  サイズ: {first_note['size']} bytes")
            print(f"  作成日時: {first_note['created_at']}")
            print(f"  更新日時: {first_note['modified_at']}")
            print(f"  所有者: {first_note['owned_by']}")
        
        # 2. 特定のBox noteの情報を取得（最初のnoteがある場合）
        if all_notes:
            print(f"\n2. 特定のBox noteの情報を取得 (ID: {first_note['id']})")
            print("-" * 40)
            # get_note_info()メソッドを使用して特定のBox noteの詳細情報を取得
            note_info = notes_manager.get_note_info(first_note['id'])
            if note_info:
                print("取得成功:")
                # JSON形式で整形して表示（日本語文字も正しく表示）
                print(json.dumps(note_info, indent=2, ensure_ascii=False))
        
        # 3. Box noteを検索
        print(f"\n3. Box noteを検索 (キーワード: 'test')")
        print("-" * 40)
        # search_notes()メソッドを使用してキーワード検索を実行
        search_results = notes_manager.search_notes('test')
        print(f"検索結果: {len(search_results)}件")
        
        # 検索結果の一覧を表示
        for i, note in enumerate(search_results, 1):
            print(f"  {i}. {note['name']} (ID: {note['id']})")
        
        # 4. Box noteの内容を取得（最初のnoteがある場合）
        if all_notes:
            print(f"\n4. Box noteの内容を取得 (ID: {first_note['id']})")
            print("-" * 40)
            # get_note_content()メソッドを使用してBox noteの内容を取得
            content = notes_manager.get_note_content(first_note['id'])
            if content:
                print("内容取得成功:")
                print(f"内容の長さ: {len(content)} 文字")
                # 内容が長い場合は最初の200文字のみ表示
                print(f"内容の一部: {content[:200]}...")
            else:
                print("内容の取得に失敗しました")
        
        # 5. 特定のフォルダ内のBox noteを取得
        print(f"\n5. 特定のフォルダ内のBox noteを取得 (フォルダID: 0)")
        print("-" * 40)
        # フォルダIDを指定してBox noteを取得（'0'はルートフォルダ）
        folder_notes = notes_manager.get_all_notes('0')
        print(f"ルートフォルダ内のBox note数: {len(folder_notes)}")
        
        # 6. 検索結果の詳細表示
        if search_results:
            print(f"\n6. 検索結果の詳細")
            print("-" * 40)
            # 検索結果の詳細情報を表示
            for i, note in enumerate(search_results, 1):
                print(f"\n検索結果 {i}:")
                print(f"  ID: {note['id']}")
                print(f"  名前: {note['name']}")
                print(f"  サイズ: {note['size']} bytes")
                print(f"  作成日時: {note['created_at']}")
                print(f"  更新日時: {note['modified_at']}")
                if note['parent']:
                    print(f"  親フォルダ: {note['parent']['name']}")
        
    except ValueError as e:
        # 環境変数が設定されていない場合のエラーハンドリング
        print(f"設定エラー: {e}")
        print("env.exampleファイルを参考に.envファイルを作成してください。")
    except Exception as e:
        # 予期しないエラーの場合
        print(f"予期しないエラー: {e}")

def example_api_calls():
    """
    API呼び出しの例
    
    この関数は、より具体的なAPI呼び出しの例を示します。
    実際の使用時に参考になるコード例を含んでいます。
    """
    
    try:
        # BoxNotesManagerのインスタンスを作成
        notes_manager = BoxNotesManager()
        
        print("\n=== API呼び出し例 ===")
        
        # フォルダIDを指定してBox noteを取得
        # 注意: 実際のフォルダIDに変更する必要があります
        folder_id = '123456789'  # 実際のフォルダIDに変更してください
        print(f"\nフォルダID {folder_id} 内のBox noteを取得:")
        # 特定のフォルダIDを指定してBox noteを取得
        folder_notes = notes_manager.get_all_notes(folder_id)
        print(f"見つかったBox note数: {len(folder_notes)}")
        
        # 複数のキーワードで検索
        # 複数のキーワードを使用して検索を実行する例
        search_keywords = ['meeting', 'report', 'project']
        for keyword in search_keywords:
            print(f"\nキーワード '{keyword}' で検索:")
            # 各キーワードで検索を実行
            results = notes_manager.search_notes(keyword)
            print(f"  結果: {len(results)}件")
            # 検索結果のファイル名を表示
            for note in results:
                print(f"    - {note['name']}")
        
    except Exception as e:
        # API呼び出し時のエラーハンドリング
        print(f"API呼び出しエラー: {e}")

# スクリプトが直接実行された場合のみ関数を呼び出す
if __name__ == "__main__":
    # 基本的な使用例を実行
    example_usage()
    # 追加のAPI呼び出し例を実行
    example_api_calls() 