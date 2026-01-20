import pyautogui
import time
import sys
import os
import json
import tkinter as tk
from tkinter import font as tkFont
import numpy as np
from PIL import ImageGrab
import cv2

pyautogui.FAILSAFE = True

LEFT_MONITOR_REGION = (0, 0, 1920, 1080)

# 성공한 단계를 저장할 파일 경로
SUCCESS_LOG_FILE = "C:\\Users\\BRMH\\Desktop\\syn\\brain_success_steps.json"

# GUI 창과 버튼을 위한 전역 변수
next_button_window = None
next_button_clicked = False

# 사용자 입력을 위한 Next 버튼 GUI 표시
def show_next_button(message="Next 버튼을 클릭하여 계속 진행하세요"):
    global next_button_window, next_button_clicked
    
    # 이전 창이 있으면 닫기
    if next_button_window:
        try:
            next_button_window.destroy()
        except:
            pass
    
    next_button_clicked = False
    
    # 새 창 생성
    next_button_window = tk.Tk()
    next_button_window.title("Brain Processing - Next Step")
    
    # 화면 너비와 높이 가져오기
    screen_width = next_button_window.winfo_screenwidth()
    screen_height = next_button_window.winfo_screenheight()
    
    # 창 크기 설정
    window_width = 300
    window_height = 100
    
    # 화면 상단에 창을 위치시키기
    x_position = (screen_width - window_width) // 2
    y_position = 780  # 상단에서 50 픽셀 아래
    
    # 창 위치 설정
    next_button_window.geometry(f"{window_width}x{window_height}+{x_position}+{y_position}")
    next_button_window.configure(bg="#f0f0f0")
    next_button_window.attributes('-topmost', True)  # 항상 위에 표시
    
    # 버튼 클릭 이벤트 핸들러
    def on_next_button_click():
        global next_button_clicked
        next_button_clicked = True
        next_button_window.destroy()
    
    # 라벨 추가
    label_font = tkFont.Font(family="Arial", size=12)
    label = tk.Label(next_button_window, text=message, font=label_font, bg="#f0f0f0")
    label.pack(pady=10)
    
    # 버튼 추가
    button_font = tkFont.Font(family="Arial", size=12, weight="bold")
    next_button = tk.Button(
        next_button_window, 
        text="Next", 
        command=on_next_button_click,
        bg="#4CAF50",  # 녹색 배경
        fg="white",    # 흰색 텍스트
        font=button_font,
        width=10,
        height=1,
        relief=tk.RAISED,
        bd=3
    )
    next_button.pack(pady=5)
    
    # 창이 닫히면 변수 설정
    def on_window_close():
        global next_button_clicked
        next_button_clicked = True
        next_button_window.destroy()
    
    next_button_window.protocol("WM_DELETE_WINDOW", on_window_close)
    
    # GUI 이벤트 루프 시작
    next_button_window.update()
    
    return next_button_window

# 성공한 단계 기록을 로드
def load_success_steps():
    if os.path.exists(SUCCESS_LOG_FILE):
        try:
            with open(SUCCESS_LOG_FILE, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"기존 성공 기록 로드 오류: {str(e)}")
    return {}

# 성공한 단계 기록을 저장
def save_success_step(macro_type, step_name):
    success_steps = load_success_steps()
    
    if macro_type not in success_steps:
        success_steps[macro_type] = []
    
    if step_name not in success_steps[macro_type]:
        success_steps[macro_type].append(step_name)
    
    try:
        with open(SUCCESS_LOG_FILE, 'w') as f:
            json.dump(success_steps, f, indent=2)
    except Exception as e:
        print(f"성공 기록 저장 오류: {str(e)}")

def log(msg):
    print(f"[LOG] {msg}")

