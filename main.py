import cv2
import pytesseract
import pyttsx3
import time
import os
import numpy as np

# --- Windows에서 tesseract 경로 지정 필요할 수 있음 ---
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

LANG = "kor+eng"   # 한국어+영어 혼합 인식
READ_INTERVAL = 1.2  # 초: 매 프레임 읽지 말고 이 간격으로 OCR 수행
MIN_CHAR = 10        # 너무 짧은 텍스트는 읽지 않음(잡음 방지)
DIFF_THRESHOLD = 0.6 # 이전 문장과의 중복 방지(유사하면 읽지 않음)

# 간단한 전처리 파이프라인
def preprocess(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # 조명 보정(가우시안 블러 + 비율 보정)
    blur = cv2.GaussianBlur(gray, (3,3), 0)
    norm = cv2.normalize(blur, None, 0, 255, cv2.NORM_MINMAX)
    # 이진화 (적응형이 잡광에 강함)
    thr = cv2.adaptiveThreshold(norm, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                cv2.THRESH_BINARY, 31, 10)
    return thr

# 간단한 유사도(자카드 유사도)로 중복 읽기 방지
def text_similarity(a, b):
    sa, sb = set(a.split()), set(b.split())
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)

def ocr_text(img):
    # 한/영 혼합, 단락 인식 psm 6 또는 3 시도
    config = "--oem 3 --psm 6"
    data = pytesseract.image_to_data(img, lang=LANG, config=config, output_type=pytesseract.Output.DICT)
    # 신뢰도 기반 필터링
    words = []
    confs = data.get("conf", [])
    texts = data.get("text", [])
    for t, c in zip(texts, confs):
        try:
            c = float(c)
        except:
            c = -1
        if c >= 60 and t.strip():  # 신뢰도 60 이상 단어만
            words.append(t)
    line = " ".join(words).strip()
    return line

def draw_roi(frame, roi):
    x,y,w,h = roi
    cv2.rectangle(frame, (x,y), (x+w, y+h), (0,255,0), 2)
    cv2.putText(frame, "ROI", (x, y-6), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)

def main():
    os.makedirs("captures", exist_ok=True)
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("웹캠을 열 수 없습니다.")
        return

    engine = pyttsx3.init()
    engine.setProperty("rate", 180)  # 말하기 속도
    # engine.setProperty("voice", ...) # OS별 음성 선택 가능

    last_read = ""
    last_time = 0

    # 초기 ROI: 화면 중앙 60%
    ret, frame = cap.read()
    if not ret:
        print("프레임을 읽을 수 없습니다.")
        return
    H, W = frame.shape[:2]
    roi = [int(W*0.2), int(H*0.2), int(W*0.6), int(H*0.6)]  # x,y,w,h

    print("[사용법]")
    print("  r: ROI 재지정(드래그)")
    print("  s: 현재 ROI 즉시 읽기")
    print("  space: OCR 시작/일시정지 토글")
    print("  q: 종료")

    running = True
    selecting = False
    ix, iy = -1, -1

    def mouse_cb(event, x, y, flags, param):
        nonlocal selecting, ix, iy, roi
        if event == cv2.EVENT_LBUTTONDOWN:
            selecting = True
            ix, iy = x, y
        elif event == cv2.EVENT_MOUSEMOVE and selecting:
            x0, y0 = min(ix, x), min(iy, y)
            x1, y1 = max(ix, x), max(iy, y)
            roi = [x0, y0, x1-x0, y1-y0]
        elif event == cv2.EVENT_LBUTTONUP:
            selecting = False

    cv2.namedWindow("OCR-TTS")
    cv2.setMouseCallback("OCR-TTS", mouse_cb)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        draw_roi(frame, roi)
        cv2.putText(frame, f"RUNNING: {running}", (10,30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,200,255), 2)
        cv2.imshow("OCR-TTS", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord(' '):
            running = not running
        elif key == ord('r'):
            print("마우스로 새 ROI를 드래그하세요.")
        elif key == ord('s'):
            # 즉시 읽기
            x,y,w,h = roi
            crop = frame[max(0,y):min(H,y+h), max(0,x):min(W,x+w)]
            thr = preprocess(crop)
            text = ocr_text(thr)
            if len(text) >= MIN_CHAR:
                print("[READ]\n", text)
                engine.say(text)
                engine.runAndWait()
                last_read = text

        now = time.time()
        if running and (now - last_time) >= READ_INTERVAL:
            last_time = now
            x,y,w,h = roi
            crop = frame[max(0,y):min(H,y+h), max(0,x):min(W,x+w)]
            thr = preprocess(crop)
            text = ocr_text(thr)

            if len(text) >= MIN_CHAR:
                sim = text_similarity(text, last_read)
                if sim < DIFF_THRESHOLD:
                    print("[READ]\n", text)
                    engine.say(text)
                    engine.runAndWait()
                    last_read = text

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()