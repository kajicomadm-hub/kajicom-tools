#!/usr/bin/env python3
"""
アプリリリース告知投稿スクリプト
通常のpost_index.jsonとは別管理
"""
import json
import time
import subprocess
import urllib.parse
from datetime import date
from pathlib import Path
from app_posts import APP_POSTS

APP_INDEX_FILE = Path(__file__).parent / "app_post_index.json"
LOG_FILE = Path(__file__).parent / "post_log.txt"

def log(msg):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {msg}"
    print(line)
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")

def get_today_app_post():
    if APP_INDEX_FILE.exists():
        with open(APP_INDEX_FILE) as f:
            data = json.load(f)
        if data.get("last_date") == str(date.today()):
            log("アプリ告知：今日はすでに投稿済み")
            return None, None
        index = (data.get("last_index", -1) + 1) % len(APP_POSTS)
    else:
        index = 0
    return index, APP_POSTS[index]

def save_app_index(index):
    with open(APP_INDEX_FILE, "w") as f:
        json.dump({"last_date": str(date.today()), "last_index": index}, f)

def post_via_applescript(text):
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
    log("Chromeでアプリ告知ツイート画面を開きました")
    time.sleep(4)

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
        log("✅ アプリ告知投稿完了")
        return True
    else:
        log("⚠️ 手動でクリックしてください")
        return False

def main():
    log("=== アプリリリース告知投稿 ===")
    index, text = get_today_app_post()
    if text is None:
        return
    log(f"アプリ告知 {index + 1}/{len(APP_POSTS)}: Day{index+1}")
    success = post_via_applescript(text)
    if success:
        save_app_index(index)

if __name__ == "__main__":
    main()
