import pyautogui
import time
import logging
import subprocess
import psutil
import os
from datetime import datetime
import ctypes
import sys
import cv2
import numpy as np
from PIL import Image
import io

# Configure logging with file output
log_file = f"C:\\Users\\BRMH\\Desktop\\syn\\emr_login_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def log(msg, level='info'):
    """
    로그 레벨에 따라 메시지를 기록
    """
    if level == 'debug':
        logging.debug(msg)
    elif level == 'warning':
        logging.warning(msg)
    elif level == 'error':
        logging.error(msg)
    else:
        logging.info(msg)

def is_his_running():
    """
    HIS.exe 프로세스가 실행 중인지 확인
    """
    try:
        for proc in psutil.process_iter(['name']):
            if proc.info['name'] and "HIS.exe" in proc.info['name']:
                return True
    except Exception as e:
        log(f"Error checking HIS process: {e}", 'error')
    return False

def start_his():
    """
    HIS.Start.exe 바로가기를 실행
    """
    his_path = "C:\\Users\\BRMH\\Desktop\\syn\\HIS.Start.exe.lnk"
    
    try:
        # 파일 존재 여부 확인
        if not os.path.exists(his_path):
            log(f"Error: HIS.Start.exe shortcut not found at {his_path}", 'error')
            return False
            
        # 이미 실행 중인 프로세스 확인
        if is_his_running():
            log("HIS.exe is already running")
            return True
        
        # 프로세스 실행
        log("Starting HIS.Start.exe with high priority...")
        os.system(f'start "" /HIGH "{his_path}"')
        return True
        
    except Exception as e:
        log(f"Error starting HIS: {str(e)}", 'error')
        return False

def wait_for_his_process(timeout=30):
    """
    HIS.exe 프로세스가 실행되고 있는지 확인
    """
    log("Waiting for HIS.exe process...")
    start_time = time.time()
    check_interval = 0.5
    
    while time.time() - start_time < timeout:
        if is_his_running():
            log("HIS.exe process found!")
            time.sleep(1)  # 프로세스 초기화 대기
            return True
            
        # 경과 시간에 따라 대기 간격 조정
        elapsed = time.time() - start_time
        if elapsed > 15:
            check_interval = 2.0
        elif elapsed > 5:
            check_interval = 1.0
            
        time.sleep(check_interval)
    
    log(f"Timeout ({timeout}s) waiting for HIS.exe process", 'warning')
    return False

def find_and_click_image(image_path, confidence=0.7, timeout=10, region=None, click=True, message=""):
    """
    이미지를 찾아서 클릭하는 함수 (타임아웃 기능 포함)
    
    Args:
        image_path: 찾을 이미지 경로
        confidence: 이미지 유사도 임계값 (0.0~1.0)
        timeout: 최대 대기 시간(초)
        region: 검색 영역 (left, top, width, height)
        click: 찾은 이미지를 클릭할지 여부
        message: 로그에 표시할 메시지
        
    Returns:
        이미지를 찾았으면 위치 정보, 못 찾았으면 None
    """
    if not os.path.exists(image_path):
        log(f"Image not found: {image_path}", 'error')
        return None
        
    log(f"Looking for image: {message if message else os.path.basename(image_path)}")
    
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            location = pyautogui.locateOnScreen(
                image_path, 
                confidence=confidence, 
                grayscale=True,
                region=region
            )
            
            if location:
                if click:
                    center = pyautogui.center(location)
                    pyautogui.click(center)
                    log(f"Clicked on {message if message else os.path.basename(image_path)}")
                return location
                
        except Exception as e:
            log(f"Error finding image: {e}", 'error')
            
        time.sleep(0.5)
    
    log(f"Could not find image: {message if message else os.path.basename(image_path)}", 'warning')
    return None

def save_reference_images():
    """
    현재 화면에서 참조 이미지를 저장하는 함수 
    (최초 실행 시 필요한 이미지를 저장하는 용도)
    """
    images_dir = "C:\\Users\\BRMH\\Desktop\\syn\\ref_images"
    os.makedirs(images_dir, exist_ok=True)
    
    # 스크린샷 캡처
    screenshot = pyautogui.screenshot()
    
    # 화살표 버튼 저장 (예상 위치)
    try:
        # 실제 환경에 맞게 좌표 조정 필요
        arrow_region = (180, 330, 50, 50)
        arrow = screenshot.crop(arrow_region)
        arrow.save(os.path.join(images_dir, "emr_left_arrow.png"))
        
        # ID 필드 저장
        id_field_region = (200, 310, 250, 40)
        id_field = screenshot.crop(id_field_region)
        id_field.save(os.path.join(images_dir, "id_field.png"))
        
        # PW 필드 저장
        pw_field_region = (200, 345, 250, 40)
        pw_field = screenshot.crop(pw_field_region)
        pw_field.save(os.path.join(images_dir, "pw_field.png"))
        
        # 로그인 버튼 저장
        login_button_region = (330, 380, 100, 40)
        login_button = screenshot.crop(login_button_region)
        login_button.save(os.path.join(images_dir, "login_button.png"))
        
        log("Reference images saved successfully")
        return True
    except Exception as e:
        log(f"Error saving reference images: {e}", 'error')
        return False

