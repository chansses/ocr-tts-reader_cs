#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OCR-TTS GUI 실행 스크립트
VSCode에서 쉽게 실행할 수 있는 간단한 실행기
"""

import sys
import os
from pathlib import Path

def main():
    """GUI 버전 실행"""
    print("🔍 OCR-TTS GUI 시스템을 시작합니다...")
    
    # GUI 모듈 임포트 및 실행
    try:
        from ocr_tts_gui import main as gui_main
        gui_main()
    except ImportError as e:
        print(f"❌ 모듈 임포트 오류: {e}")
        print("필요한 패키지가 설치되어 있는지 확인하세요:")
        print("pip install -r requirements.txt")
    except Exception as e:
        print(f"❌ 실행 오류: {e}")

if __name__ == "__main__":
    main()