def wait_for_motion_stop(region=(433, 571, 800, 991), threshold=0.01, check_interval=0.5, max_wait_time=60, stable_frames=3):
    """
    지정된 화면 영역의 움직임이 멈출 때까지 대기
    
    Args:
        region: 모니터링할 영역 (x1, y1, x2, y2)
        threshold: 움직임이 멈췄다고 판단하는 차이 임계값
        check_interval: 화면 캡처 간격(초)
        max_wait_time: 최대 대기 시간(초)
        stable_frames: 안정적이라고 판단하기 위한 연속 프레임 수
    
    Returns:
        bool: 움직임이 멈췄으면 True, 시간 초과면 False
    """
    log(f"⏱️ 화면 영역 ({region})의 움직임이 멈출 때까지 대기 중...")
    
    # 영역에서 첫 번째 스크린샷 캡처
    previous_screenshot = np.array(ImageGrab.grab(bbox=region))
    previous_screenshot_gray = cv2.cvtColor(previous_screenshot, cv2.COLOR_RGB2GRAY)
    
    start_time = time.time()
    stable_count = 0  # 연속적으로 안정적인 상태를 카운트
    
    while time.time() - start_time < max_wait_time:
        time.sleep(check_interval)
        
        # 새 스크린샷 캡처
        current_screenshot = np.array(ImageGrab.grab(bbox=region))
        current_screenshot_gray = cv2.cvtColor(current_screenshot, cv2.COLOR_RGB2GRAY)
        
        # 두 이미지 간의 차이 계산
        diff = cv2.absdiff(current_screenshot_gray, previous_screenshot_gray)
        change_ratio = np.sum(diff) / (diff.shape[0] * diff.shape[1] * 255)
        
        log(f"📊 화면 변화율: {change_ratio:.4f}")
        
        # 변화가 임계값보다 작으면 안정적인 상태로 간주
        if change_ratio < threshold:
            stable_count += 1
            log(f"✓ 안정적인 상태 감지: {stable_count}/{stable_frames}회")
            
            # 지정된 횟수 연속으로 안정적이면 움직임이 멈췄다고 판단
            if stable_count >= stable_frames:
                log(f"✅ 화면 움직임이 멈췄습니다. 소요 시간: {time.time() - start_time:.1f}초")
                return True
        else:
            stable_count = 0  # 안정적이지 않으면 카운트 초기화
        
        # 현재 스크린샷을 이전 스크린샷으로 설정
        previous_screenshot_gray = current_screenshot_gray
    
    log(f"⚠️ 화면 움직임 멈춤 대기 시간 초과: {max_wait_time}초")
    return False

def wait_for_confirmation(step_name, macro_type):
    """테스트를 위해 사용자 확인 대기"""
    # 이미 성공한 단계인지 확인
    success_steps = load_success_steps()
    if macro_type in success_steps and step_name in success_steps[macro_type]:
        log(f"✓ 이전에 성공한 단계: {step_name}")
        return True
    
    user_input = input(f"\n{macro_type} 매크로가 성공했나요? (ok/retry/skip): ").lower()
    
    if user_input == 'ok':
        # 해당 매크로의 모든 단계를 성공으로 기록
        # 각 매크로의 모든 단계 목록 생성
        all_steps_in_macro = []
        if macro_type == "BF":
            all_steps_in_macro = [
                "BF-1. 좌측 하단 이미지 선택",
                "BF-2. Parallel Range 클릭",
                "BF-3. Select the Preset 클릭",
                "BF-4. BRAIN 클릭",
                "BF-5. Start 클릭",
                "BF-6. Accept 클릭"
            ]
        elif macro_type == "BT":
            all_steps_in_macro = [
                "BT-1. DataSet 1+2 클릭 후 DataSet 2 선택",
                "BT-2. Start 클릭",
                "BT-3. BT 텍스트 입력",
                "BT-4. Accept 클릭"
            ]
        elif macro_type == "BC":
            all_steps_in_macro = [
                "BC-1. Orientation 클릭",
                "BC-2. Ortho Range 클릭",
                "BC-3. 값 입력 (120, 250)",
                "BC-4. Start 클릭",
                "BC-5. BC 텍스트 입력",
                "BC-6. Accept 클릭"
            ]
        elif macro_type == "BS":
            all_steps_in_macro = [
                "BS-1. Orientation 클릭",
                "BS-2. Ortho Range 클릭",
                "BS-3. Swap Order 클릭",
                "BS-4. 값 입력 (120, 250)",
                "BS-5. Start 클릭",
                "BS-6. BS 텍스트 입력",
                "BS-7. Accept 클릭"
            ]
        elif macro_type == "BRAIN_MIP":
            all_steps_in_macro = [
                "BRAIN_MIP-1. Radial 클릭",
                "BRAIN_MIP-2. Select the Preset 클릭",
                "BRAIN_MIP-3. BRAIN_MIP 클릭",
                "BRAIN_MIP-4. Image 클릭",
                "BRAIN_MIP-5. Data Set 변경",
                "BRAIN_MIP-6. Start 클릭",
                "BRAIN_MIP-7. Accept 클릭"
            ]
        
        # 모든 단계를 성공으로 저장
        for step in all_steps_in_macro:
            save_success_step(macro_type, step)
        
        log(f"✅ {macro_type} 매크로의 모든 단계가 성공으로 기록되었습니다.")
        return True
    elif user_input == 'skip':
        log(f"⚠️ {macro_type} 매크로 건너뜀")
        return True
    else:
        log(f"🔄 {macro_type} 매크로 재시도")
        return False

