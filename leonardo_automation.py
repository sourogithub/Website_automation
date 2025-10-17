import pandas as pd
import pyperclip
import pyautogui
import time

# Read the Excel file (Replace with your file path)
file_path = 'path_to_your_excel_file.xlsx'  # Update this with your actual Excel file path
df = pd.read_excel(file_path)

# Delay times (you can adjust these depending on your system speed)
switch_delay = 2  # Time to wait for switching to browser (seconds)
image_gen_delay = 5  # Time to wait for image generation (seconds)

# Coordinates for the input field and download button (replace these with actual values)
input_field_coords = (500, 400)  # X, Y coordinates for the text input field (adjust)
download_button_coords = (600, 800)  # X, Y coordinates for the download button (adjust)

# Go through each sentence in the 'sentence' column
for index, row in df.iterrows():
    sentence = row['sentence']  # Extract the sentence from the 'sentence' column

    # Copy the sentence to the clipboard
    pyperclip.copy(sentence)
    
    # Switch to the browser window (Alt+Tab for Windows, Cmd+Tab for Mac)
    pyautogui.hotkey('alt', 'tab')  # Use 'command', 'tab' for Mac users
    time.sleep(switch_delay)  # Wait for the browser to come into focus

    # Move to the input field and paste the sentence
    pyautogui.click(input_field_coords)  # Move mouse to the input field and click
    pyautogui.hotkey('ctrl', 'v')  # Paste (Use 'command', 'v' for Mac)
    
    # Wait for the image to generate
    time.sleep(image_gen_delay)

    # Click the download button
    pyautogui.click(download_button_coords)  # Move mouse to the download button and click
    
    # Notify the user
    print(f"Processed sentence {index + 1}: {sentence}")
    
    # Optional delay before moving to the next sentence
    time.sleep(2)

print("All sentences have been processed.")

