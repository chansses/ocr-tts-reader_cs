#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OCR-TTS 시스템 (간단한 콘솔 버전)
VSCode에서 쉽게 실행할 수 있는 버전
"""

import cv2
import pytesseract
import numpy as np
import pyttsx3
from gtts import gTTS
import os
import sys
from pathlib import Path

class SimpleOCRTTS:
    def __init__(self):
        self.tts_engine = None
        self.init_tts()
    
    def init_tts(self):
        """TTS 엔진 초기화"""
        try:
            self.tts_engine = pyttsx3.init()
            voices = self.tts_engine.getProperty('voices')
            
            # 한국어 음성 찾기
            for voice in voices:
                if 'korean' in voice.name.lower() or 'ko' in voice.id.lower():
                    self.tts_engine.setProperty('voice', voice.id)
                    break
            
            self.tts_engine.setProperty('rate', 180)
            self.tts_engine.setProperty('volume', 0.8)
            print("✅ TTS 엔진 초기화 완료")
            
        except Exception as e:
            print(f"⚠️ TTS 엔진 초기화 실패: {e}")
            self.tts_engine = None
    
    def preprocess_image(self, image_path, large_text_mode=True):
        """이미지 전처리 - 큰 글자 인식 최적화"""
        print(f"📷 이미지 로드 중: {image_path}")
        
        # 이미지 읽기
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"이미지를 읽을 수 없습니다: {image_path}")
        
        # 이미지 크기 확대 (큰 글자 모드에 따라)
        height, width = image.shape[:2]
        if large_text_mode:
            scale_factor = 4  # 큰 글자 모드: 4배 확대
        else:
            scale_factor = 3  # 일반 모드: 3배 확대
            
        new_width = width * scale_factor
        new_height = height * scale_factor
        resized = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
        
        # 그레이스케일 변환
        gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
        
        # 노이즈 제거 (가우시안 블러) - 더 강하게
        denoised = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # 큰 글자 모드에 따른 이진화 방법 선택
        if large_text_mode:
            # 큰 글자 모드: OTSU 이진화 사용 (SCHOOL BUS 같은 대형 텍스트에 효과적)
            _, binary = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        else:
            # 일반 모드: CLAHE + 적응형 이진화
            clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
            enhanced = clahe.apply(denoised)
            binary = cv2.adaptiveThreshold(enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                         cv2.THRESH_BINARY, 11, 2)
        
        # 모폴로지 연산으로 텍스트 연결
        kernel = np.ones((2,2), np.uint8)
        morph = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        
        print("✅ 이미지 전처리 완료 (큰 글자 최적화)")
        return morph
    
    def extract_text(self, image_path, language="kor+eng", large_text_mode=True):
        """OCR을 사용하여 텍스트 추출 - 큰 글자 최적화"""
        print(f"🔍 텍스트 추출 시작 (언어: {language}, 큰 글자 모드: {large_text_mode})")
        
        # 이미지 전처리
        processed_image = self.preprocess_image(image_path, large_text_mode)
        
        # OCR 설정 - 큰 글자 모드에 따라 조정
        if large_text_mode:
            # 큰 글자 모드: 영어만으로 시도 (SCHOOL BUS 같은 대형 영어 텍스트)
            config = "--oem 3 --psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
            # 영어로 먼저 시도
            text = pytesseract.image_to_string(processed_image, lang='eng', config=config)
            
            # 영어로 인식이 안되면 한국어+영어로 시도
            if not any(keyword in text.upper() for keyword in ['SCHOOL', 'BUS', 'EMERGENCY', 'EXIT']):
                config = "--oem 3 --psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789가-힣ㄱ-ㅎㅏ-ㅣ"
                text = pytesseract.image_to_string(processed_image, lang=language, config=config)
        else:
            # 일반 모드
            config = "--oem 3 --psm 6"
            text = pytesseract.image_to_string(processed_image, lang=language, config=config)
        
        # 텍스트 정리 및 필터링 - 큰 글자 모드에서는 더 엄격하게
        cleaned_lines = []
        for line in text.split('\n'):
            line = line.strip()
            
            # 큰 글자 모드에서는 의미있는 단어만 필터링
            if large_text_mode:
                # SCHOOL BUS, EMERGENCY EXIT 같은 키워드가 포함된 라인만 우선 선택
                important_keywords = ['SCHOOL', 'BUS', 'EMERGENCY', 'EXIT', 'school', 'bus', 'emergency', 'exit']
                if any(keyword in line.upper() for keyword in important_keywords):
                    cleaned_lines.append(line)
                    continue
                
                # 그 외에는 길이가 5자 이상이고 의미있는 텍스트만
                if len(line) >= 5 and not line.isdigit():
                    import re
                    line = re.sub(r'[^\w\s가-힣]', '', line)
                    if line.strip() and len(line.strip()) >= 5:
                        cleaned_lines.append(line)
            else:
                # 일반 모드: 기존 필터링
                if len(line) >= 2 and not line.isdigit() and len(line) > 1:
                    import re
                    line = re.sub(r'[^\w\s가-힣]', '', line)
                    if line.strip():
                        cleaned_lines.append(line)
        
        cleaned_text = '\n'.join(cleaned_lines)
        
        print(f"✅ 텍스트 추출 완료 ({len(cleaned_text)} 문자)")
        return cleaned_text
    
    def speak_text(self, text):
        """로컬 TTS로 텍스트 읽기"""
        if not text:
            print("⚠️ 읽을 텍스트가 없습니다.")
            return
        
        if self.tts_engine is None:
            print("⚠️ TTS 엔진을 사용할 수 없습니다.")
            return
        
        try:
            print("🔊 음성 재생 중...")
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
            print("✅ 음성 재생 완료")
            
        except Exception as e:
            print(f"❌ 음성 재생 실패: {e}")
    
    def save_audio(self, text, output_path="output.mp3"):
        """Google TTS로 음성 파일 생성"""
        if not text:
            print("⚠️ 저장할 텍스트가 없습니다.")
            return
        
        try:
            print("🌐 Google TTS로 음성 파일 생성 중...")
            tts = gTTS(text=text, lang='ko')
            tts.save(output_path)
            print(f"✅ 음성 파일 저장됨: {output_path}")
            
        except Exception as e:
            print(f"❌ 음성 파일 생성 실패: {e}")
    
    def process_image_file(self, image_path, save_audio=True, speak=True):
        """이미지 파일 전체 처리"""
        try:
            # 이미지 경로 확인
            if not os.path.exists(image_path):
                print(f"❌ 이미지 파일을 찾을 수 없습니다: {image_path}")
                return
            
            print(f"\n🚀 OCR-TTS 처리 시작: {os.path.basename(image_path)}")
            print("=" * 50)
            
            # 텍스트 추출
            extracted_text = self.extract_text(image_path)
            
            if not extracted_text:
                print("⚠️ 추출된 텍스트가 없습니다.")
                return
            
            # 추출된 텍스트 출력
            print(f"\n📝 추출된 텍스트:")
            print("-" * 30)
            print(extracted_text)
            print("-" * 30)
            
            # 음성 재생
            if speak:
                self.speak_text(extracted_text)
            
            # 음성 파일 저장
            if save_audio:
                base_name = Path(image_path).stem
                audio_path = f"{base_name}_tts.mp3"
                self.save_audio(extracted_text, audio_path)
            
            print("\n✅ 처리 완료!")
            
        except Exception as e:
            print(f"❌ 처리 중 오류 발생: {e}")

def main():
    """메인 함수"""
    print("🔍 OCR-TTS 텍스트 음성 안내 시스템")
    print("=" * 40)
    
    ocr_tts = SimpleOCRTTS()
    
    if len(sys.argv) > 1:
        # 명령행 인수로 이미지 경로가 제공된 경우
        image_path = sys.argv[1]
        ocr_tts.process_image_file(image_path)
    else:
        # 대화형 모드
        while True:
            print("\n옵션을 선택하세요:")
            print("1. 이미지 파일 처리")
            print("2. 웹캠으로 촬영")
            print("3. 종료")
            
            choice = input("\n선택 (1-3): ").strip()
            
            if choice == "1":
                image_path = input("이미지 파일 경로를 입력하세요: ").strip()
                if image_path:
                    ocr_tts.process_image_file(image_path)
            
            elif choice == "2":
                # 웹캠 캡처
                try:
                    cap = cv2.VideoCapture(0)
                    if not cap.isOpened():
                        print("❌ 웹캠을 열 수 없습니다.")
                        continue
                    
                    print("웹캠이 활성화되었습니다. Enter를 눌러 촬영하세요...")
                    input()
                    
                    ret, frame = cap.read()
                    if ret:
                        # 임시 파일로 저장
                        temp_path = "temp_webcam.jpg"
                        cv2.imwrite(temp_path, frame)
                        cap.release()
                        
                        print("📷 웹캠 촬영 완료")
                        ocr_tts.process_image_file(temp_path)
                        
                        # 임시 파일 삭제
                        if os.path.exists(temp_path):
                            os.remove(temp_path)
                    else:
                        print("❌ 웹캠에서 이미지를 캡처할 수 없습니다.")
                        cap.release()
                
                except Exception as e:
                    print(f"❌ 웹캠 오류: {e}")
            
            elif choice == "3":
                print("👋 프로그램을 종료합니다.")
                break
            
            else:
                print("❌ 잘못된 선택입니다. 1-3 중에서 선택하세요.")

if __name__ == "__main__":
    main()