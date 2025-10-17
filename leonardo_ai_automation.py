import os
import pandas as pd
import time
from pathlib import Path
import threading
import psutil
import shutil
import nltk
import re
from nltk.tokenize import sent_tokenize
import pyperclip
import pyautogui

from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException
from selenium.common.exceptions import ElementNotInteractableException,TimeoutException
from selenium.common.exceptions import StaleElementReferenceException

drivers = ['']*8
element_lock = threading.Lock()



def move_latest_image(downloaded_image_path, destination_path, i):

    # Check if the downloaded image path exists and it is a directory
    if os.path.exists(downloaded_image_path) and os.path.isdir(downloaded_image_path):

        # Get a list of all files in the downloaded image path
        files = os.listdir(downloaded_image_path)

        # Filter out only image files
        image_files = [file for file in files if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp'))]
        
        # Check if there are any image files
        if not image_files:
            print("No image found in the specified path.")
            return
        
        # Get the latest image file based on modification time
        latest_image = max(image_files, key=lambda x: os.path.getmtime(os.path.join(downloaded_image_path, x)))

        print("latest_image name:", latest_image)

        name, extension = os.path.splitext(latest_image)

        newname = 'image_' + str(i)
         
        latest_image_new = newname + '.jpg'
        print("latest_image new name:", latest_image_new)
        
        os.rename(os.path.join(downloaded_image_path, latest_image), os.path.join(downloaded_image_path,latest_image_new))
        # Move the latest image to the destination path
        print("latest_image name after rename:", latest_image_new)
        if os.path.isfile(os.path.join(downloaded_image_path, latest_image_new)):
           shutil.move(os.path.join(downloaded_image_path, latest_image_new), os.path.join(destination_path, latest_image_new))

        print("Latest image moved successfully!")

    else:
        print("The specified path does not exist or is not a directory.")

def generate_images(source_folder, dir_name):

        
        #source_folder = '/home/sourojit/Documents/MyOwnwork/scraping/Codes/NEWS_Organise'
        downloaded_image_path = "/home/sourojit/Downloads/"           
        source_path = os.path.join(source_folder,dir_name)
        source_file_name = 'input_sentences_to_image_model.xlsx'
        source_file_path = os.path.join(source_path, source_file_name)
        column_name = 'Sentence'
        images_folder_path = os.path.join(source_path, "images")
    
        # Check if the "images" folder already exists
        if not os.path.exists(images_folder_path):
           # Create the "images" folder
           os.makedirs(images_folder_path)
           print(f"Images folder created successfully at {images_folder_path}")
        else:
           print("Images folder already exists.")

        destination_path = images_folder_path
        if os.path.isfile(source_file_path):
           excel_file = source_file_path
           df = pd.read_excel(excel_file)
           # Check if the specified column exists
           if column_name not in df.columns:                      
              print(f"Column '{column_name}' not found in the Excel file.")
           for index, row in df.iterrows():
               # Extract data from the specified column
               cell_value = row[column_name]
               prompt = cell_value
               words = prompt.split()
    
               # Check if the number of words is less than 5
               if len(words) < 5:
                  print("Skipping sentence: Less than 5 words.")

               else :
                  print(f"Row {index + 1}: {cell_value}")
                  #sentence = row['sentence']  # Extract the sentence from the 'sentence' column
                  sentence = prompt
                  # Copy the sentence to the clipboard
                  pyperclip.copy(sentence)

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
                  
                  move_latest_image(downloaded_image_path, destination_path, index+1)
                  
                  time.sleep(4)
                  
        #driver.close()

def process_images(parent_folder,destination_folder, i):
    global drivers
    #drivers[i-1] = initialise_image_model()
    
    time.sleep(20)
    for root, dirs, files in os.walk(parent_folder):  

              # Iterate through the subdirectories
              #print('################DIR##############',dirs)

              for dir_name,j in zip(dirs,range(len(dirs))):
                  
                  if (j+1)%8 == i :
                     destination_path = os.path.join(destination_folder, dir_name)
                     dir_path = os.path.join(root, dir_name)
                     generate_images(parent_folder,dir_name)
                     shutil.move(dir_path,destination_path)

def my_image_task(stop_event):

    while not stop_event.is_set():
 
          # Example usage
          parent_folder = '/home/sourojit/Documents/MyOwnwork/scraping/Codes/NEWS_Organise'  # Replace this with the path to your folder
          destination_folder = '/home/sourojit/Documents/MyOwnwork/scraping/Codes/NEWS_IMAGES'
          #extract_content_from_files(parent_folder,1)
          
          t1 = threading.Thread(target=process_images, args=(parent_folder,destination_folder,1))
          

          t1.start()
          
          t1.join()
          

def image_thread_manager():

    stop_event = threading.Event()
    
    while True:
          # Create and start the thread
          task_thread = threading.Thread(target=my_image_task, args=(stop_event,))
          task_thread.start()
          #my_task(stop_event)
          # Let the thread run for 5 minutes (300 seconds)
          time.sleep(60000)
        
          # Set the event to stop the thread
          stop_event.set()
          task_thread.join()  # Wait for the thread to finish
          print("Task paused...")
        
          # Clear the event for the next cycle
          stop_event.clear()
        
          # Stop for 1 minute (60 seconds)
          time.sleep(100)

image_thread_manager()
