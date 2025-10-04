#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OCR-TTS 시스템 (VSCode용 GUI 버전)
시각장애인을 위한 텍스트 음성 안내 시스템
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import cv2
import pytesseract
import numpy as np
from PIL import Image, ImageTk
import pyttsx3
from gtts import gTTS
import os
import threading
import tempfile
import pygame
from datetime import datetime

class OCRTTSApp:
    def __init__(self, root):
        self.root = root
        self.root.title("OCR-TTS 텍스트 음성 안내 시스템")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f0f0')
        
        # 변수 초기화
        self.current_image = None
        self.processed_image = None
        self.extracted_text = ""
        self.tts_engine = None
        self.audio_file = None
        
        # TTS 엔진 초기화
        self.init_tts_engine()
        
        # GUI 구성
        self.setup_gui()
        
        # pygame 초기화 (음성 재생용)
        try:
            pygame.mixer.init()
        except:
            print("pygame mixer 초기화 실패 - 음성 재생 기능이 제한될 수 있습니다.")
    
    def init_tts_engine(self):
        """TTS 엔진 초기화"""
        try:
            self.tts_engine = pyttsx3.init()
            voices = self.tts_engine.getProperty('voices')
            
            # 한국어 음성 찾기
            for voice in voices:
                if 'korean' in voice.name.lower() or 'ko' in voice.id.lower():
                    self.tts_engine.setProperty('voice', voice.id)
                    break
            
            self.tts_engine.setProperty('rate', 180)  # 말하기 속도
            self.tts_engine.setProperty('volume', 0.8)  # 볼륨
            
        except Exception as e:
            print(f"TTS 엔진 초기화 오류: {e}")
            self.tts_engine = None
    
    def setup_gui(self):
        """GUI 구성"""
        # 메인 프레임
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 제목
        title_label = ttk.Label(main_frame, text="🔍 OCR-TTS 텍스트 음성 안내 시스템", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # 왼쪽 패널 - 이미지 표시
        left_frame = ttk.LabelFrame(main_frame, text="이미지 미리보기", padding="10")
        left_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        # 이미지 라벨
        self.image_label = ttk.Label(left_frame, text="이미지를 업로드하세요", 
                                    background='white', relief='sunken')
        self.image_label.grid(row=0, column=0, padx=5, pady=5)
        
        # 이미지 업로드 버튼
        upload_btn = ttk.Button(left_frame, text="📁 이미지 선택", 
                               command=self.load_image)
        upload_btn.grid(row=1, column=0, pady=5)
        
        # 웹캠 버튼
        webcam_btn = ttk.Button(left_frame, text="📷 웹캠으로 촬영", 
                               command=self.capture_from_webcam)
        webcam_btn.grid(row=2, column=0, pady=5)
        
        # 오른쪽 패널 - 텍스트 및 제어
        right_frame = ttk.LabelFrame(main_frame, text="텍스트 인식 및 음성 변환", padding="10")
        right_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # OCR 실행 버튼
        ocr_btn = ttk.Button(right_frame, text="🔍 텍스트 추출", 
                            command=self.extract_text)
        ocr_btn.grid(row=0, column=0, columnspan=2, pady=(0, 10), sticky=(tk.W, tk.E))
        
        # 추출된 텍스트 표시
        text_label = ttk.Label(right_frame, text="추출된 텍스트:")
        text_label.grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(0, 5))
        
        self.text_display = scrolledtext.ScrolledText(right_frame, height=8, width=50)
        self.text_display.grid(row=2, column=0, columnspan=2, pady=(0, 10), sticky=(tk.W, tk.E))
        
        # TTS 제어 버튼들
        tts_frame = ttk.Frame(right_frame)
        tts_frame.grid(row=3, column=0, columnspan=2, pady=10, sticky=(tk.W, tk.E))
        
        # 로컬 TTS 버튼
        local_tts_btn = ttk.Button(tts_frame, text="🔊 로컬 음성 재생", 
                                  command=self.play_local_tts)
        local_tts_btn.grid(row=0, column=0, padx=(0, 5))
        
        # Google TTS 버튼
        google_tts_btn = ttk.Button(tts_frame, text="🌐 Google 음성 재생", 
                                   command=self.play_google_tts)
        google_tts_btn.grid(row=0, column=1, padx=5)
        
        # 음성 저장 버튼
        save_audio_btn = ttk.Button(tts_frame, text="💾 음성 파일 저장", 
                                   command=self.save_audio)
        save_audio_btn.grid(row=0, column=2, padx=5)
        
        # 설정 패널
        settings_frame = ttk.LabelFrame(right_frame, text="설정", padding="5")
        settings_frame.grid(row=4, column=0, columnspan=2, pady=(10, 0), sticky=(tk.W, tk.E))
        
        # 언어 선택
        ttk.Label(settings_frame, text="언어:").grid(row=0, column=0, sticky=tk.W)
        self.language_var = tk.StringVar(value="kor+eng")
        language_combo = ttk.Combobox(settings_frame, textvariable=self.language_var,
                                     values=["kor+eng", "kor", "eng", "jpn", "chi_sim"])
        language_combo.grid(row=0, column=1, padx=(5, 0))
        
        # PSM 설정
        ttk.Label(settings_frame, text="페이지 세그멘테이션:").grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        self.psm_var = tk.StringVar(value="6")
        psm_combo = ttk.Combobox(settings_frame, textvariable=self.psm_var,
                                values=["3", "6", "8", "13"])
        psm_combo.grid(row=1, column=1, padx=(5, 0), pady=(5, 0))
        
        # 큰 글자 모드 체크박스
        self.large_text_var = tk.BooleanVar(value=True)
        large_text_check = ttk.Checkbutton(settings_frame, text="큰 글자 모드", 
                                         variable=self.large_text_var)
        large_text_check.grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=(5, 0))
        
        # 그리드 가중치 설정
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # 상태바
        self.status_var = tk.StringVar(value="준비됨")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief='sunken')
        status_bar.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
    
    def load_image(self):
        """이미지 파일 로드"""
        file_path = filedialog.askopenfilename(
            title="이미지 파일 선택",
            filetypes=[
                ("이미지 파일", "*.jpg *.jpeg *.png *.bmp *.tiff *.gif"),
                ("모든 파일", "*.*")
            ]
        )
        
        if file_path:
            try:
                # 이미지 로드
                self.current_image = cv2.imread(file_path)
                if self.current_image is None:
                    raise ValueError("이미지를 읽을 수 없습니다.")
                
                # 이미지 전처리
                self.processed_image = self.preprocess_image(self.current_image)
                
                # GUI에 이미지 표시
                self.display_image(self.current_image)
                
                self.status_var.set(f"이미지 로드됨: {os.path.basename(file_path)}")
                
            except Exception as e:
                messagebox.showerror("오류", f"이미지 로드 실패: {str(e)}")
    
    def capture_from_webcam(self):
        """웹캠으로 이미지 캡처"""
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                messagebox.showerror("오류", "웹캠을 열 수 없습니다.")
                return
            
            ret, frame = cap.read()
            if ret:
                self.current_image = frame.copy()
                self.processed_image = self.preprocess_image(self.current_image)
                self.display_image(self.current_image)
                self.status_var.set("웹캠에서 이미지 캡처됨")
            else:
                messagebox.showerror("오류", "웹캠에서 이미지를 캡처할 수 없습니다.")
            
            cap.release()
            
        except Exception as e:
            messagebox.showerror("오류", f"웹캠 캡처 실패: {str(e)}")
    
    def preprocess_image(self, image):
        """이미지 전처리 - 큰 글자 인식 최적화"""
        # 이미지 크기 확대 (큰 글자 모드에 따라 조정)
        height, width = image.shape[:2]
        if hasattr(self, 'large_text_var') and self.large_text_var.get():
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
        if hasattr(self, 'large_text_var') and self.large_text_var.get():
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
        
        return morph
    
    def display_image(self, image):
        """이미지를 GUI에 표시"""
        # 이미지 크기 조정
        height, width = image.shape[:2]
        max_width = 400
        max_height = 300
        
        if width > max_width or height > max_height:
            scale = min(max_width/width, max_height/height)
            new_width = int(width * scale)
            new_height = int(height * scale)
            image = cv2.resize(image, (new_width, new_height))
        
        # BGR to RGB 변환
        if len(image.shape) == 3:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        else:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        
        # PIL Image로 변환
        pil_image = Image.fromarray(image_rgb)
        photo = ImageTk.PhotoImage(pil_image)
        
        # 라벨에 이미지 설정
        self.image_label.configure(image=photo, text="")
        self.image_label.image = photo  # 참조 유지
    
    def extract_text(self):
        """OCR을 사용하여 텍스트 추출 - 큰 글자 최적화"""
        if self.processed_image is None:
            messagebox.showwarning("경고", "먼저 이미지를 로드하세요.")
            return
        
        try:
            self.status_var.set("텍스트 추출 중...")
            self.root.update()
            
            # Tesseract 설정 - 큰 글자에 최적화
            lang = self.language_var.get()
            psm = self.psm_var.get()
            
            # 큰 글자 모드에 따른 설정
            if self.large_text_var.get():
                # 큰 글자 모드: 영어만으로 먼저 시도 (SCHOOL BUS 같은 대형 영어 텍스트)
                config = f"--oem 3 --psm {psm} -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
                # 영어로 먼저 시도
                text = pytesseract.image_to_string(self.processed_image, lang='eng', config=config)
                
                # 영어로 인식이 안되면 한국어+영어로 시도
                if not any(keyword in text.upper() for keyword in ['SCHOOL', 'BUS', 'EMERGENCY', 'EXIT']):
                    config = f"--oem 3 --psm {psm} -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789가-힣ㄱ-ㅎㅏ-ㅣ"
                    text = pytesseract.image_to_string(self.processed_image, lang=lang, config=config)
            else:
                # 일반 모드
                config = f"--oem 3 --psm {psm}"
                text = pytesseract.image_to_string(self.processed_image, lang=lang, config=config)
            
            # 텍스트 정리 및 필터링 - 큰 글자 모드에서는 더 엄격하게
            cleaned_lines = []
            for line in text.split('\n'):
                line = line.strip()
                
                # 큰 글자 모드에서는 의미있는 단어만 필터링
                if self.large_text_var.get():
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
            
            self.extracted_text = '\n'.join(cleaned_lines)
            
            # 결과 표시
            self.text_display.delete(1.0, tk.END)
            self.text_display.insert(1.0, self.extracted_text)
            
            if self.extracted_text:
                self.status_var.set(f"텍스트 추출 완료 ({len(self.extracted_text)} 문자)")
            else:
                self.status_var.set("텍스트를 찾을 수 없습니다.")
                
        except Exception as e:
            messagebox.showerror("오류", f"텍스트 추출 실패: {str(e)}")
            self.status_var.set("텍스트 추출 실패")
    
    def play_local_tts(self):
        """로컬 TTS 엔진으로 음성 재생"""
        if not self.extracted_text:
            messagebox.showwarning("경고", "먼저 텍스트를 추출하세요.")
            return
        
        if self.tts_engine is None:
            messagebox.showerror("오류", "TTS 엔진을 사용할 수 없습니다.")
            return
        
        try:
            self.status_var.set("음성 재생 중...")
            
            # 별도 스레드에서 TTS 실행
            def speak():
                try:
                    self.tts_engine.say(self.extracted_text)
                    self.tts_engine.runAndWait()
                    self.root.after(0, lambda: self.status_var.set("음성 재생 완료"))
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("오류", f"음성 재생 실패: {str(e)}"))
            
            thread = threading.Thread(target=speak)
            thread.daemon = True
            thread.start()
            
        except Exception as e:
            messagebox.showerror("오류", f"TTS 오류: {str(e)}")
    
    def play_google_tts(self):
        """Google TTS로 음성 재생"""
        if not self.extracted_text:
            messagebox.showwarning("경고", "먼저 텍스트를 추출하세요.")
            return
        
        try:
            self.status_var.set("Google TTS 생성 중...")
            
            # 별도 스레드에서 Google TTS 실행
            def google_tts():
                try:
                    # 임시 파일 생성
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    audio_filename = f"tts_output_{timestamp}.mp3"
                    
                    # Google TTS 생성
                    tts = gTTS(text=self.extracted_text, lang='ko')
                    tts.save(audio_filename)
                    
                    # pygame으로 재생
                    pygame.mixer.music.load(audio_filename)
                    pygame.mixer.music.play()
                    
                    self.audio_file = audio_filename
                    self.root.after(0, lambda: self.status_var.set("Google TTS 재생 중..."))
                    
                    # 재생 완료 대기
                    while pygame.mixer.music.get_busy():
                        pygame.time.wait(100)
                    
                    self.root.after(0, lambda: self.status_var.set("Google TTS 재생 완료"))
                    
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("오류", f"Google TTS 실패: {str(e)}"))
            
            thread = threading.Thread(target=google_tts)
            thread.daemon = True
            thread.start()
            
        except Exception as e:
            messagebox.showerror("오류", f"Google TTS 오류: {str(e)}")
    
    def save_audio(self):
        """음성 파일 저장"""
        if not self.extracted_text:
            messagebox.showwarning("경고", "먼저 텍스트를 추출하세요.")
            return
        
        try:
            file_path = filedialog.asksaveasfilename(
                title="음성 파일 저장",
                defaultextension=".mp3",
                filetypes=[("MP3 파일", "*.mp3"), ("모든 파일", "*.*")]
            )
            
            if file_path:
                self.status_var.set("음성 파일 생성 중...")
                self.root.update()
                
                # Google TTS로 음성 파일 생성
                tts = gTTS(text=self.extracted_text, lang='ko')
                tts.save(file_path)
                
                self.status_var.set(f"음성 파일 저장됨: {os.path.basename(file_path)}")
                messagebox.showinfo("완료", f"음성 파일이 저장되었습니다:\n{file_path}")
                
        except Exception as e:
            messagebox.showerror("오류", f"음성 파일 저장 실패: {str(e)}")

def main():
    """메인 함수"""
    root = tk.Tk()
    app = OCRTTSApp(root)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\n프로그램이 종료됩니다.")
    finally:
        # 정리 작업
        if app.audio_file and os.path.exists(app.audio_file):
            try:
                os.remove(app.audio_file)
            except:
                pass

if __name__ == "__main__":
    main()