def wait_and_click(image_path, timeout=60, confidence=0.9, interval=1, region=LEFT_MONITOR_REGION):
    """이미지를 일정 시간 내 감지하고 클릭"""
    log(f"🔍 이미지 찾는 중: {image_path}")
    start = time.time()
    while time.time() - start < timeout:
        try:
            location = pyautogui.locateCenterOnScreen(image_path, confidence=confidence, region=region)
            if location:
                pyautogui.click(location)
                log(f"✅ 클릭 완료: {image_path}")
                return True
        except Exception as e:
            log(f"⚠️ 이미지 검색 중 오류: {str(e)}")
        time.sleep(interval)
    log(f"❌ 시간 초과: {image_path}")
    return False

def wait_for_user_click(msg="다음 단계로 진행하려면 Next 버튼을 클릭하세요"):
    """GUI Next 버튼을 표시하고 사용자 클릭 대기"""
    global next_button_clicked
    
    log(f"⏱️ {msg}")
    
    # Next 버튼 표시
    window = show_next_button(msg)
    
    # 클릭 대기
    while not next_button_clicked:
        window.update()
        time.sleep(0.1)
    
    log("✅ 사용자 입력 완료")
    return True

def step_or_exit(fn, step_name, macro_type, ask_confirmation=False):
    """단계 실행 및 사용자 확인 대기"""
    log(f"\n▶️ [STEP] {step_name}")
    
    # 이미 성공한 단계인지 확인
    success_steps = load_success_steps()
    if macro_type in success_steps and step_name in success_steps[macro_type]:
        log(f"✓ 이전에 성공한 단계입니다: {step_name}")
        return True
    
    while True:
        if fn():
            if ask_confirmation:
                if wait_for_confirmation(step_name, macro_type):
                    log(f"✅ [성공] {step_name}")
                    return True
            else:
                log(f"✅ [성공] {step_name}")
                return True
        else:
            log(f"❌ [실패] {step_name} 단계 실패")
            retry = input("재시도하시겠습니까? (y/n): ").lower()
            if retry != 'y':
                log(f"❌ {step_name} 단계 중단됨.")
                sys.exit(1)

# ref_images 경로
REF_IMAGES_DIR = "C:\\Users\\BRMH\\Desktop\\syn\\ref_images"

# 이미지 경로들
IMAGES = {
    'parallel_ranges': os.path.join(REF_IMAGES_DIR, "parallel_ranges.png"),
    'select_preset': os.path.join(REF_IMAGES_DIR, "select_preset.png"),
    'brain': os.path.join(REF_IMAGES_DIR, "brain.png"),
    'start': os.path.join(REF_IMAGES_DIR, "start.png"),
    'accept': os.path.join(REF_IMAGES_DIR, "acept.png"),  # 파일명 오타 주의
    'dataset12': os.path.join(REF_IMAGES_DIR, "dataset12.png"),
    'dataset2': os.path.join(REF_IMAGES_DIR, "dataset2.png"),
    'orientation': os.path.join(REF_IMAGES_DIR, "orientation.png"),
    'ortho_range': os.path.join(REF_IMAGES_DIR, "ortho_range.png"),
    'swap_order': os.path.join(REF_IMAGES_DIR, "swaporder.png"),
    'radial': os.path.join(REF_IMAGES_DIR, "radial.png"),
    'brain_mip': os.path.join(REF_IMAGES_DIR, "brain_mip.png"),
    'image': os.path.join(REF_IMAGES_DIR, "image.png"),
    'dataset': os.path.join(REF_IMAGES_DIR, "dataset.png"),
    'dataset1': os.path.join(REF_IMAGES_DIR, "dataset1.png")
}

# 필요한 이미지 파일 확인
missing_images = []
for key, path in IMAGES.items():
    if not os.path.exists(path):
        missing_images.append(f"{key}: {path}")

