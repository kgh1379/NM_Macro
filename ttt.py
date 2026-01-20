import pyautogui
import time
import sys
import os
import re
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
        "C:\\Users\\BRMH\\Desktop\\syn\\text_patient_protocol.png",
        "C:\\Users\\BRMH\\Desktop\\syn\\text_torso_cor.png",
        "C:\\Users\\BRMH\\Desktop\\syn\\text_brain_mip.png",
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

# 검사 테이블에서 Study Description 감지
def get_study_description():
    # 왼쪽 상단 영역(Study Description이 표시되는 영역)
    try:
        # 첫 번째 시도: 왼쪽 윗부분 넓은 영역 캡처
        study_desc_region = (0, 0, 800, 200)
        screenshot = ImageGrab.grab(bbox=study_desc_region)
        screenshot.save("C:\\Users\\BRMH\\Desktop\\syn\\study_desc.png")
        
        study_text = get_text_from_image(screenshot)
        
        # Study Description 키워드가 있는지 확인
        if "Study Description" in study_text or "PET^F18" in study_text:
            log(f"📝 감지된 Study Description: {study_text}")
            return study_text
        
        # 두 번째 시도: 전체 화면의 왼쪽 부분 캡처
        study_desc_region = (0, 0, 800, 800)
        screenshot = ImageGrab.grab(bbox=study_desc_region)
        screenshot.save("C:\\Users\\BRMH\\Desktop\\syn\\study_desc_full.png")
        
        study_text = get_text_from_image(screenshot)
        log(f"📝 감지된 Study Description(전체): {study_text[:200]}...")
        
        return study_text
    except Exception as e:
        log(f"Study Description 획득 오류: {e}")
        return ""

# 시리즈 테이블 텍스트 획득
def get_series_table_text():
    try:
        # 첫 번째 시도: 오른쪽 상단 영역 캡처
        series_table_region = (800, 0, 1100, 800)
        screenshot = ImageGrab.grab(bbox=series_table_region)
        screenshot.save("C:\\Users\\BRMH\\Desktop\\syn\\series_table.png")
        
        series_text = get_text_from_image(screenshot)
        
        # Series 키워드가 있는지 확인
        if "Series" in series_text and ("Series Number" in series_text or "Series Description" in series_text):
            if series_text:
                log(f"📝 시리즈 테이블 텍스트: {series_text[:200]}...")
            else:
                log("⚠️ 시리즈 테이블 텍스트가 감지되지 않았습니다.")
            return series_text
        
        # 두 번째 시도: 화면 오른쪽 전체 영역 캡처
        series_table_region = (800, 0, 1120, 1080)
        screenshot = ImageGrab.grab(bbox=series_table_region)
        screenshot.save("C:\\Users\\BRMH\\Desktop\\syn\\series_table_full.png")
        
        series_text = get_text_from_image(screenshot)
        
        if series_text:
            log(f"📝 시리즈 테이블 텍스트(전체): {series_text[:200]}...")
        else:
            log("⚠️ 시리즈 테이블 텍스트가 감지되지 않았습니다.")
        
        return series_text
    except Exception as e:
        log(f"시리즈 테이블 텍스트 획득 오류: {e}")
        return ""
# STEP 1: 시리즈 생성 완료 확인
def step_1_wait_for_series():
    log("📡 시리즈 생성 대기 중...")
    start = time.time()
    timeout = 60
    while time.time() - start < timeout:
        for img in IMAGES['series_check']:
            if pyautogui.locateOnScreen(img, confidence=0.85, region=LEFT_MONITOR_REGION):
                log("✅ 시리즈 생성 확인됨.")
                return True
        time.sleep(2)
    log("❌ 시리즈 생성 실패")
    return False