def take_screenshot_for_debugging(name):
    """
    디버깅용 스크린샷 저장
    """
    try:
        debug_dir = "C:\\Users\\BRMH\\Desktop\\syn\\debug"
        os.makedirs(debug_dir, exist_ok=True)
        
        screenshot = pyautogui.screenshot()
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        screenshot.save(os.path.join(debug_dir, f"{name}_{timestamp}.png"))
        log(f"Debug screenshot saved: {name}_{timestamp}.png")
    except Exception as e:
        log(f"Error saving debug screenshot: {e}", 'error')

def wait_for_emr_screen(timeout=30):
    """
    EMR 화면이 실제로 준비될 때까지 대기
    좌우 화살표 이미지를 찾아 화면이 준비되었는지 확인
    """
    log("Waiting for EMR screen to be ready...")
    start_time = time.time()
    arrow_paths = [
        "C:\\Users\\BRMH\\Desktop\\syn\\ref_images\\emr_left_arrow.png",
        "C:\\Users\\BRMH\\Desktop\\syn\\ref_images\\emr_right_arrow.png"
    ]
    
    # 이미지가 없으면 저장
    for arrow_path in arrow_paths:
        if not os.path.exists(os.path.dirname(arrow_path)):
            os.makedirs(os.path.dirname(arrow_path), exist_ok=True)
    
    while time.time() - start_time < timeout:
        # 디버깅용 스크린샷
        if time.time() - start_time > 10:  # 10초 이상 대기 중이면 디버깅 스크린샷 저장
            take_screenshot_for_debugging("waiting_for_emr_screen")
        
        # 화살표 이미지 찾기
        for arrow_path in arrow_paths:
            try:
                if os.path.exists(arrow_path):
                    location = pyautogui.locateOnScreen(
                        arrow_path,
                        confidence=0.7,
                        grayscale=True
                    )
                    if location:
                        log(f"EMR screen is ready! Found {os.path.basename(arrow_path)}")
                        time.sleep(0.5)  # 화면 안정화 대기
                        return True
            except Exception as e:
                log(f"Error checking for EMR screen: {e}", 'error')
        
        # 화살표 이미지가 없거나 찾지 못한 경우, 화면 캡처 시도
        if not all(os.path.exists(path) for path in arrow_paths):
            try:
                save_arrow_images()
            except Exception as e:
                log(f"Error saving arrow images: {e}", 'error')
        
        time.sleep(1)
    
    log(f"Timeout waiting for EMR screen after {timeout} seconds", 'warning')
    return False

def save_arrow_images():
    """
    화살표 이미지 저장
    """
    try:
        images_dir = "C:\\Users\\BRMH\\Desktop\\syn\\ref_images"
        os.makedirs(images_dir, exist_ok=True)
        
        screenshot = pyautogui.screenshot()
        
        # 왼쪽 화살표 - 로그인 창의 예상 위치
        left_arrow_region = (180, 330, 30, 30)
        left_arrow = screenshot.crop(left_arrow_region)
        left_arrow.save(os.path.join(images_dir, "emr_left_arrow.png"))
        
        # 오른쪽 화살표 - 로그인 창의 예상 위치
        right_arrow_region = (220, 330, 30, 30)
        right_arrow = screenshot.crop(right_arrow_region)
        right_arrow.save(os.path.join(images_dir, "emr_right_arrow.png"))
        
        log("Arrow images saved successfully")
    except Exception as e:
        log(f"Error saving arrow images: {e}", 'error')

