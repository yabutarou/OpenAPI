#!/usr/bin/env python3
"""
BoxからBox noteの情報を取得するスクリプト

このスクリプトは、BoxのクラウドストレージからBox noteファイル（.boxnote）の
情報を取得・管理するためのクラスと関数を提供します。

主な機能:
- Box noteファイルの一覧取得
- 特定のBox noteの詳細情報取得
- Box noteの検索
- Box noteの内容取得
"""

# 標準ライブラリのインポート
import os
import json
# 型ヒントのためのインポート
from typing import List, Dict, Optional
# 環境変数管理のためのインポート
from dotenv import load_dotenv
# Box API SDKのインポート
from boxsdk import OAuth2, Client
from boxsdk.exception import BoxAPIException

# .envファイルから環境変数を読み込み
# これにより、APIキーなどの機密情報を安全に管理できます
load_dotenv()

class BoxNotesManager:
    """
    Box noteの情報を管理するクラス
    
    このクラスは、Box APIを使用してBox noteファイルの情報を取得・管理する
    ためのメソッドを提供します。
    """
    
    def __init__(self):
        """
        初期化メソッド
        
        Box APIクライアントを初期化し、認証情報を設定します。
        必要な環境変数が設定されていない場合はValueErrorを発生させます。
        
        Raises:
            ValueError: 必要な環境変数が設定されていない場合
        """
        # 環境変数からBox API認証情報を取得
        self.client_id = os.getenv('BOX_CLIENT_ID')
        self.client_secret = os.getenv('BOX_CLIENT_SECRET')
        self.access_token = os.getenv('BOX_ACCESS_TOKEN')
        
        # 必要な環境変数がすべて設定されているかチェック
        if not all([self.client_id, self.client_secret, self.access_token]):
            raise ValueError("環境変数が設定されていません。.envファイルを確認してください。")
        
        # Box OAuth2認証オブジェクトを作成
        # これにより、Box APIへの認証が可能になります
        self.oauth = OAuth2(
            client_id=self.client_id,
            client_secret=self.client_secret,
            access_token=self.access_token
        )
        # Box APIクライアントを作成
        # このクライアントを通じてBox APIとの通信を行います
        self.client = Client(self.oauth)
    
    def get_all_notes(self, folder_id: str = '0') -> List[Dict]:
        """
        指定されたフォルダ内のすべてのBox noteを取得
        
        このメソッドは、指定されたフォルダID内のすべてのBox noteファイル（.boxnote）
        を再帰的に検索して取得します。サブフォルダ内のnoteも含めて取得します。
        
        Args:
            folder_id (str): 取得対象のフォルダID（デフォルトは'0'=ルートフォルダ）
            
        Returns:
            List[Dict]: Box noteの情報リスト。各要素はnoteの詳細情報を含む辞書
        """
        notes = []
        
        try:
            # 指定されたフォルダIDのフォルダオブジェクトを取得
            folder = self.client.folder(folder_id=folder_id)
            # フォルダ内のすべてのアイテム（ファイル・フォルダ）を取得
            items = folder.get_items()
            
            # 各アイテムを処理
            for item in items:
                # ファイルで、かつ拡張子が.boxnoteの場合
                if item.type == 'file' and item.name.endswith('.boxnote'):
                    # Box noteの詳細情報を取得
                    note_info = self.get_note_info(item.id)
                    if note_info:
                        notes.append(note_info)
                # フォルダの場合
                elif item.type == 'folder':
                    # サブフォルダ内のnoteも再帰的に取得
                    # これにより、すべてのサブフォルダ内のnoteも取得できます
                    sub_notes = self.get_all_notes(item.id)
                    notes.extend(sub_notes)
                    
        except BoxAPIException as e:
            # Box APIからのエラーの場合
            print(f"Box API エラー: {e}")
        except Exception as e:
            # 予期しないエラーの場合
            print(f"予期しないエラー: {e}")
            
        return notes
    
    def get_note_info(self, note_id: str) -> Optional[Dict]:
        """
        特定のBox noteの詳細情報を取得
        
        このメソッドは、指定されたIDのBox noteファイルの詳細情報を取得します。
        取得される情報には、ファイル名、サイズ、作成日時、更新日時、所有者、
        親フォルダ、パス情報などが含まれます。
        
        Args:
            note_id (str): 取得対象のBox noteのID
            
        Returns:
            Optional[Dict]: Box noteの詳細情報。見つからない場合はNone
        """
        try:
            # 指定されたIDのファイルオブジェクトを取得
            note = self.client.file(note_id).get()
            
            # 日付フィールドの安全な処理
            # Box APIから返される日付オブジェクトをISO形式の文字列に変換
            created_at = None
            modified_at = None
            
            # 作成日時の処理
            if note.created_at:
                if hasattr(note.created_at, 'isoformat'):
                    # datetimeオブジェクトの場合はisoformat()メソッドを使用
                    created_at = note.created_at.isoformat()
                else:
                    # その他の場合は文字列に変換
                    created_at = str(note.created_at)
            
            # 更新日時の処理
            if note.modified_at:
                if hasattr(note.modified_at, 'isoformat'):
                    # datetimeオブジェクトの場合はisoformat()メソッドを使用
                    modified_at = note.modified_at.isoformat()
                else:
                    # その他の場合は文字列に変換
                    modified_at = str(note.modified_at)
            
            # Box noteの詳細情報を辞書形式で構築
            note_info = {
                'id': note.id,  # ファイルID
                'name': note.name,  # ファイル名
                'type': note.type,  # ファイルタイプ
                'size': note.size,  # ファイルサイズ（バイト）
                'created_at': created_at,  # 作成日時
                'modified_at': modified_at,  # 更新日時
                'owned_by': note.owned_by['name'] if note.owned_by else None,  # 所有者名
                'parent': {
                    'id': note.parent['id'],
                    'name': note.parent['name']
                } if note.parent else None,  # 親フォルダ情報
                'path_collection': self._get_path_collection(note.path_collection),  # パス情報
                'shared_link': note.shared_link if hasattr(note, 'shared_link') else None  # 共有リンク
            }
            
            return note_info
            
        except BoxAPIException as e:
            # Box APIからのエラーの場合
            print(f"Box note取得エラー (ID: {note_id}): {e}")
            return None
        except Exception as e:
            # 予期しないエラーの場合
            print(f"予期しないエラー (ID: {note_id}): {e}")
            return None
    
    def _get_path_collection(self, path_collection) -> List[Dict]:
        """
        パスコレクションの情報を取得（プライベートメソッド）
        
        このメソッドは、Box noteファイルのパス情報を整理して返します。
        パス情報には、ルートフォルダから現在のファイルまでの
        すべてのフォルダの情報が含まれます。
        
        Args:
            path_collection: Box APIから返されるパスコレクションオブジェクト
            
        Returns:
            List[Dict]: パス情報のリスト。各要素はフォルダの情報を含む辞書
        """
        if not path_collection:
            return []
        
        paths = []
        # パスコレクション内の各エントリを処理
        for entry in path_collection['entries']:
            paths.append({
                'id': entry['id'],  # フォルダID
                'name': entry['name'],  # フォルダ名
                'type': entry['type']  # タイプ（通常は'folder'）
            })
        
        return paths
    
    def search_notes(self, query: str) -> List[Dict]:
        """
        キーワードでBox noteを検索
        
        このメソッドは、指定されたキーワードでBox noteファイルを検索します。
        Box APIの検索機能を使用して、ファイル名や内容にキーワードが含まれる
        Box noteファイルを検索します。
        
        Args:
            query (str): 検索クエリ（キーワード）
            
        Returns:
            List[Dict]: 検索結果のBox noteリスト。各要素はnoteの詳細情報を含む辞書
        """
        notes = []
        
        try:
            # Box APIの検索クエリを構築
            # 指定されたキーワードを含み、ファイルタイプで、.boxnote拡張子を持つファイルを検索
            search_query = f'"{query}" AND type:file AND name:*.boxnote'
            # Box APIを使用して検索を実行
            search_results = self.client.search().query(search_query)
            # 検索結果を処理
            for item in search_results:
                # 検索結果がファイルで、かつ.boxnote拡張子を持つ場合
                if item.type == 'file' and item.name.endswith('.boxnote'):
                    # Box noteの詳細情報を取得
                    note_info = self.get_note_info(item.id)
                    if note_info:
                        notes.append(note_info)
                        
        except BoxAPIException as e:
            # Box APIからのエラーの場合
            print(f"検索エラー: {e}")
        except Exception as e:
            # 予期しないエラーの場合
            print(f"予期しないエラー: {e}")
            
        return notes
    
    def get_note_content(self, note_id: str) -> Optional[str]:
        """
        Box noteの内容を取得（可能な場合）
        
        このメソッドは、指定されたIDのBox noteファイルの内容（テキスト）を取得します。
        ただし、Box noteファイルの内容取得は、Box APIの制限により
        必ずしもすべてのファイルで可能とは限りません。
        
        Args:
            note_id (str): 取得対象のBox noteのID
            
        Returns:
            Optional[str]: Box noteの内容（テキスト）。取得できない場合はNone
        """
        try:
            # Box noteファイルの内容を取得
            # content()メソッドはファイルのバイトデータを返すため、UTF-8でデコード
            note_content = self.client.file(note_id).content()
            return note_content.decode('utf-8')
            
        except BoxAPIException as e:
            # Box APIからのエラーの場合
            print(f"Box note内容取得エラー (ID: {note_id}): {e}")
            return None
        except Exception as e:
            # 予期しないエラーの場合
            print(f"予期しないエラー (ID: {note_id}): {e}")
            return None

