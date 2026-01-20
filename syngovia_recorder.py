import pyautogui
import keyboard
import time
import os
import logging
from datetime import datetime
import json
import threading
import numpy as np
from PIL import ImageGrab, Image
import cv2

# 로그 설정
log_dir = "C:\\Users\\BRMH\\Desktop\\syn\\macro_logs"
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, f"syngovia_recorder_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)

# 이미지 저장 디렉토리
screenshots_dir = "C:\\Users\\BRMH\\Desktop\\syn\\macro_screenshots"
os.makedirs(screenshots_dir, exist_ok=True)

# 기록된 액션
recorded_actions = []
is_recording = False
current_mouse_position = (0, 0)  # 현재 마우스 위치 추적

def mouse_listener():
    """마우스 위치를 실시간으로 추적하는 스레드 함수"""
    global current_mouse_position, is_recording
    
    while is_recording:
        try:
            x, y = pyautogui.position()
            current_mouse_position = (x, y)
            time.sleep(0.05)  # 50ms 간격으로 위치 체크
        except:
            pass

def take_screenshot(prefix):
    """현재 화면의 스크린샷 저장"""
    timestamp = datetime.now().strftime('%H_%M_%S')
    filename = f"{prefix}_{len(recorded_actions)}_{timestamp}.png"
    try:
        screenshot = pyautogui.screenshot()
        filepath = os.path.join(screenshots_dir, filename)
        screenshot.save(filepath)
        return filename
    except Exception as e:
        logging.error(f"Error taking screenshot: {str(e)}")
        return None

def on_mouse_click(x, y, button, pressed):
    """마우스 클릭 이벤트 핸들러"""
    global is_recording
    
    if not is_recording or not pressed:
        return
    
    try:
        # 클릭 발생 시
        button_name = button.name if hasattr(button, 'name') else str(button)
        timestamp = datetime.now().strftime('%H_%M_%S')
        screenshot_name = take_screenshot("mouse")
        
        action = {
            'type': 'mouse',
            'action': 'click',
            'button': button_name,
            'position': (x, y),
            'time': timestamp,
            'screenshot': screenshot_name
        }
        
        recorded_actions.append(action)
        
        log_message = f"마우스 입력: 마우스 위치=({x}, {y}), 마우스 클릭({button_name} click), 시간={timestamp}, 스크린샷={screenshot_name}"
        logging.info(log_message)
        print(log_message)
    except Exception as e:
        logging.error(f"Error recording mouse click: {str(e)}")

def on_key_press(event):
    """키보드 이벤트 핸들러"""
    global is_recording, current_mouse_position
    
    if not is_recording:
        return
    
    try:
        # F10 키로 기록 중지
        if event.name == 'f10':
            stop_recording()
            return
            
        # 일반 키 입력 처리
        timestamp = datetime.now().strftime('%H_%M_%S')
        x, y = current_mouse_position
        screenshot_name = take_screenshot("key")
        
        action = {
            'type': 'keyboard',
            'key': event.name,
            'position': current_mouse_position,  # 키 입력 시 마우스 위치
            'time': timestamp,
            'screenshot': screenshot_name
        }
        
        recorded_actions.append(action)
        
        log_message = f"키 입력: 키='{event.name}', 마우스 위치=({x}, {y}), 시간={timestamp}, 스크린샷={screenshot_name}"
        logging.info(log_message)
        print(log_message)
    except Exception as e:
        logging.error(f"Error recording key press: {str(e)}")

