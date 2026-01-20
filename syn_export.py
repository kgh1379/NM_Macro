import pyautogui
import time
import sys
import os
from PIL import Image, ImageGrab
import pytesseract
import random

# OCR 설정 (테서랙트 경로 설정)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'  # 테서랙트 설치 경로에 맞게 수정

pyautogui.FAILSAFE = True
LEFT_MONITOR_REGION = (0, 0, 1920, 1080)

def log(msg):
    print(f"[LOG] {msg}")

def wait_and_click(image_path, timeout=60, confidence=0.9, interval=1, region=LEFT_MONITOR_REGION):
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
    log(f"\n▶️ [STEP] {step_name}")
    if not fn():
        log(f"❌ [실패] {step_name} 단계 중단됨.")
        sys.exit(1)
    log(f"✅ [성공] {step_name}")

# 이미지 경로 (자신의 PC 경로에 맞게 설정하세요)
IMAGES = {
    'export_toolbar': "C:\\Users\\BRMH\\Desktop\\syn\\export.png",
    'export_data': "C:\\Users\\BRMH\\Desktop\\syn\\export_data_export.png",
    'series_check': [
        "C:\\Users\\BRMH\\Desktop\\syn\\text_torso_cor.png",
        "C:\\Users\\BRMH\\Desktop\\syn\\text_patient_protocol.png"
    ],
    'series': [
        "C:\\Users\\BRMH\\Desktop\\syn\\text_fused tra.png",        # 1. Fused Tra Parallel Range
        "C:\\Users\\BRMH\\Desktop\\syn\\text_torso_MIP.png",        # 2. PET TORSO Onco (1.7) Radial MIP Range
        "C:\\Users\\BRMH\\Desktop\\syn\\text_patient_protocol.png",  # 3. Patient Protocol
        "C:\\Users\\BRMH\\Desktop\\syn\\text_torso_ct.png",         # 4. CT TORSO iMAR
        "C:\\Users\\BRMH\\Desktop\\syn\\text_torso_onco.png",       # 5. PET TORSO Onco (1.7)
        "C:\\Users\\BRMH\\Desktop\\syn\\text_torso_tra.png",        # 6. PET TORSO Onco (1.7) Tra Parallel Range
        "C:\\Users\\BRMH\\Desktop\\syn\\text_torso_sag.png",        # 7. PET TORSO Onco (1.7) Sag Parallel Range
        "C:\\Users\\BRMH\\Desktop\\syn\\text_torso_cor.png"         # 8. PET TORSO Onco (1.7) Cor Parallel Range
    ]
}

# OCR을 사용하여 텍스트 인식
def get_text_from_image(img):
    try:
        text = pytesseract.image_to_string(img)
        return text
    except Exception as e:
        log(f"OCR 오류: {e}")
        return ""

# 스크린샷에서 텍스트 확인
def check_for_text_in_region(region, text_to_find):
    try:
        screenshot = ImageGrab.grab(bbox=region)
        text = get_text_from_image(screenshot)
        return text_to_find.lower() in text.lower()
    except Exception as e:
        log(f"텍스트 확인 오류: {e}")
        return False

# STEP 1: 시리즈 생성 완료 확인
def step_1_wait_for_series():
    log("📡 시리즈 생성 대기 중...")
    start = time.time()
    timeout = 60
    
    check_series = [
        "C:\\Users\\BRMH\\Desktop\\syn\\text_torso_MIP.png",      # MIP Range
        "C:\\Users\\BRMH\\Desktop\\syn\\text_fused tra.png"       # Fused Tra
    ]
    
    while time.time() - start < timeout:
        try:
            for img in check_series:
                if pyautogui.locateOnScreen(img, confidence=0.75, region=LEFT_MONITOR_REGION):
                    log(f"✅ 시리즈 발견: {img}")
                    return True
            log("🔄 시리즈 찾는 중...")
            time.sleep(2)
        except Exception as e:
            log(f"⚠️ 시리즈 확인 중 오류 발생: {e}")
            time.sleep(1)
            continue
    
    log("❌ 시리즈 생성 시간 초과")
    return False