# 검사 유형 감지 (텍스트 기반)
def detect_study_type():
    log("🔍 검사 유형 감지 중...")
    
    study_text = get_study_description()
    series_text = get_series_table_text()
    
    # 통합 텍스트
    all_text = study_text + " " + series_text
    
    # TORSO 검사 키워드
    torso_keywords = [
        "PET^F18_FDG_TORSO", "FDG_TORSO", 
        "TORSO_RespGated", "TORSO Onco", 
        "CT TORSO iMAR", "PET TORSO Onco"
    ]
    
    # BRAIN FDG 검사 키워드
    brain_fdg_keywords = [
        "PET^F18_FDG_BRAIN", "FDG_BRAIN", 
        "PET BRAIN 10MIN", "BRAIN 10MIN"
    ]
    
    # BRAIN FP-CIT 검사 키워드
    brain_fpcit_keywords = [
        "PET^F18_FPCIT_BRAIN", "FPCIT_BRAIN", 
        "PET BRAIN FP-CIT", "PET BRAIN FPCIT", 
        "BRAIN FP"
    ]
    
    # BRAIN Amyloid Betaben 검사 키워드
    brain_amyloid_keywords = [
        "PET^F18_Amyloid_Betaben", "Amyloid_Betaben", 
        "PET Betaben", "Betaben", "BRAIN Betaben"
    ]
    
    # 각 검사 유형별로 키워드 검사
    for keyword in torso_keywords:
        if keyword in all_text:
            log(f"✅ TORSO 검사 감지됨 (키워드: {keyword})")
            return "TORSO"
    
    for keyword in brain_fdg_keywords:
        if keyword in all_text:
            log(f"✅ BRAIN FDG 검사 감지됨 (키워드: {keyword})")
            return "BRAIN_FDG"
    
    for keyword in brain_fpcit_keywords:
        if keyword in all_text:
            log(f"✅ BRAIN FPCIT 검사 감지됨 (키워드: {keyword})")
            return "BRAIN_FPCIT"
    
    for keyword in brain_amyloid_keywords:
        if keyword in all_text:
            log(f"✅ BRAIN AMYLOID 검사 감지됨 (키워드: {keyword})")
            return "BRAIN_AMYLOID"
    
    # 키워드 매칭 실패 시, 특정 시리즈 조합 검사
    if "BRAIN MIP" in all_text and "BF" in all_text and "BT" in all_text and "BS" in all_text and "BC" in all_text:
        if "Betaben" in all_text:
            log("✅ BRAIN AMYLOID 검사 감지됨 (시리즈 조합 기반)")
            return "BRAIN_AMYLOID"
        elif "FP-CIT" in all_text or "FPCIT" in all_text:
            log("✅ BRAIN FPCIT 검사 감지됨 (시리즈 조합 기반)")
            return "BRAIN_FPCIT"
        else:
            log("✅ BRAIN FDG 검사 감지됨 (시리즈 조합 기반)")
            return "BRAIN_FDG"
    
    # 기본적인 시리즈 키워드로 판별
    if "TORSO" in all_text and ("Onco" in all_text or "CT TORSO" in all_text):
        log("✅ TORSO 검사 감지됨 (시리즈 키워드 기반)")
        return "TORSO"
    
    # 기본값은 TORSO로 설정 (미감지 시)
    log("⚠️ 검사 유형을 감지할 수 없어 기본값(TORSO)으로 진행합니다.")
    return "TORSO"

# 텍스트 기반 시리즈 선택 규칙
def select_series_by_rules(study_type, series_table_text=None):
    """
    검사 유형과 시리즈 테이블 텍스트를 분석하여 선택할 시리즈를 결정합니다.
    """
    log(f"🔍 {study_type} 검사에 대한 시리즈 선택 규칙 적용 중...")
    
    selected_series = []
    
    # 공통 기본 시리즈
    common_series = ["Patient Protocol"]
    selected_series.extend(common_series)
    
    # 검사 유형별 시리즈 선택
    if study_type == "TORSO":
        # TORSO 검사 관련 시리즈
        torso_series = [
            "CT TORSO iMAR",
            "PET TORSO Onco (1.7)",
            "PET TORSO Onco (1.7) Radial MIP Range",
            "PET TORSO Onco (1.7) Tra Parallel Range",
            "PET TORSO Onco (1.7) Cor Parallel Range",
            "PET TORSO Onco (1.7) Sag Parallel Range",
            "Fused Tra Parallel Range"
        ]
        selected_series.extend(torso_series)
    
    elif study_type.startswith("BRAIN_"):
        # 모든 BRAIN 검사 공통 시리즈
        brain_common_series = [
            "BRAIN MIP",
            "BF",
            "BT",
            "BC",
            "BS",
            "CT BRAIN"
        ]
        selected_series.extend(brain_common_series)
        
        # 검사 유형별 특수 시리즈
        if study_type == "BRAIN_FDG":
            selected_series.append("PET BRAIN 10MIN")
        elif study_type == "BRAIN_FPCIT":
            selected_series.append("PET BRAIN FP-CIT")
        elif study_type == "BRAIN_AMYLOID":
            selected_series.append("PET Betaben(10 MIN)")
    
    log(f"✅ 선택할 시리즈 목록: {selected_series}")
    return selected_series