def main():
    """
    メイン関数
    
    この関数は、スクリプトが直接実行された場合に呼び出されます。
    BoxNotesManagerクラスの使用例を示し、実際のBox note情報を取得して
    コンソールに表示します。
    """
    try:
        # BoxNotesManagerのインスタンスを作成
        notes_manager = BoxNotesManager()
        
        print("=== Box Notes 情報取得 ===")
        
        # すべてのBox noteを取得
        print("\n1. すべてのBox noteを取得中...")
        all_notes = notes_manager.get_all_notes()
        
        if all_notes:
            print(f"見つかったBox note数: {len(all_notes)}")
            # 各Box noteの情報を表示
            for i, note in enumerate(all_notes, 1):
                print(f"\n--- Box Note {i} ---")
                print(f"ID: {note['id']}")
                print(f"名前: {note['name']}")
                print(f"サイズ: {note['size']} bytes")
                print(f"作成日時: {note['created_at']}")
                print(f"更新日時: {note['modified_at']}")
                print(f"所有者: {note['owned_by']}")
                if note['parent']:
                    print(f"親フォルダ: {note['parent']['name']} (ID: {note['parent']['id']})")
        else:
            print("Box noteが見つかりませんでした。")
        
        # 検索例
        print("\n2. 検索例（'test'で検索）...")
        search_results = notes_manager.search_notes('テスト')
        if search_results:
            print(f"検索結果: {len(search_results)}件")
            for note in search_results:
                print(f"- {note['name']} (ID: {note['id']})")
        else:
            print("検索結果が見つかりませんでした。")
            
    except ValueError as e:
        # 環境変数が設定されていない場合のエラーハンドリング
        print(f"設定エラー: {e}")
        print("env.exampleファイルを参考に.envファイルを作成してください。")
    except Exception as e:
        # 予期しないエラーの場合
        print(f"予期しないエラー: {e}")

# スクリプトが直接実行された場合のみmain()関数を呼び出す
if __name__ == "__main__":
    main() 