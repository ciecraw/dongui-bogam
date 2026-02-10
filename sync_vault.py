#!/usr/bin/env python3
"""
옵시디언 볼트 → Hugo content 동기화 스크립트
- .obsidian, 템플렛 폴더 제외
- 프론트매터에 title, date 자동 추가
"""

import os
import shutil
import re
from pathlib import Path
from datetime import datetime

VAULT_DIR = Path(os.path.expanduser("~/My Drive/동의보감"))
HUGO_CONTENT = Path(os.path.expanduser("~/Downloads/files/my-blog/content/posts"))

EXCLUDE_DIRS = {".obsidian", "템플렛"}

def extract_title_from_filename(filename: str) -> str:
    """파일명에서 제목 추출 (확장자 제거)"""
    return filename.replace(".md", "")

def process_frontmatter(content: str, filename: str, file_mtime: float) -> str:
    """프론트매터에 title, date 추가"""
    date_str = datetime.fromtimestamp(file_mtime).strftime("%Y-%m-%dT%H:%M:%S+09:00")
    title = extract_title_from_filename(filename)
    
    # 기존 프론트매터가 있는 경우
    fm_pattern = re.compile(r'^---\s*\n(.*?)\n---\s*\n', re.DOTALL)
    match = fm_pattern.match(content)
    
    if match:
        existing_fm = match.group(1)
        # title이 없으면 추가
        if not re.search(r'^title\s*:', existing_fm, re.MULTILINE):
            existing_fm = f'title: "{title}"\n' + existing_fm
        # date가 없으면 추가
        if not re.search(r'^date\s*:', existing_fm, re.MULTILINE):
            existing_fm = existing_fm + f'\ndate: {date_str}'
        
        return f'---\n{existing_fm}\n---\n' + content[match.end():]
    else:
        # 프론트매터가 없는 경우 새로 생성
        new_fm = f'---\ntitle: "{title}"\ndate: {date_str}\n---\n'
        return new_fm + content

def sync():
    # content/posts 폴더 초기화
    if HUGO_CONTENT.exists():
        shutil.rmtree(HUGO_CONTENT)
    HUGO_CONTENT.mkdir(parents=True, exist_ok=True)
    
    count = 0
    
    for root, dirs, files in os.walk(VAULT_DIR):
        # 제외할 폴더 건너뛰기
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        
        rel_root = Path(root).relative_to(VAULT_DIR)
        
        for f in files:
            if not f.endswith(".md"):
                continue
            
            src = Path(root) / f
            
            # Hugo content 내 대상 경로 (폴더 구조 유지)
            if str(rel_root) == ".":
                dest_dir = HUGO_CONTENT
            else:
                dest_dir = HUGO_CONTENT / rel_root
            
            dest_dir.mkdir(parents=True, exist_ok=True)
            dest = dest_dir / f
            
            # 파일 읽기 & 프론트매터 처리
            content = src.read_text(encoding="utf-8")
            file_mtime = src.stat().st_mtime
            processed = process_frontmatter(content, f, file_mtime)
            
            dest.write_text(processed, encoding="utf-8")
            count += 1
    
    print(f"✅ {count}개 노트를 동기화했습니다 → {HUGO_CONTENT}")

if __name__ == "__main__":
    sync()