# 시리즈 선택을 위한 패턴 매칭 (시리즈 테이블에서 텍스트로 검색)
def find_series_patterns(series_text, target_series):
    """
    시리즈 텍스트에서 타겟 시리즈에 해당하는 패턴을 찾습니다.
    """
    # 시리즈별 매칭 패턴 정의
    patterns = {
        # 공통 시리즈
        "Patient Protocol": ["Patient Protocol", "502", "502\s+Patient Protocol"],
        
        # TORSO 관련 시리즈
        "CT TORSO iMAR": ["CT TORSO iMAR", "iMAR", "4\s+CT", "4\s+CT TORSO"],
        "PET TORSO Onco (1.7)": ["PET TORSO Onco", "8\s+PET TORSO", "PET TORSO Onco (1.7)"],
        "PET TORSO Onco (1.7) Radial MIP Range": ["Radial MIP", "MIP Range", "1010", "1010\s+PET"],
        "PET TORSO Onco (1.7) Tra Parallel Range": ["Tra Parallel", "1012", "1012\s+PET", "1014\s+Fused Tra"],
        "PET TORSO Onco (1.7) Cor Parallel Range": ["Cor Parallel", "1028", "1030\s+Fused Cor", "1030\s+PET"],
        "PET TORSO Onco (1.7) Sag Parallel Range": ["Sag Parallel", "1020", "1022\s+PET", "1022\s+Fused Sag"],
        "Fused Tra Parallel Range": ["Fused Tra", "1014", "1014\s+Fused"],
        
        # BRAIN 관련 시리즈
        "BRAIN MIP": ["BRAIN MIP", "1028\s+BRAIN", "1029\s+BRAIN", "MIP"],
        "BF": ["BF", "1009\s+BF", "1010\s+BF"],
        "BT": ["BT", "1013\s+BT", "1014\s+BT"],
        "BC": ["BC", "1018\s+BC", "1019\s+BC"],
        "BS": ["BS", "1023\s+BS", "1024\s+BS"],
        "CT BRAIN": ["CT BRAIN", "4\s+CT BRAIN", "4\s+CT"],
        "PET BRAIN 10MIN": ["PET BRAIN 10MIN", "10MIN", "3\s+PET BRAIN"],
        "PET BRAIN FP-CIT": ["PET BRAIN FP", "FP-CIT", "FPCIT", "3\s+PET BRAIN"],
        "PET Betaben(10 MIN)": ["Betaben", "3\s+PET Betaben", "Betaben.*MIN"]
    }
    
    found_series = {}
    
    # 시리즈 텍스트가 비어있는 경우 처리
    if not series_text:
        log("⚠️ 시리즈 텍스트가 비어있어 패턴 매칭을 건너뜁니다.")
        return found_series
    
    # 텍스트를 분석하기 쉽게 정리
    # 한 줄씩 나누고, 각 줄의 공백 제거
    lines = [line.strip() for line in series_text.split('\n') if line.strip()]
    
    log(f"🔍 시리즈 테이블 라인 수: {len(lines)}")
    
    # 시리즈 번호와 설명 정보 추출을 위한 열 위치 파악
    series_number_column = -1
    series_description_column = -1
    
    # 헤더 행 찾기 (Series Number, Series Description 등의 열이 있는 행)
    for i, line in enumerate(lines):
        if "Series Number" in line and "Series Description" in line:
            header_line = line
            series_number_column = header_line.find("Series Number")
            series_description_column = header_line.find("Series Description")
            log(f"✅ 테이블 헤더 발견: 행 {i}, 시리즈 번호 열 위치: {series_number_column}, 시리즈 설명 열 위치: {series_description_column}")
            break
    
    # 타겟 시리즈별로 검색
    for target in target_series:
        if target in patterns:
            for i, line in enumerate(lines):
                match_found = False
                line_lower = line.lower()
                
                # 1. 키워드 기반 검색 (단순 포함 여부)
                for pattern in patterns[target]:
                    if pattern.lower() in line_lower:
                        match_found = True
                        # 시리즈 번호 추출 시도
                        series_number = "N/A"
                        if series_number_column >= 0 and i > 0:  # 헤더가 아닌 행만 처리
                            # 행의 앞부분에서 숫자 찾기
                            match_number = re.search(r'(\d+)', line[:50])
                            if match_number:
                                series_number = match_number.group(1)
                        
                        found_series[target] = {
                            "line_number": i,
                            "series_number": series_number,
                            "text": line.strip(),
                            "pattern_matched": pattern
                        }
                        log(f"✅ 시리즈 '{target}' 발견: 행 {i}, 패턴 '{pattern}', 번호 {series_number}")
                        break
                
                if match_found:
                    break
    
    # 발견된 시리즈 수 확인
    log(f"✅ 총 {len(found_series)}/{len(target_series)} 시리즈 발견됨")
    return found_series