def start_recording():
    """사용자 동작 기록 시작"""
    global is_recording, recorded_actions
    
    if is_recording:
        return
    
    is_recording = True
    recorded_actions = []
    
    print("\n=== 기록 시작됨 ===")
    print("작업을 수행하세요. 기록을 중지하려면 F10 키를 누르세요.\n")
    logging.info("Recording started. Press F10 to stop recording.")
    
    # 키보드 이벤트 리스너 설정
    keyboard.on_press(on_key_press)
    
    # 마우스 위치 추적 스레드 시작
    mouse_thread = threading.Thread(target=mouse_listener)
    mouse_thread.daemon = True
    mouse_thread.start()
    
    # 마우스 클릭 리스너 설정
    from pynput.mouse import Listener
    listener = Listener(on_click=on_mouse_click)
    listener.start()
    
    # 초기 스크린샷
    take_screenshot("start")
    
    # 사용자가 F10을 누를 때까지 대기
    while is_recording:
        time.sleep(0.1)
    
    # 리스너 정리
    listener.stop()
    keyboard.unhook_all()

def stop_recording():
    """사용자 동작 기록 중지"""
    global is_recording
    
    if not is_recording:
        return
    
    is_recording = False
    take_screenshot("end")  # 종료 시 스크린샷
    
    print("\n=== 기록 중지됨 ===")
    logging.info("Recording stopped.")
    
    # 기록 저장
    save_recording()
    
    # 매크로 생성
    print("\n=== 매크로 스크립트 생성 중... ===")
    generate_macro_script()
    
    print("\n=== 완료 ===")
    print(f"로그 파일: {log_file}")
    print(f"스크린샷: {screenshots_dir}")

def save_recording():
    """기록된 액션을 JSON 파일로 저장"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    recording_file = os.path.join(log_dir, f"recording_{timestamp}.json")
    
    recording_data = {
        'actions': recorded_actions,
        'start_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'screen_size': pyautogui.size()
    }
    
    try:
        with open(recording_file, 'w', encoding='utf-8') as f:
            json.dump(recording_data, f, indent=2, ensure_ascii=False)
        print(f"기록 JSON 저장됨: {recording_file}")
        logging.info(f"Recording saved to {recording_file}")
    except Exception as e:
        logging.error(f"Error saving recording: {str(e)}")

def generate_macro_script():
    """기록된 액션을 기반으로 매크로 스크립트 생성"""
    if not recorded_actions:
        logging.warning("No actions recorded. Cannot generate macro script.")
        return
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    script_file = os.path.join("C:\\Users\\BRMH\\Desktop\\syn", f"syngovia_macro_{timestamp}.py")
    
    # 매크로 스크립트 내용 생성
    script_content = """import pyautogui
import time
import logging
import os
from datetime import datetime
import cv2
import numpy as np

# 로그 설정
log_dir = "C:\\\\Users\\\\BRMH\\\\Desktop\\\\syn\\\\logs"
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, f"syngovia_macro_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)

# 스크린샷 디렉토리
screenshots_dir = "C:\\\\Users\\\\BRMH\\\\Desktop\\\\syn\\\\macro_screenshots"

def find_image_on_screen(image_path, confidence=0.8, timeout=10):
    \"\"\"
    화면에서 이미지를 찾아 위치 반환
    \"\"\"
    if not os.path.exists(image_path):
        logging.error(f"Image not found: {image_path}")
        return None
    
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            location = pyautogui.locateOnScreen(image_path, confidence=confidence)
            if location:
                return location
        except Exception as e:
            logging.error(f"Error finding image: {str(e)}")
        
        time.sleep(0.5)
    
    return None

def find_and_click_image(image_path, click_offset=(0, 0), confidence=0.8, button='left'):
    \"\"\"
    화면에서 이미지를 찾아 클릭
    \"\"\"
    location = find_image_on_screen(image_path, confidence)
    
    if location:
        center_x = location.left + location.width // 2
        center_y = location.top + location.height // 2
        
        # 오프셋 적용
        click_x = center_x + click_offset[0]
        click_y = center_y + click_offset[1]
        
        # 클릭
        pyautogui.click(click_x, click_y, button=button)
        logging.info(f"Clicked {button} at ({click_x}, {click_y}) based on image {os.path.basename(image_path)}")
        return True
    
    logging.warning(f"Image not found: {os.path.basename(image_path)}")
    return False