if missing_images:
    log("⚠️ 다음 이미지 파일이 없습니다:")
    for img in missing_images:
        log(f"   - {img}")
    response = input("이미지 파일이 없습니다. 계속 진행하시겠습니까? (y/n): ")
    if response.lower() != 'y':
        sys.exit(1)

# =============== BF 처리 함수 ===============
def bf_step_1_select_bottom_image():
    """좌측 하단 이미지 선택"""
    # SUCCESS_COMMENT: BF-1 좌측 하단 이미지 선택
    pyautogui.click(x=471, y=904)
    time.sleep(1)
    return True

def bf_step_2_parallel_range():
    """Parallel Range 클릭"""
    # SUCCESS_COMMENT: BF-2 Parallel Range 클릭
    return wait_and_click(IMAGES['parallel_ranges'])

def bf_step_3_select_preset():
    """Select the Preset 클릭"""
    # SUCCESS_COMMENT: BF-3 Select the Preset 클릭
    time.sleep(3)
    pyautogui.click(x=1611, y=597)
    time.sleep(1)
    return True

def bf_step_4_brain():
    """BRAIN 클릭"""
    # SUCCESS_COMMENT: BF-4 BRAIN 클릭
    if not wait_and_click(IMAGES['brain']):
        log("⚠️ 'brain.png' 이미지를 찾지 못했습니다. 좌표로 시도합니다.")
        # 대체 좌표 (예시, 실제 좌표로 수정 필요)
        pyautogui.click(x=1500, y=500)
    wait_for_user_click("BRAIN 클릭 후 Next 버튼을 클릭하세요")
    return True

def bf_step_5_start():
    """Start 버튼 클릭"""
    # SUCCESS_COMMENT: BF-5 Start 클릭
    if wait_and_click(IMAGES['start']):
        # 마우스를 이동하여 툴팁 방지
        pyautogui.moveTo(1250, 970)
        # Start 버튼 클릭 후 화면 움직임이 멈출 때까지 대기
        return wait_for_motion_stop(region=(433, 571, 800, 991))
    return False

def bf_step_6_accept():
    """Accept 버튼 클릭"""
    # SUCCESS_COMMENT: BF-6 Accept 클릭
    return wait_and_click(IMAGES['accept'])

# =============== BT 처리 함수 ===============
def bt_step_1_image():
    """Image 클릭"""
    # SUCCESS_COMMENT: BRAIN_MIP-4 Image 클릭
    return wait_and_click(IMAGES['image'])

def bt_step_2_select_dataset():
    """DataSet 1+2 클릭 후 DataSet 2 선택"""
    # SUCCESS_COMMENT: BT-1 DataSet 1+2 클릭 후 DataSet 2 선택
    if not wait_and_click(IMAGES['dataset12']):
        log("⚠️ 'dataset12.png' 이미지를 찾지 못했습니다.")
        return False
    
    time.sleep(1)
    return wait_and_click(IMAGES['dataset2'])

def bt_step_3_start():
    """Start 버튼 클릭"""
    # SUCCESS_COMMENT: BT-2 Start 클릭
    if wait_and_click(IMAGES['start']):
        # 마우스를 이동하여 툴팁 방지
        pyautogui.moveTo(1250, 970)
        # Start 버튼 클릭 후 화면 움직임이 멈출 때까지 대기
        return wait_for_motion_stop(region=(433, 571, 800, 991))
    return False

def bt_step_4_enter_text():
    """텍스트 입력"""
    # SUCCESS_COMMENT: BT-3 BT 텍스트 입력
    time.sleep(3)  # 3초 딜레이
    pyautogui.doubleClick(x=1277, y=853)
    pyautogui.write("BT")
    return True

def bt_step_5_accept():
    """Accept 버튼 클릭"""
    # SUCCESS_COMMENT: BT-4 Accept 클릭
    return wait_and_click(IMAGES['accept'])

# =============== BC 처리 함수 ===============
def bc_step_1_orientation():
    """Orientation 클릭"""
    # SUCCESS_COMMENT: BC-1 Orientation 클릭
    return wait_and_click(IMAGES['orientation'])

def bc_step_2_ortho_range():
    """Ortho Range 클릭"""
    # SUCCESS_COMMENT: BC-2 Ortho Range 클릭
    return wait_and_click(IMAGES['ortho_range'])