# 직접 클릭으로 시리즈 선택
def select_series_by_click(series_info):
    """
    시리즈 정보를 기반으로 시리즈를 클릭하여 선택합니다.
    """
    log(f"🖱️ 시리즈 직접 클릭 선택 시작...")
    
    if not series_info:
        log("⚠️ 선택할 시리즈 정보가 없습니다.")
        return False
    
    # 시리즈 테이블 위치 (화면 오른쪽)
    table_region = (900, 100, 600, 600)  # (x, y, width, height) - 조정 필요
    
    # 각 컬럼의 대략적인 x좌표 (왼쪽에서 오른쪽으로)
    series_number_x = table_region[0] + 50       # 시리즈 번호 컬럼
    series_description_x = table_region[0] + 250  # 시리즈 설명 컬럼
    
    # 첫 행의 y좌표와 행 간격
    first_row_y = table_region[1] + 50
    row_height = 24
    
    # 실제 테이블 스크린샷으로 분석
    try:
        screenshot = ImageGrab.grab(bbox=table_region)
        screenshot.save("C:\\Users\\BRMH\\Desktop\\syn\\series_table_click.png")
        series_text = get_text_from_image(screenshot)
        
        # 테이블 구조 파악 시도
        lines = series_text.split('\n')
        row_count = len(lines)
        
        log(f"🔍 시리즈 테이블 행 수: {row_count}")
        
        # 시리즈 번호로 위치 추정
        series_positions = {}
        
        # 시리즈 번호를 기반으로 위치 추정
        for series_name, info in series_info.items():
            series_num = info["series_number"]
            if series_num.isdigit():
                # 작은 번호(1-10)는 위쪽에 있을 가능성 높음
                if int(series_num) <= 10:
                    y_offset = int(series_num) * row_height
                else:
                    # 3자리 번호(1000대)는 중간쯤에 있을 가능성 높음
                    # 추정 위치 계산
                    y_offset = (int(series_num) % 100) * row_height // 4
                
                # 실제 클릭 위치 계산
                y_pos = first_row_y + y_offset
                
                series_positions[series_name] = (series_description_x, y_pos)
                log(f"✅ 시리즈 '{series_name}' (번호: {series_num}) 위치 추정: y={y_pos}")
        
        # 먼저 Patient Protocol 찾아서 선택 (기준점)
        if "Patient Protocol" in series_positions:
            x, y = series_positions["Patient Protocol"]
            pyautogui.click(x, y)
            log(f"✅ Patient Protocol 선택 (좌표: {x}, {y})")
            time.sleep(0.5)
            
            # 나머지 시리즈 Ctrl+클릭으로 선택
            for series_name, (x, y) in series_positions.items():
                if series_name != "Patient Protocol":  # 이미 선택한 Patient Protocol 제외
                    pyautogui.keyDown('ctrl')
                    pyautogui.click(x, y)
                    pyautogui.keyUp('ctrl')
                    log(f"✅ 시리즈 '{series_name}' 추가 선택 (좌표: {x}, {y})")
                    time.sleep(0.3)
            
            return True
        else:
            # Patient Protocol이 없는 경우, 첫 번째 항목 선택 후 나머지 선택
            if series_positions:
                first_series = list(series_positions.keys())[0]
                x, y = series_positions[first_series]
                pyautogui.click(x, y)
                log(f"✅ 첫 시리즈 '{first_series}' 선택 (좌표: {x}, {y})")
                time.sleep(0.5)
                
                # 나머지 선택
                for series_name, (x, y) in list(series_positions.items())[1:]:
                    pyautogui.keyDown('ctrl')
                    pyautogui.click(x, y)
                    pyautogui.keyUp('ctrl')
                    log(f"✅ 시리즈 '{series_name}' 추가 선택 (좌표: {x}, {y})")
                    time.sleep(0.3)
                
                return True
    except Exception as e:
        log(f"⚠️ 시리즈 클릭 중 오류 발생: {e}")
    
    # 위의 방식이 실패한 경우, 대체 방법 사용
    log("⚠️ 위치 추정 방식 실패, 순차적 검색 방법으로 전환")
    return search_and_click_series(series_info)

