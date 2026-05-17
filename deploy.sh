#!/bin/bash
# KAJICOM GitHub Pages デプロイスクリプト
# 使い方: bash deploy.sh

set -e

REPO="kajicom-tools"
GITHUB_USER="kajicom-adm"  # ★ GitHubユーザー名に変更してください

echo "🚀 KAJICOM デプロイ開始..."

cd /Users/ak/KAJICOM

# gh CLIでリポジトリ作成（初回のみ）
if ! git remote get-url origin &>/dev/null; then
    echo "📦 GitHubリポジトリを作成中..."
    gh repo create "$REPO" --public --description "KAJICOM 節約・ポイ活 無料ツール集" 2>/dev/null || true
    git remote add origin "git@github.com:$GITHUB_USER/$REPO.git"
fi

# appsフォルダをgh-pagesブランチにデプロイ
git add apps/
git commit -m "deploy: apps update $(date '+%Y-%m-%d %H:%M')" 2>/dev/null || true

# gh-pagesブランチにappsの中身を展開
git subtree push --prefix apps origin gh-pages 2>/dev/null || {
    # 初回はブランチ作成から
    git checkout -b gh-pages 2>/dev/null || git checkout gh-pages
    git push origin gh-pages --force
    git checkout main 2>/dev/null || git checkout master
}

echo ""
echo "✅ デプロイ完了！"
echo "🌐 URL: https://$GITHUB_USER.github.io/$REPO/"
echo ""
echo "Day 1: https://$GITHUB_USER.github.io/$REPO/day1-simulator/"
echo "Day 2: https://$GITHUB_USER.github.io/$REPO/day2-pointcalc/"
echo "Day 3: https://$GITHUB_USER.github.io/$REPO/day3-fixed-cost/"
echo "Day 4: https://$GITHUB_USER.github.io/$REPO/day4-mnp-timing/"
echo "Day 5: https://$GITHUB_USER.github.io/$REPO/day5-air-check/"
echo "Day 6: https://$GITHUB_USER.github.io/$REPO/day6-creditcard/"
echo "Day 7: https://$GITHUB_USER.github.io/$REPO/day7-roadmap/"