def run_macro():
    \"\"\"
    Syngovia 워크플로우 매크로 실행
    \"\"\"
    logging.info("Starting Syngovia macro")
    print("매크로 실행 중... 중지하려면 Ctrl+C를 누르세요.")
    
    # 실행 전 대기 (사용자가 준비할 시간)
    print("3초 후 매크로가 시작됩니다...")
    time.sleep(3)
    
"""
    
    # 각 액션에 대한 코드 추가
    for i, action in enumerate(recorded_actions):
        if action['type'] == 'mouse' and action['action'] == 'click':
            screenshot_path = os.path.join(screenshots_dir, action['screenshot'])
            script_content += f"    # 액션 {i+1}: 마우스 클릭 ({action['button']})\n"
            script_content += f"    # 원래 위치: {action['position']}\n"
            script_content += f"    # 스크린샷: {action['screenshot']}\n"
            
            # 이미지 인식 기반 클릭
            script_content += f"    image_path = os.path.join(screenshots_dir, '{action['screenshot']}')\n"
            script_content += f"    if os.path.exists(image_path):\n"
            script_content += f"        find_and_click_image(image_path, button='{action['button']}')\n"
            script_content += f"    else:\n"
            script_content += f"        # 이미지가 없는 경우 좌표 기반 클릭 (대체 방법)\n"
            script_content += f"        pyautogui.click({action['position'][0]}, {action['position'][1]}, button='{action['button']}')\n"
            script_content += f"        logging.info(f\"Clicked at {action['position']} using coordinates\")\n"
            script_content += f"    time.sleep(1)\n\n"
        
        elif action['type'] == 'keyboard':
            script_content += f"    # 액션 {i+1}: 키 입력 ('{action['key']}')\n"
            script_content += f"    # 마우스 위치: {action['position']}\n"
            script_content += f"    # 스크린샷: {action['screenshot']}\n"
            
            # 마우스 위치로 먼저 이동
            script_content += f"    pyautogui.moveTo({action['position'][0]}, {action['position'][1]})\n"
            
            # 키 입력
            if len(action['key']) == 1:  # 단일 문자
                script_content += f"    pyautogui.write('{action['key']}')\n"
            else:  # 특수 키
                script_content += f"    pyautogui.press('{action['key']}')\n"
            script_content += f"    logging.info(f\"Pressed key '{action['key']}' at position {action['position']}\")\n"
            script_content += f"    time.sleep(0.5)\n\n"
    
    # 스크립트 종료 부분
    script_content += """
if __name__ == "__main__":
    try:
        run_macro()
        print("매크로 실행 완료!")
    except KeyboardInterrupt:
        print("사용자에 의해 매크로가 중지되었습니다.")
    except Exception as e:
        logging.error(f"Error running macro: {str(e)}")
        print(f"매크로 실행 중 오류 발생: {str(e)}")
"""
    
    # 스크립트 파일 저장
    try:
        with open(script_file, 'w', encoding='utf-8') as f:
            f.write(script_content)
        print(f"매크로 스크립트 생성됨: {script_file}")
        logging.info(f"Macro script generated: {script_file}")
    except Exception as e:
        logging.error(f"Error generating macro script: {str(e)}")
        print(f"매크로 스크립트 생성 중 오류: {str(e)}")

def main():
    """메인 함수"""
    print("\n=== Syngovia 워크플로우 레코더 ===")
    print("이 프로그램은 Syngovia 작업 흐름을 기록하고 매크로를 생성합니다.")
    print("기록 중에는 모든 마우스 클릭과 키보드 입력이 저장됩니다.")
    print("기록을 중지하려면 F10 키를 누르세요.\n")
    
    # 필요한 패키지 확인
    try:
        import pynput
    except ImportError:
        print("pynput 패키지가 필요합니다. 다음 명령어로 설치하세요:")
        print("pip install pynput")
        return
    
    input("준비되면 Enter 키를 누르세요...")
    
    # 기록 시작
    start_recording()

if __name__ == "__main__":
    main()
