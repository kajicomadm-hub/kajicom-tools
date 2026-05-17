#!/usr/bin/env python3
"""
KAJICOM X自動投稿スクリプト（Selenium版）
既存のChromeログイン状態を使って毎日自動投稿します
"""

import json
import time
import subprocess
from datetime import date
from pathlib import Path
from posts import POSTS

INDEX_FILE = Path(__file__).parent / "post_index.json"
LOG_FILE = Path(__file__).parent / "post_log.txt"

def log(msg):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {msg}"
    print(line)
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")

def get_today_post():
    """今日投稿すべきコンテンツを取得"""
    if INDEX_FILE.exists():
        with open(INDEX_FILE) as f:
            data = json.load(f)
        if data.get("last_date") == str(date.today()):
            log("今日はすでに投稿済みです")
            return None, None
        index = (data.get("last_index", -1) + 1) % len(POSTS)
    else:
        index = 0
    return index, POSTS[index]

def save_index(index):
    with open(INDEX_FILE, "w") as f:
        json.dump({"last_date": str(date.today()), "last_index": index}, f)

def post_via_applescript(text):
    """AppleScriptでChromeを操作してXに投稿"""
    # URL intentで投稿ページを開く
    import urllib.parse
    encoded = urllib.parse.quote(text)
    url = f"https://x.com/intent/post?text={encoded}"

    script = f'''
    tell application "Google Chrome"
        activate
        set newTab to make new tab at end of tabs of front window
        set URL of newTab to "{url}"
        delay 3
    end tell
    '''
    subprocess.run(["osascript", "-e", script])
    log("Chromeでツイート画面を開きました")
    time.sleep(4)

    # 投稿ボタンをクリック
    click_script = '''
    tell application "Google Chrome"
        activate
        delay 1
        execute front window's active tab javascript "
            var btns = document.querySelectorAll('[data-testid=tweetButton]');
            if (btns.length > 0) { btns[0].click(); true; } else { false; }
        "
    end tell
    '''
    result = subprocess.run(["osascript", "-e", click_script], capture_output=True, text=True)
    if "true" in result.stdout:
        log("✅ 投稿ボタンをクリックしました")
        return True
    else:
        log("⚠️ 投稿ボタンが見つかりませんでした（手動でクリックしてください）")
        return False

def main():
    log("=== KAJICOM 自動投稿開始 ===")
    index, text = get_today_post()
    if text is None:
        return

    log(f"投稿 {index + 1}/{len(POSTS)}: {text[:40]}...")
    success = post_via_applescript(text)
    if success:
        save_index(index)
        log("✅ 投稿完了！")
    else:
        log("手動で投稿ボタンを押してください")

if __name__ == "__main__":
    main()