# 시리즈를 행별로 검색하여 선택
def search_and_click_series(series_info):
    """
    시리즈 테이블을 행별로 검색하여 선택합니다.
    """
    log("🔍 행별 시리즈 검색 및 선택 시작...")
    
    # 시리즈 테이블 영역
    table_region = (900, 100, 600, 600)
    base_x = table_region[0] + 250  # 시리즈 설명 열의 x좌표
    start_y = table_region[1] + 50  # 첫 행의 y좌표
    row_height = 24                # 행 간격
    
    # 우선순위 시리즈 목록
    priority_series = [
        "Patient Protocol",
        "CT TORSO iMAR",
        "CT BRAIN",
        "BRAIN MIP",
        "BF",
        "BT",
        "BC",
        "BS",
        "PET BRAIN 10MIN",
        "PET BRAIN FP-CIT",
        "PET Betaben(10 MIN)"
    ]
    
    # 시리즈 이름 -> 키워드 매핑
    series_keywords = {
        "Patient Protocol": ["Patient Protocol", "502"],
        "CT TORSO iMAR": ["CT TORSO iMAR", "iMAR", "CT TORSO"],
        "CT BRAIN": ["CT BRAIN"],
        "BRAIN MIP": ["BRAIN MIP"],
        "BF": ["BF"],
        "BT": ["BT"],
        "BC": ["BC"],
        "BS": ["BS"],
        "PET BRAIN 10MIN": ["10MIN", "BRAIN 10"],
        "PET BRAIN FP-CIT": ["FP-CIT", "FPCIT"],
        "PET Betaben(10 MIN)": ["Betaben"],
        "PET TORSO Onco (1.7)": ["PET TORSO Onco", "TORSO Onco"],
        "PET TORSO Onco (1.7) Radial MIP Range": ["Radial MIP", "MIP Range"],
        "PET TORSO Onco (1.7) Tra Parallel Range": ["Tra Parallel", "TORSO.*Tra"],
        "PET TORSO Onco (1.7) Cor Parallel Range": ["Cor Parallel", "TORSO.*Cor"],
        "PET TORSO Onco (1.7) Sag Parallel Range": ["Sag Parallel", "TORSO.*Sag"],
        "Fused Tra Parallel Range": ["Fused Tra"]
    }
    
    # 첫 클릭 여부
    first_click = True
    selected_count = 0
    
    # 우선 순위 높은 시리즈 먼저 처리
    for series_name in priority_series:
        if series_name in series_info:
            keywords = series_keywords.get(series_name, [series_name])
            found = False
            
            # 테이블 모든 행 스캔
            for row in range(25):  # 대략 25행 정도 검색
                y_pos = start_y + (row * row_height)
                left = table_region[0]
                top = y_pos - 10
                right = left + table_region[2]  # 오른쪽 좌표는 왼쪽 + 너비
                bottom = top + 20
                row_region = (left, top, right, bottom)
                
                try:
                    row_img = ImageGrab.grab(bbox=row_region)
                    row_text = get_text_from_image(row_img)
                    
                    # 키워드 매칭
                    for keyword in keywords:
                        if keyword in row_text:
                            log(f"✅ 시리즈 '{series_name}' 발견: 행 {row}, 키워드 '{keyword}'")
                            
                            if first_click:
                                pyautogui.click(base_x, y_pos)
                                first_click = False
                            else:
                                pyautogui.keyDown('ctrl')
                                pyautogui.click(base_x, y_pos)
                                pyautogui.keyUp('ctrl')
                            
                            selected_count += 1
                            time.sleep(0.3)
                            found = True
                            break
                    
                    if found:
                        break
                        
                except Exception as e:
                    log(f"⚠️ 행 {row} 분석 중 오류: {e}")
                    continue
    
    # 우선순위에 없는 나머지 시리즈 처리
    for series_name in series_info:
        if series_name not in priority_series:
            keywords = series_keywords.get(series_name, [series_name])
            found = False
            
            # 테이블 모든 행 스캔
            for row in range(25):
                y_pos = start_y + (row * row_height)
                row_region = (table_region[0], y_pos - 10, table_region[2], 20)
                
                try:
                    row_img = ImageGrab.grab(bbox=row_region)
                    row_text = get_text_from_image(row_img)
                    
                    # 키워드 매칭
                    for keyword in keywords:
                        if keyword in row_text:
                            log(f"✅ 시리즈 '{series_name}' 발견: 행 {row}, 키워드 '{keyword}'")
                            
                            if first_click:
                                pyautogui.click(base_x, y_pos)
                                first_click = False
                            else:
                                pyautogui.keyDown('ctrl')
                                pyautogui.click(base_x, y_pos)
                                pyautogui.keyUp('ctrl')
                            
                            selected_count += 1
                            time.sleep(0.3)
                            found = True
                            break
                    
                    if found:
                        break
                        
                except Exception as e:
                    log(f"⚠️ 행 {row} 분석 중 오류: {e}")
                    continue
    
    log(f"✅ {selected_count}개 시리즈 선택 완료")
    return selected_count > 0

