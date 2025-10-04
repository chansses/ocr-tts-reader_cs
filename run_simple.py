#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OCR-TTS 간단한 버전 실행 스크립트
"""

import sys
import os

def main():
    """간단한 버전 실행"""
    print("🔍 OCR-TTS 간단한 버전을 시작합니다...")
    
    try:
        from ocr_tts_simple import main as simple_main
        simple_main()
    except ImportError as e:
        print(f"❌ 모듈 임포트 오류: {e}")
        print("필요한 패키지가 설치되어 있는지 확인하세요:")
        print("pip install -r requirements.txt")
    except Exception as e:
        print(f"❌ 실행 오류: {e}")

if __name__ == "__main__":
    main()