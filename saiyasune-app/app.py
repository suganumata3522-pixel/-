"""最安値まとめ検索 の起動スクリプト。

    python app.py

で起動し、ブラウザで http://127.0.0.1:5080 を開く(自動で開きます)。
"""
import os

from saiyasune import create_app

PORT = int(os.environ.get("SAIYASUNE_PORT", "5080"))

app = create_app()

if __name__ == "__main__":
    debug = os.environ.get("SAIYASUNE_DEBUG") == "1"
    if not debug and os.environ.get("SAIYASUNE_NO_BROWSER") != "1":
        import threading
        import webbrowser
        threading.Timer(1.5, lambda: webbrowser.open(f"http://127.0.0.1:{PORT}")).start()
    # 自分のパソコンからだけアクセスできるようにする(127.0.0.1)
    app.run(host="127.0.0.1", port=PORT, debug=debug, threaded=True)
