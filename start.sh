#!/bin/bash
# 동의보감 블로그 — 자동 동기화 + Hugo 서버 실행
# 사용법: ./start.sh

BLOG_DIR="$HOME/Downloads/files/my-blog"
VAULT_DIR="$HOME/My Drive/동의보감"

cd "$BLOG_DIR"

echo "🔄 초기 동기화 중..."
python3 sync_vault.py

echo "👀 옵시디언 볼트 감시 시작: $VAULT_DIR"
echo "🌐 Hugo 서버 시작: http://localhost:1313/"
echo ""
echo "옵시디언에서 글을 수정하면 자동으로 블로그에 반영됩니다."
echo "종료하려면 Ctrl+C를 누르세요."
echo ""

# Hugo 서버를 백그라운드로 실행
hugo server --buildDrafts --port 1313 &
HUGO_PID=$!

# fswatch로 볼트 변경 감시 → 변경 감지 시 sync_vault.py 실행
fswatch -o -e "\.obsidian" -e "템플렛" --latency 2 "$VAULT_DIR" | while read count; do
  echo "$(date '+%H:%M:%S') 📝 변경 감지 — 동기화 중..."
  python3 sync_vault.py
  echo "$(date '+%H:%M:%S') ✅ 동기화 완료"
done

# Ctrl+C 시 Hugo 서버도 함께 종료
trap "kill $HUGO_PID 2>/dev/null; exit" INT TERM
wait
