import pyautogui
import time
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def log(msg):
    logging.info(msg)

def login_to_syngo():
    try:
        log("Starting syngo.via login process...")
        
        # Wait a moment to ensure the window is ready
        time.sleep(1)
        
        # Click password field
        password_x, password_y = 550, 330  # Adjust these coordinates if needed
        pyautogui.click(password_x, password_y)
        time.sleep(0.5)
        
        # Type the password
        password = "1q!Q2w@W4"
        pyautogui.write(password)
        time.sleep(0.5)
        
        # Find and click OK button using image recognition
        ok_button_location = pyautogui.locateOnScreen("C:\\Users\\BRMH\\Desktop\\syn\\ok.png", confidence=0.9)
        if ok_button_location is None:
            log("Could not find OK button!")
            return False
            
        # Click the center of the OK button
        ok_button_center = pyautogui.center(ok_button_location)
        pyautogui.click(ok_button_center)
        
        log("Login attempt completed")
        return True
        
    except Exception as e:
        log(f"Error during login: {e}")
        return False

if __name__ == "__main__":
    # Add a small delay before starting
    time.sleep(2)
    login_to_syngo()

