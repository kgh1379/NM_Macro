import pyautogui
import time
import sys

pyautogui.FAILSAFE = True

LEFT_MONITOR_REGION = (0, 0, 1920, 1080)

def log(msg):
    print(f"[LOG] {msg}")

def wait_and_click(image_path, timeout=60, confidence=0.9, interval=1, region=LEFT_MONITOR_REGION):
    """이미지를 일정 시간 내 감지하고 클릭"""
    log(f"🔍 이미지 찾는 중: {image_path}")
    start = time.time()
    while time.time() - start < timeout:
        location = pyautogui.locateCenterOnScreen(image_path, confidence=confidence, region=region)
        if location:
            pyautogui.click(location)
            log(f"✅ 클릭 완료: {image_path}")
            return True
        time.sleep(interval)
    log(f"❌ 시간 초과: {image_path}")
    return False

def step_or_exit(fn, step_name):
    """단계 실행 및 실패 시 종료"""
    log(f"\n▶️ [STEP] {step_name}")
    if not fn():
        log(f"❌ [실패] {step_name} 단계 중단됨.")
        sys.exit(1)
    log(f"✅ [성공] {step_name}")

# 이미지 경로들
IMAGES = {
    'open': "C:\\Users\\BRMH\\Desktop\\syn\\open.PNG",
    'fast_ranges': "C:\\Users\\BRMH\\Desktop\\syn\\fast_range.png",
    'pause': "C:\\Users\\BRMH\\Desktop\\syn\\pause.png"
}

# 단계별 함수 정의
def step_1_open_patient():
    return wait_and_click(IMAGES['open'])

def step_2_select_bottom_series():
    time.sleep(6)
    pyautogui.click(x=471, y=904)  # 좌측 하단 시리즈
    time.sleep(1)
    return True

def step_3_press_alt_f7():
    time.sleep(1)
    pyautogui.hotkey('alt', 'f7')
    time.sleep(1)
    return True

def step_4_fast_ranges():
    return wait_and_click(IMAGES['fast_ranges'])

def step_5_pause():
    return wait_and_click(IMAGES['pause'])

# 전체 시퀀스 실행
if __name__ == "__main__":
    log("🧠 Siemens 자동화 매크로 [1~5단계] 시작")

    step_or_exit(step_1_open_patient, "1. Open 버튼 클릭")
    step_or_exit(step_2_select_bottom_series, "2. 왼쪽 하단 시리즈 선택")
    step_or_exit(step_3_press_alt_f7, "3. ALT+F7 키 입력")
    step_or_exit(step_4_fast_ranges, "4. Fast Ranges 클릭")
    step_or_exit(step_5_pause, "5. Pause 클릭")

    log("🛑 Pause 클릭 후 매크로 종료 (다음 매크로에서 계속)")