def bc_step_3_enter_values():
    """값 입력"""
    # SUCCESS_COMMENT: BC-3 값 입력 (120, 250)
    pyautogui.doubleClick(x=1260, y=715)
    pyautogui.write("120")
    time.sleep(0.3)
    
    # Tab, Tab, Ctrl+A, 250 입력
    pyautogui.press('tab')
    time.sleep(0.3)
    pyautogui.press('tab')
    time.sleep(0.3)
    pyautogui.hotkey('ctrl', 'a')
    time.sleep(0.3)
    pyautogui.write("250")
    
    wait_for_user_click("값 입력 후 Next 버튼을 클릭하세요")
    return True

def bc_step_4_start():
    """Start 버튼 클릭"""
    # SUCCESS_COMMENT: BC-4 Start 클릭
    if wait_and_click(IMAGES['start']):
        # 마우스를 이동하여 툴팁 방지
        pyautogui.moveTo(1250, 970)
        # Start 버튼 클릭 후 화면 움직임이 멈출 때까지 대기
        return wait_for_motion_stop(region=(433, 571, 800, 991))
    return False

def bc_step_5_enter_text():
    """텍스트 입력"""
    # SUCCESS_COMMENT: BC-5 BC 텍스트 입력
    time.sleep(3)  # 3초 딜레이
    pyautogui.doubleClick(x=1250, y=850)
    pyautogui.write("BC")
    return True

def bc_step_6_accept():
    """Accept 버튼 클릭"""
    # SUCCESS_COMMENT: BC-6 Accept 클릭
    return wait_and_click(IMAGES['accept'])

# =============== BS 처리 함수 ===============
def bs_step_1_orientation():
    """Orientation 클릭"""
    # SUCCESS_COMMENT: BS-1 Orientation 클릭
    return wait_and_click(IMAGES['orientation'])

def bs_step_2_ortho_range():
    """Ortho Range 클릭"""
    # SUCCESS_COMMENT: BS-2 Ortho Range 클릭
    return wait_and_click(IMAGES['ortho_range'])

def bs_step_3_swap_order():
    """Swap Order 클릭"""
    # SUCCESS_COMMENT: BS-3 Swap Order 클릭
    return wait_and_click(IMAGES['swap_order'])

def bs_step_4_enter_values():
    """값 입력"""
    # SUCCESS_COMMENT: BS-4 값 입력 (120, 250)
    pyautogui.doubleClick(x=1260, y=715)
    pyautogui.write("120")
    time.sleep(0.3)
    
    # Tab, Tab, Tab, Ctrl+A, 250 입력
    pyautogui.press('tab')
    time.sleep(0.3)
    pyautogui.press('tab')
    time.sleep(0.3)
    pyautogui.press('tab')
    time.sleep(0.3)
    pyautogui.hotkey('ctrl', 'a')
    time.sleep(0.3)
    pyautogui.write("250")
    pyautogui.press('tab')
    wait_for_user_click("값 입력 후 Next 버튼을 클릭하세요")
    return True

def bs_step_5_start():
    """Start 버튼 클릭"""
    # SUCCESS_COMMENT: BS-5 Start 클릭
    if wait_and_click(IMAGES['start']):
        # 마우스를 이동하여 툴팁 방지
        pyautogui.moveTo(1250, 970)
        # Start 버튼 클릭 후 화면 움직임이 멈출 때까지 대기
        return wait_for_motion_stop(region=(433, 571, 800, 991))
    return False

def bs_step_6_enter_text():
    """텍스트 입력"""
    # SUCCESS_COMMENT: BS-6 BS 텍스트 입력
    time.sleep(3)  # 3초 딜레이
    pyautogui.doubleClick(x=1250, y=850)
    pyautogui.write("BS")
    return True

def bs_step_7_accept():
    """Accept 버튼 클릭"""
    # SUCCESS_COMMENT: BS-7 Accept 클릭
    return wait_and_click(IMAGES['accept'])

# =============== BRAIN_MIP 처리 함수 ===============
def brain_mip_step_1_radial():
    """Radial 클릭"""
    # SUCCESS_COMMENT: BRAIN_MIP-1 Radial 클릭
    return wait_and_click(IMAGES['radial'])

def brain_mip_step_2_select_preset():
    """Select the Preset 클릭"""
    # SUCCESS_COMMENT: BRAIN_MIP-2 Select the Preset 클릭
    pyautogui.click(x=1611, y=597)
    time.sleep(1)
    return True