# 텍스트 직접 찾아서 시리즈 선택
def select_series_by_text_search(target_series):
    """
    시리즈 테이블에서 텍스트를 직접 검색하여 시리즈를 선택합니다.
    """
    log(f"🔍 텍스트 검색으로 시리즈 선택 시작...")
    log(f"🔍 선택할 시리즈 목록: {target_series}")
    
    try:
        # 시리즈 테이블 영역 스크린샷
        series_table_region = (800, 80, 700, 600)  # 영역 조정 필요
        screenshot = ImageGrab.grab(bbox=series_table_region)
        screenshot.save("C:\\Users\\BRMH\\Desktop\\syn\\series_table_search.png")
        
        # OCR로 텍스트 추출
        series_text = get_text_from_image(screenshot)
        
        if not series_text:
            log("⚠️ 시리즈 테이블 텍스트를 감지할 수 없습니다. 대체 방법 사용")
            return search_and_click_series({series: {"series_number": "N/A"} for series in target_series})
        
        # 패턴 매칭으로 시리즈 찾기
        found_series = find_series_patterns(series_text, target_series)
        
        if not found_series:
            log("⚠️ 패턴 매칭으로 시리즈를 찾을 수 없습니다. 대체 방법 사용")
            return search_and_click_series({series: {"series_number": "N/A"} for series in target_series})
        
        # 발견된 시리즈 클릭하여 선택
        success = select_series_by_click(found_series)
        
        # 실패 시 대안 방법 시도
        if not success:
            log("⚠️ 위치 기반 선택 실패, 행별 검색 방법 시도...")
            success = search_and_click_series(found_series)
            
            if not success:
                log("⚠️ 행별 검색 방법도 실패, 대체 번호로 선택 시도...")
                # 시리즈 번호 직접 추정 (공통적인 시리즈 번호)
                fallback_numbers = {
                    "Patient Protocol": 502,
                    "CT TORSO iMAR": 4,
                    "CT BRAIN": 4,
                    "BRAIN MIP": 1028,
                    "BF": 1009,
                    "BT": 1013,
                    "BC": 1018,
                    "BS": 1023,
                    "PET BRAIN 10MIN": 3,
                    "PET BRAIN FP-CIT": 3,
                    "PET Betaben(10 MIN)": 3,
                    "PET TORSO Onco (1.7)": 8,
                    "PET TORSO Onco (1.7) Tra Parallel Range": 1012,
                    "PET TORSO Onco (1.7) Cor Parallel Range": 1028,
                    "PET TORSO Onco (1.7) Sag Parallel Range": 1020,
                    "PET TORSO Onco (1.7) Radial MIP Range": 1010,
                    "Fused Tra Parallel Range": 1014,
                }
                
                # 대체 정보로 시리즈 정보 구성
                fallback_series = {}
                for series_name in target_series:
                    if series_name in fallback_numbers:
                        fallback_series[series_name] = {
                            "series_number": str(fallback_numbers[series_name]),
                            "text": series_name
                        }
                
                # 대체 정보로 선택 시도
                select_series_by_click(fallback_series)
        
        return True
    except Exception as e:
        log(f"⚠️ 텍스트 검색 중 오류 발생: {e}")
        # 오류 발생 시 대체 선택 방법 시도
        return search_and_click_series({series: {"series_number": "N/A"} for series in target_series})

