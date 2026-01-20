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
    his_path = "C:\\Users\\BRMH\\Desktop\\syn\\HIS.Start.exe"
    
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
        arrow.save(os.path.join(images_dir, "arrow_button.png"))
        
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

def login_to_emr():
    """
    EMR 로그인 함수 (이미지 인식 방식)
    """
    try:
        log("Starting EMR login process...")
        
        # 로그인에 필요한 이미지 경로
        images_dir = "C:\\Users\\BRMH\\Desktop\\syn\\ref_images"
        arrow_img = os.path.join(images_dir, "arrow_button.png")
        id_field_img = os.path.join(images_dir, "id_field.png")
        pw_field_img = os.path.join(images_dir, "pw_field.png")
        login_button_img = os.path.join(images_dir, "login_button.png")
        
        # 이미지가 없는 경우 기존 방식으로 진행
        fallback_mode = False
        for img in [arrow_img, id_field_img, pw_field_img, login_button_img]:
            if not os.path.exists(img):
                log(f"Reference image not found: {img}, switching to fallback mode", 'warning')
                fallback_mode = True
                break
        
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
        
        # 2. 로그인 화면 준비
        log("Preparing login window...")
        time.sleep(1.5)  # 화면이 나타날 때까지 대기
        
        # 디버깅용 스크린샷
        take_screenshot_for_debugging("before_login")
        
        if fallback_mode:
            # 고정 좌표 사용 (기존 방식)
            log("Using fixed coordinates (fallback mode)")
            
            # 화살표 버튼 클릭 (예상 위치)
            pyautogui.click(195, 355)
            time.sleep(1)
            
            # ID 입력
            pyautogui.click(214, 323)
            pyautogui.write("20842")
            
            # PW 입력
            pyautogui.press('tab')
            pyautogui.write("@kjh425304")
            
            # 로그인 버튼 클릭
            login_button_location = pyautogui.locateOnScreen(
                "C:\\Users\\BRMH\\Desktop\\syn\\emr_login.png", 
                confidence=0.8,
                grayscale=True
            )
            
            if login_button_location:
                login_button_center = pyautogui.center(login_button_location)
                pyautogui.click(login_button_center)
            else:
                # 로그인 버튼을 찾지 못한 경우 Enter 키 사용
                pyautogui.press('enter')
                log("Used Enter key as fallback")
        else:
            # 이미지 인식 방식
            log("Using image recognition mode")
            
            # 화살표 버튼 클릭
            arrow_location = find_and_click_image(
                arrow_img, 
                confidence=0.7, 
                timeout=5, 
                message="arrow button"
            )
            
            if not arrow_location:
                # 화살표를 찾지 못했다면 로그인 화면이 이미 열려있는지 확인
                log("Arrow not found, checking if login screen is already open")
                time.sleep(1)
            
            # 로그인 화면이 나타날 때까지 잠시 대기
            time.sleep(1.5)
            
            # ID 필드 찾아 클릭하고 입력
            id_field_location = find_and_click_image(
                id_field_img, 
                confidence=0.7, 
                timeout=5, 
                message="ID field"
            )
            
            if id_field_location:
                pyautogui.write("20842")
            else:
                # ID 필드를 찾지 못한 경우 Tab 키 사용
                log("ID field not found, using tab sequence")
                pyautogui.press('tab')
                pyautogui.write("20842")
            
            # PW 필드 찾아 클릭하고 입력
            pw_field_location = find_and_click_image(
                pw_field_img, 
                confidence=0.7, 
                timeout=3, 
                message="Password field"
            )
            
            if pw_field_location:
                pyautogui.write("@kjh425304")
            else:
                # PW 필드를 찾지 못한 경우 Tab 키 사용
                log("PW field not found, using tab")
                pyautogui.press('tab')
                pyautogui.write("@kjh425304")
            
            # 로그인 버튼 찾아 클릭
            login_button_location = find_and_click_image(
                login_button_img, 
                confidence=0.7, 
                timeout=3, 
                message="Login button"
            )
            
            if not login_button_location:
                # 로그인 버튼을 찾지 못한 경우 Enter 키 사용
                log("Login button not found, pressing Enter")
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
