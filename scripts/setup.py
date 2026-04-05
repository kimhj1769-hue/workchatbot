#!/usr/bin/env python3
"""
WorkChatBot 초기 설정 스크립트
- 환경변수 파일 생성
- 의존성 설치
- 기본 디렉토리 생성
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

# 색상 출력
class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    RESET = '\033[0m'

def print_header(text):
    print(f"\n{Colors.BLUE}{'='*60}{Colors.RESET}")
    print(f"{Colors.BLUE}{text}{Colors.RESET}")
    print(f"{Colors.BLUE}{'='*60}{Colors.RESET}\n")

def print_success(text):
    print(f"{Colors.GREEN}✓ {text}{Colors.RESET}")

def print_warning(text):
    print(f"{Colors.YELLOW}⚠ {text}{Colors.RESET}")

def print_error(text):
    print(f"{Colors.RED}✗ {text}{Colors.RESET}")

def run_command(cmd, description=None):
    """명령 실행"""
    if description:
        print(f"{Colors.BLUE}→ {description}...{Colors.RESET}")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print_error(f"Command failed: {cmd}")
        if e.stderr:
            print(e.stderr)
        return False

def main():
    print_header("WorkChatBot 초기 설정")

    # 프로젝트 루트 경로
    project_root = Path(__file__).parent.parent

    # 1. .env 파일 생성
    print_header("Step 1: 환경변수 설정")

    env_file = project_root / ".env"
    env_example = project_root / ".env.example"

    if env_file.exists():
        print_warning(".env 파일이 이미 존재합니다.")
        response = input("덮어쓰시겠습니까? (y/n): ").lower()
        if response != 'y':
            print("건너뜀")
        else:
            shutil.copy(env_example, env_file)
            print_success(".env 파일 생성 완료")
    else:
        shutil.copy(env_example, env_file)
        print_success(".env 파일 생성 완료")

    # API 키 입력
    print("\n필수 설정:")
    api_key = input(f"{Colors.YELLOW}ANTHROPIC_API_KEY 입력 (또는 Enter로 건너뜀): {Colors.RESET}").strip()

    if api_key:
        # .env 파일 수정
        with open(env_file, 'r', encoding='utf-8') as f:
            content = f.read()

        content = content.replace(
            "ANTHROPIC_API_KEY=your_api_key",
            f"ANTHROPIC_API_KEY={api_key}"
        )

        with open(env_file, 'w', encoding='utf-8') as f:
            f.write(content)

        print_success("API 키 설정 완료")
    else:
        print_warning("API 키를 나중에 .env 파일에 설정하세요")

    # 2. 데이터 디렉토리 생성
    print_header("Step 2: 디렉토리 생성")

    directories = [
        project_root / "data",
        project_root / "chroma_db",
        project_root / "logs",
    ]

    for dir_path in directories:
        dir_path.mkdir(exist_ok=True)
        print_success(f"디렉토리 생성: {dir_path.name}")

    # 3. 의존성 설치
    print_header("Step 3: 의존성 설치")

    requirements_file = project_root / "requirements.txt"

    if requirements_file.exists():
        response = input(f"{Colors.YELLOW}의존성을 설치하시겠습니까? (y/n): {Colors.RESET}").lower()
        if response == 'y':
            if run_command(f"pip install -r {requirements_file}", "의존성 설치"):
                print_success("의존성 설치 완료")
            else:
                print_error("의존성 설치 실패")
        else:
            print("건너뜀")
    else:
        print_error("requirements.txt를 찾을 수 없습니다")

    # 4. 완료 메시지
    print_header("설정 완료! 🎉")

    print(f"""
다음 단계:

{Colors.BLUE}1. 백엔드 실행 (터미널 1):{Colors.RESET}
   python -m uvicorn backend.main:app --reload --port 8000

{Colors.BLUE}2. 프론트엔드 실행 (터미널 2):{Colors.RESET}
   streamlit run frontend/streamlit/app.py --server.port 8501

{Colors.BLUE}3. 브라우저 접속:{Colors.RESET}
   - API: http://localhost:8000/docs
   - UI: http://localhost:8501

{Colors.YELLOW}팁:{Colors.RESET}
   - .env 파일을 수정하여 ANTHROPIC_API_KEY를 설정하세요
   - 로컬 ./data 폴더에 파일을 추가하면 자동으로 인덱싱됩니다
   - 문제가 있으면 README.md를 참고하세요
    """)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}설정이 취소되었습니다.{Colors.RESET}")
        sys.exit(0)
    except Exception as e:
        print_error(f"오류: {e}")
        sys.exit(1)