def login_to_emr():
    """
    EMR 로그인 함수 (화살표 이미지 확인 후 로그인)
    """
    try:
        log("Starting EMR login process...")
        
        # 1. HIS 프로세스 확인 및 시작
        if not is_his_running():
            log("HIS not running, starting it...")
            if not start_his():
                log("Failed to start HIS", 'error')
                return False
            
            # HIS 프로세스가 실행될 때까지 대기 (최대 2번 재시도)
            retries = 0
            while not wait_for_his_process(timeout=15) and retries < 2:
                log(f"Retry #{retries+1} to start HIS...")
                start_his()
                retries += 1
                
            if not is_his_running():
                log("Failed to start HIS after multiple attempts", 'error')
                return False
        
        # 2. EMR 화면이 준비될 때까지 대기
        if not wait_for_emr_screen(timeout=30):
            log("Failed to detect EMR screen", 'error')
            take_screenshot_for_debugging("emr_screen_not_detected")
            return False
        
        # 3. 로그인 정보 입력
        log("Entering login credentials...")
        
        # 화살표 이미지 위치로 기준점 설정
        arrow_img = "C:\\Users\\BRMH\\Desktop\\syn\\ref_images\\emr_left_arrow.png"
        arrow_location = None
        
        try:
            if os.path.exists(arrow_img):
                arrow_location = pyautogui.locateOnScreen(
                    arrow_img,
                    confidence=0.7,
                    grayscale=True
                )
        except Exception as e:
            log(f"Error finding arrow location: {e}", 'error')
        
        if arrow_location:
            # 화살표 기준으로 상대적 위치 계산
            arrow_center = pyautogui.center(arrow_location)
            
            # ID 입력 필드 (화살표 우측 상단)
            id_x = arrow_center.x + 30
            id_y = arrow_center.y - 30
            pyautogui.click(id_x, id_y)
            time.sleep(0.5)
            pyautogui.write("20842")
            time.sleep(0.5)
            
            # 비밀번호 입력 필드 (화살표 우측)
            pw_x = arrow_center.x + 50
            pw_y = arrow_center.y
            pyautogui.click(pw_x, pw_y)
            time.sleep(0.5)
            pyautogui.write("@kjh425304")
            time.sleep(0.5)
            
            # 로그인 버튼 (화살표 우측 하단)
            login_x = arrow_center.x + 100
            login_y = arrow_center.y + 50
            pyautogui.click(login_x, login_y)
        else:
            # 화살표를 찾지 못한 경우 고정 좌표 사용
            log("Using fixed coordinates as fallback", 'warning')
            
            # ID 입력
            pyautogui.click(214, 323)
            time.sleep(0.5)
            pyautogui.write("20842")
            time.sleep(0.5)
            
            # PW 입력
            pyautogui.click(235, 350)
            time.sleep(0.5)
            pyautogui.write("@kjh425304")
            time.sleep(0.5)
            
            # 로그인 버튼 이미지 확인
            login_button_img = "C:\\Users\\BRMH\\Desktop\\syn\\emr_login.png"
            if os.path.exists(login_button_img):
                login_location = pyautogui.locateOnScreen(
                    login_button_img,
                    confidence=0.8,
                    grayscale=True
                )
                
                if login_location:
                    pyautogui.click(pyautogui.center(login_location))
                else:
                    # 로그인 버튼을 찾지 못한 경우 Enter 키 사용
                    pyautogui.press('enter')
            else:
                # 로그인 버튼 이미지가 없는 경우 Enter 키 사용
                pyautogui.press('enter')
        
        log("Login process completed")
        return True
        
    except Exception as e:
        log(f"Error during login: {e}", 'error')
        return False

def initialize_reference_images(mode="auto"):
    """
    참조 이미지 초기화 함수
    mode: 
        "auto" - 파일이 없을 때만 초기화
        "force" - 항상 초기화
    """
    images_dir = "C:\\Users\\BRMH\\Desktop\\syn\\ref_images"
    os.makedirs(images_dir, exist_ok=True)
    
    if mode == "force" or not all(os.path.exists(os.path.join(images_dir, f)) for f in [
        "arrow_button.png", "id_field.png", "pw_field.png", "login_button.png"
    ]):
        log("Initializing reference images...")
        
        # HIS 실행
        if not is_his_running():
            start_his()
            if not wait_for_his_process(timeout=30):
                log("Failed to start HIS for image initialization", 'error')
                return False
        
        # 초기화를 위한 스크린샷
        save_reference_images()
        log("Reference images initialized")
        return True
    
    return True

if __name__ == "__main__":
    try:
        # 참조 이미지 초기화 (첫 실행 시에만)
        initialize_reference_images()
        
        # 로그인 실행
        login_to_emr()
        
    except Exception as e:
        log(f"Unexpected error: {e}", 'error')
        import traceback
        log(traceback.format_exc(), 'error')