def brain_mip_step_3_brain_mip():
    """BRAIN_MIP 클릭"""
    # SUCCESS_COMMENT: BRAIN_MIP-3 BRAIN_MIP 클릭
    return wait_and_click(IMAGES['brain_mip'])

def brain_mip_step_4_image():
    """Image 클릭"""
    # SUCCESS_COMMENT: BRAIN_MIP-4 Image 클릭
    return wait_and_click(IMAGES['image'])

def brain_mip_step_5_dataset():
    """Data Set 1 클릭해서 Data Set 2 선택"""
    # SUCCESS_COMMENT: BRAIN_MIP-5 Data Set 변경
    if not wait_and_click(IMAGES['dataset1']):
        if not wait_and_click(IMAGES['dataset']):
            log("⚠️ Dataset 이미지를 찾지 못했습니다.")
            return False
    
    time.sleep(1)
    if not wait_and_click(IMAGES['dataset2']):
        log("⚠️ Dataset2 이미지를 찾지 못했습니다.")
        return False
    
    wait_for_user_click("Data Set 변경 후 Next 버튼을 클릭하세요")
    return True

def brain_mip_step_6_start():
    """Start 버튼 클릭"""
    # SUCCESS_COMMENT: BRAIN_MIP-6 Start 클릭
    if wait_and_click(IMAGES['start']):
        # 마우스를 이동하여 툴팁 방지
        pyautogui.moveTo(1250, 970)
        # Start 버튼 클릭 후 화면 움직임이 멈출 때까지 대기
        return wait_for_motion_stop(region=(433, 571, 800, 991))
    return False

def brain_mip_step_7_accept():
    """Accept 버튼 클릭"""
    # SUCCESS_COMMENT: BRAIN_MIP-7 Accept 클릭
    # 고정 딜레이 대신 화면 움직임 감지 사용
    return wait_and_click(IMAGES['accept'])

# =============== 매크로 실행 함수 ===============
def run_bf_macro():
    """BF 처리 매크로 실행"""
    log("\n🧠 BF 처리 매크로 시작")
    
    step_or_exit(bf_step_1_select_bottom_image, "BF-1. 좌측 하단 이미지 선택", "BF")
    step_or_exit(bf_step_2_parallel_range, "BF-2. Parallel Range 클릭", "BF")
    step_or_exit(bf_step_3_select_preset, "BF-3. Select the Preset 클릭", "BF")
    step_or_exit(bf_step_4_brain, "BF-4. BRAIN 클릭", "BF")
    step_or_exit(bf_step_5_start, "BF-5. Start 클릭", "BF")
    step_or_exit(bf_step_6_accept, "BF-6. Accept 클릭", "BF", ask_confirmation=True)
    
    log("✅ BF 처리 완료")
    return True

def run_bt_macro():
    """BT 처리 매크로 실행"""
    log("\n🧠 BT 처리 매크로 시작")
    
    step_or_exit(bt_step_1_image,"BT-1.Image 클릭", "BT")
    step_or_exit(bt_step_2_select_dataset, "BT-1. DataSet 1+2 클릭 후 DataSet 2 선택", "BT")
    step_or_exit(bt_step_3_start, "BT-2. Start 클릭", "BT")
    step_or_exit(bt_step_4_enter_text, "BT-3. BT 텍스트 입력", "BT")
    step_or_exit(bt_step_5_accept, "BT-4. Accept 클릭", "BT", ask_confirmation=True)
    
    log("✅ BT 처리 완료")
    return True

def run_bc_macro():
    """BC 처리 매크로 실행"""
    log("\n🧠 BC 처리 매크로 시작")
    
    step_or_exit(bc_step_1_orientation, "BC-1. Orientation 클릭", "BC")
    step_or_exit(bc_step_2_ortho_range, "BC-2. Ortho Range 클릭", "BC")
    step_or_exit(bc_step_3_enter_values, "BC-3. 값 입력 (120, 250)", "BC")
    step_or_exit(bc_step_4_start, "BC-4. Start 클릭", "BC")
    step_or_exit(bc_step_5_enter_text, "BC-5. BC 텍스트 입력", "BC")
    step_or_exit(bc_step_6_accept, "BC-6. Accept 클릭", "BC", ask_confirmation=True)
    
    log("✅ BC 처리 완료")
    return True