# STEP 2: 검사 유형 감지 및 시리즈 선택
def step_2_detect_and_select_series():
    try:
        # 검사 유형 감지
        study_type = detect_study_type()
        
        # 검사 유형에 맞는 시리즈 선택 규칙 적용
        target_series = select_series_by_rules(study_type)
        
        # 모든 선택 취소 (빈 공간 클릭)
        pyautogui.click(100, 100)
        time.sleep(0.5)
        
        # 텍스트 검색으로 시리즈 선택
        success = select_series_by_text_search(target_series)
        
        if not success:
            log("⚠️ 모든 선택 방법 실패. 마지막 대안으로 특별 처리 시도...")
            # 하드코딩된 위치로 클릭 시도
            # Patient Protocol 먼저 선택
            pyautogui.click(1000, 250)  # 대략적인 Patient Protocol 위치
            time.sleep(0.5)
            
            # CT 시리즈 선택
            pyautogui.keyDown('ctrl')
            pyautogui.click(1000, 300)  # 대략적인 CT 시리즈 위치
            pyautogui.keyUp('ctrl')
            time.sleep(0.3)
            
            # 다른 시리즈들 선택 (테이블의 다양한 위치 클릭)
            for y_offset in [200, 220, 240, 260, 280, 320, 340, 360]:
                pyautogui.keyDown('ctrl')
                pyautogui.click(1000, y_offset)
                pyautogui.keyUp('ctrl')
                time.sleep(0.2)
        
        return True
    except Exception as e:
        log(f"⚠️ 시리즈 선택 중 오류 발생: {e}")
        # 오류 발생 시 최소한의 기본 시리즈 선택 시도
        try:
            # Patient Protocol 선택
            pyautogui.click(1000, 250)
            time.sleep(0.5)
            
            # CT 시리즈 선택
            pyautogui.keyDown('ctrl')
            pyautogui.click(1000, 300)
            pyautogui.keyUp('ctrl')
            
            log("⚠️ 기본 시리즈 선택 완료 (오류 복구)")
            return True
        except:
            log("❌ 최소 시리즈 선택도 실패")
            return False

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
    log("🚀 Siemens 자동화 매크로 시작 (텍스트 기반 개선 버전)")

    try:
        step_or_exit(step_1_wait_for_series, "1. 시리즈 생성 대기")
        step_or_exit(step_2_detect_and_select_series, "2. 검사 유형 감지 및 시리즈 선택")
        step_or_exit(step_3_click_export_button, "3. Export 버튼 클릭")
        step_or_exit(step_4_confirm_and_click_export, "4. Export 실행")
        
        log("🎉 모든 단계 완료! Export 성공!")
    except Exception as e:
        log(f"⚠️ 매크로 실행 중 오류 발생: {e}")
        sys.exit(1)