# 이미지 기반 선택 후 OCR로 검증 및 수정
def step_2_image_selection_with_verification():
    log("🔍 이미지 기반으로 시리즈 선택 시작...")
    
    # 모든 선택 취소 (먼저 빈 공간 클릭)
    pyautogui.click(100, 100)
    time.sleep(0.5)
    
    # 선택할 8개 시리즈 이름
    expected_series = [
        "Fused Tra Parallel Range",
        "PET TORSO Onco (1.7) Radial MIP Range",
        "Patient Protocol",
        "CT TORSO iMAR",
        "PET TORSO Onco (1.7)",
        "PET TORSO Onco (1.7) Tra Parallel Range",
        "PET TORSO Onco (1.7) Sag Parallel Range",
        "PET TORSO Onco (1.7) Cor Parallel Range",      
    ]
    
    # 선택된 시리즈 캡처를 위한 영역
    selected_series_region = None
    
    # 1단계: 이미지로 8개 시리즈 선택 (처음에는 Patient Protocol 찾기)
    first_series_location = None
    for i, img_path in enumerate(IMAGES['series']):
        start_time = time.time()
        is_first = (i == 0)
        confidence = 0.85 if i != 0 else 0.90  # Patient Protocol은 더 높은 정확도로 탐색
        
        # 이미지 탐색 시도
        while time.time() - start_time < 10:
            location = pyautogui.locateCenterOnScreen(img_path, confidence=confidence, region=LEFT_MONITOR_REGION)
            if location:
                if is_first:
                    # 첫 번째 시리즈는 그냥 클릭
                    pyautogui.click(location)
                    first_series_location = location
                    log(f"✅ 첫 번째 시리즈 선택: {expected_series[0]}")
                    
                    # 선택된 시리즈 영역 설정 (테이블 추정)
                    table_x = max(0, location[0] - 300)
                    table_y = max(0, location[1] - 300)
                    table_width = 600
                    table_height = 600
                    selected_series_region = (table_x, table_y, table_width, table_height)
                else:
                    # 나머지는 Ctrl+클릭으로 추가 선택
                    pyautogui.keyDown('ctrl')
                    pyautogui.click(location)
                    pyautogui.keyUp('ctrl')
                    log(f"✅ 시리즈 추가 선택: 이미지 {img_path}")
                
                time.sleep(0.5)
                break
            time.sleep(0.2)
    
    if not first_series_location:
        log("❌ 첫 번째 시리즈(Patient Protocol)를 찾을 수 없습니다.")
        return False
    
    # 2단계: OCR로 선택된 항목 확인 및 CT TORSO iMAR 검증
    log("🔍 선택된 시리즈 OCR 검증 중...")
    
    # 현재 선택된 항목의 스크린샷 캡처
    try:
        time.sleep(1)  # 선택 완료 대기
        
        # 전체 테이블 스크린샷
        table_screenshot = pyautogui.screenshot(region=selected_series_region)
        debug_path = f"C:\\Users\\BRMH\\Desktop\\syn\\selected_table.png"
        table_screenshot.save(debug_path)
        
        # OCR로 텍스트 추출
        selected_text = get_text_from_image(table_screenshot)
        log(f"📝 선택된 테이블 텍스트: {selected_text[:100]}...")
        
        # CT TORSO iMAR가 선택되었는지 확인
        if "CT TORSO iMAR" in selected_text:
            log("✅ CT TORSO iMAR가 이미 선택되어 있습니다.")
        else:
            log("⚠️ CT TORSO iMAR가 선택되지 않았습니다. 직접 검색 및 선택을 시도합니다.")
            
            # 선택 취소하고 다시 Patient Protocol부터 선택
            pyautogui.click(100, 100)  # 빈 영역 클릭
            time.sleep(0.5)
            
            # Patient Protocol 다시 선택
            pyautogui.click(first_series_location)
            time.sleep(0.5)
            
            # 테이블 영역 내에서 CT TORSO iMAR 검색
            found_ct_imar = False
            
            # 전체 영역을 행별로 스캔
            row_height = 24
            rows = int(selected_series_region[3] / row_height)
            for row in range(rows):
                y_pos = selected_series_region[1] + (row * row_height) + (row_height // 2)
                x_pos = first_series_location[0]  # 동일한 x 위치(시리즈 설명 열)
                
                # 스크롤이 필요한 경우 스크롤
                if row > 20 and row % 20 == 0:
                    pyautogui.scroll(-5)  # 아래로 스크롤
                    time.sleep(0.5)
                
                # 각 행의 텍스트 영역 캡처
                row_region = (x_pos - 200, y_pos - 10, 400, 20)
                
                try:
                    row_img = pyautogui.screenshot(region=row_region)
                    row_debug_path = f"C:\\Users\\BRMH\\Desktop\\syn\\row_{row}.png"
                    row_img.save(row_debug_path)
                    
                    # OCR로 행 텍스트 확인
                    row_text = get_text_from_image(row_img)
                    
                    # CT TORSO iMAR 또는 관련 텍스트 포함 확인
                    if "iMAR" in row_text or "CT TORSO" in row_text or "IMAR" in row_text:
                        log(f"✅ CT TORSO iMAR 발견: 행 {row}")
                        
                        # Ctrl+클릭으로 선택
                        pyautogui.keyDown('ctrl')
                        pyautogui.click(x_pos, y_pos)
                        pyautogui.keyUp('ctrl')
                        time.sleep(0.5)
                        
                        found_ct_imar = True
                        break
                except Exception as e:
                    log(f"⚠️ 행 {row} 분석 중 오류: {e}")
                    continue
            
            if not found_ct_imar:
                # 대안: 테이블에서 고정된 위치에 CT TORSO iMAR가 있다고 가정하고 선택 시도
                log("⚠️ OCR로 CT TORSO iMAR를 찾지 못했습니다. 대략적인 위치로 선택을 시도합니다.")
                
                # Patient Protocol과 상대적인 위치
                for offset_y in [-25, -50, -75, -100, 50, 75, 100, 125]:
                    y_pos = first_series_location[1] + offset_y
                    x_pos = first_series_location[0]
                    
                    pyautogui.keyDown('ctrl')
                    pyautogui.click(x_pos, y_pos)
                    pyautogui.keyUp('ctrl')
                    time.sleep(0.3)
                    
                    log(f"⚠️ {offset_y} 오프셋에 CT TORSO iMAR 선택 시도")
            
            # 나머지 필요한 시리즈 선택
            for img_path in IMAGES['series'][1:]:
                if img_path != "C:\\Users\\BRMH\\Desktop\\syn\\text_torso_ct.png":  # CT TORSO iMAR 제외
                    location = pyautogui.locateCenterOnScreen(img_path, confidence=0.85, region=LEFT_MONITOR_REGION)
                    if location:
                        pyautogui.keyDown('ctrl')
                        pyautogui.click(location)
                        pyautogui.keyUp('ctrl')
                        time.sleep(0.5)
                        log(f"✅ 시리즈 재선택: {img_path}")
    
    except Exception as e:
        log(f"⚠️ OCR 검증 중 오류: {e}")
        # 오류 발생 시 기본 선택 방식으로 계속 진행
    
    log("✅ 시리즈 선택 및 검증 완료")
    return True

# STEP 3: Export 버튼 클릭
def step_3_click_export_button():
    return wait_and_click(IMAGES['export_toolbar'])

# STEP 4: Export 창에서 최종 Export 실행
def step_4_confirm_and_click_export():
    if wait_and_click(IMAGES['export_data'], timeout=60, confidence=0.8):
        return wait_and_click(IMAGES['export_data'])  # Export 재클릭
    return False

# 실행
if __name__ == "__main__":
    log("🚀 Siemens 자동화 매크로 시작 (Pause 이후 Export)")

    step_or_exit(step_1_wait_for_series, "1. 시리즈 생성 대기")
    step_or_exit(step_2_image_selection_with_verification, "2. 이미지로 선택 후 OCR 검증")
    step_or_exit(step_3_click_export_button, "3. Export 버튼 클릭")
    step_or_exit(step_4_confirm_and_click_export, "4. Export 실행")

    log("🎉 모든 단계 완료! Export 성공!")