def run_bs_macro():
    """BS 처리 매크로 실행"""
    log("\n🧠 BS 처리 매크로 시작")
    
    step_or_exit(bs_step_1_orientation, "BS-1. Orientation 클릭", "BS")
    step_or_exit(bs_step_2_ortho_range, "BS-2. Ortho Range 클릭", "BS")
    step_or_exit(bs_step_3_swap_order, "BS-3. Swap Order 클릭", "BS")
    step_or_exit(bs_step_4_enter_values, "BS-4. 값 입력 (120, 250)", "BS")
    step_or_exit(bs_step_5_start, "BS-5. Start 클릭", "BS")
    step_or_exit(bs_step_6_enter_text, "BS-6. BS 텍스트 입력", "BS")
    step_or_exit(bs_step_7_accept, "BS-7. Accept 클릭", "BS", ask_confirmation=True)
    
    log("✅ BS 처리 완료")
    return True

def run_brain_mip_macro():
    """BRAIN_MIP 처리 매크로 실행"""
    log("\n🧠 BRAIN_MIP 처리 매크로 시작")
    
    step_or_exit(brain_mip_step_1_radial, "BRAIN_MIP-1. Radial 클릭", "BRAIN_MIP")
    step_or_exit(brain_mip_step_2_select_preset, "BRAIN_MIP-2. Select the Preset 클릭", "BRAIN_MIP")
    step_or_exit(brain_mip_step_3_brain_mip, "BRAIN_MIP-3. BRAIN_MIP 클릭", "BRAIN_MIP")
    step_or_exit(brain_mip_step_4_image, "BRAIN_MIP-4. Image 클릭", "BRAIN_MIP")
    step_or_exit(brain_mip_step_5_dataset, "BRAIN_MIP-5. Data Set 변경", "BRAIN_MIP")
    step_or_exit(brain_mip_step_6_start, "BRAIN_MIP-6. Start 클릭", "BRAIN_MIP")
    step_or_exit(brain_mip_step_7_accept, "BRAIN_MIP-7. Accept 클릭", "BRAIN_MIP", ask_confirmation=True)
    
    log("✅ BRAIN_MIP 처리 완료")
    return True

def show_success_steps():
    """성공한 단계 표시"""
    success_steps = load_success_steps()
    if not success_steps:
        log("성공한 단계가 없습니다.")
        return
    
    log("\n=== 성공한 단계 목록 ===")
    for macro_type, steps in success_steps.items():
        log(f"\n{macro_type} 매크로:")
        for step in steps:
            log(f"  ✓ {step}")

def reset_success_steps():
    """성공한 단계 기록 초기화"""
    if os.path.exists(SUCCESS_LOG_FILE):
        os.remove(SUCCESS_LOG_FILE)
        log("성공한 단계 기록이 초기화되었습니다.")
    else:
        log("초기화할 성공 기록이 없습니다.")

# 종료 시 정리
def cleanup():
    """프로그램 종료 시 정리 작업"""
    global next_button_window
    if next_button_window:
        try:
            next_button_window.destroy()
        except:
            pass

# 전체 시퀀스 실행
if __name__ == "__main__":
    log("🧠 Brain Processing 자동화 매크로 시작")
    
    try:
        # 처리할 매크로 선택
        print("\n처리할 매크로를 선택하세요:")
        print("1. BF 매크로")
        print("2. BT 매크로")
        print("3. BC 매크로")
        print("4. BS 매크로")
        print("5. BRAIN_MIP 매크로")
        print("6. 모든 매크로 순차 실행")
        print("7. 성공한 단계 목록 보기")
        print("8. 성공한 단계 기록 초기화")
        
        choice = input("선택 (1-8): ")
        
        if choice == '1':
            run_bf_macro()
        elif choice == '2':
            run_bt_macro()
        elif choice == '3':
            run_bc_macro()
        elif choice == '4':
            run_bs_macro()
        elif choice == '5':
            run_brain_mip_macro()
        elif choice == '6':
            run_bf_macro()
            time.sleep(2)
            run_bt_macro()
            time.sleep(2)
            run_bc_macro()
            time.sleep(2)
            run_bs_macro()
            time.sleep(2)
            run_brain_mip_macro()
        elif choice == '7':
            show_success_steps()
        elif choice == '8':
            confirm = input("정말로 성공한 단계 기록을 초기화하시겠습니까? (y/n): ").lower()
            if confirm == 'y':
                reset_success_steps()
        else:
            log("❌ 잘못된 선택입니다.")
        
        log("🛑 Brain Processing 매크로 종료")
    finally:
        cleanup()  # 종료 시 정리 작업 수행
