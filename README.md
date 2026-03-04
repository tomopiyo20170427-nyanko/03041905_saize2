"""
サイゼリヤ セルフオーダーアプリ
================================

【ローカル実行（VS Code）】
    python main.py
    → http://localhost:5000 でブラウザが自動で開きます

【Railway デプロイ時】
    Procfile / railway.json の設定により gunicorn が自動で起動します
    main.py を直接使う必要はありません

終了: Ctrl+C
"""

import os
import sys
import threading
import time
import webbrowser

# カレントディレクトリをスクリプトの場所に固定（VS Code の作業ディレクトリに依存しない）
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from app import create_app

PORT = int(os.environ.get("PORT", 5000))
HOST = "127.0.0.1"   # ローカル専用（外部公開しない）


def open_browser():
    """サーバー起動後にブラウザを自動で開く"""
    time.sleep(1.2)
    webbrowser.open(f"http://{HOST}:{PORT}/")


def main():
    app = create_app()

    print("=" * 52)
    print("  🍝 サイゼリヤ セルフオーダーアプリ")
    print("=" * 52)
    print(f"  サーバー起動中 → http://{HOST}:{PORT}/")
    print("  ブラウザが自動で開きます...")
    print("  終了するには Ctrl+C を押してください")
    print("=" * 52)

    # ブラウザを別スレッドで開く（メインスレッドはFlaskに渡す）
    threading.Thread(target=open_browser, daemon=True).start()

    try:
        app.run(host=HOST, port=PORT, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        print("\nサーバーを終了しました。")
        sys.exit(0)


if __name__ == "__main__":
    main()
