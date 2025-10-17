from selenium.webdriver.firefox.options import Options
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.support.ui import Select
import os
import pandas as pd
import time
#import pyautogui
import subprocess
from pathlib import Path
import threading
import psutil
import shutil
import nltk
import re
from nltk.tokenize import sent_tokenize
#import pyatspi
#from pyatspi import Registry, KEY_PRESS, KEY_RELEASE
from selenium.common.exceptions import StaleElementReferenceException
import pyperclip
import glob
#import pyttsx3

def process_content(content):

    # Remove all characters except letters, digits, spaces, commas, periods, and exclamation marks
    processed_content = re.sub(r'[^\w\s,.!]', '', content)
    # Replace multiple spaces or newlines with a single space
    processed_content = re.sub(r'\s+', ' ', processed_content).strip()
    return processed_content

def CloseWindow():
    #pyatspi.Registry.generateKeyboardEvent(9, None, pyatspi.KEY_PRESS)  # 9 corresponds to the keysym for Escape
    #pyatspi.Registry.generateKeyboardEvent(9, None, pyatspi.KEY_RELEASE)

    # Optional: Add a brief delay to ensure events are processed
    time.sleep(10)

def convert_ftext_to_audio(source_path):
    '''
    for root, dirs, files in os.walk(directory):  
        # Read the content of the text file
        for dir_name in dirs:
            source_path = os.path.join(directory,dir_name)
    '''         
    for filename in os.listdir(source_path):

        print("<--convert single text to audio starts-->")
        print("Source path :",source_path)
        if filename.endswith("_audio_model.txt"):
           print("filename:",filename)
           fileinput = os.path.join(source_path, filename)
           fileout = os.path.join(source_path, 'out.mp3') 
           print("fileout:",fileout)
           if os.path.exists(fileout):
              print("file already exist")
           else :
              #with open(os.path.join(source_path, filename), 'r', encoding='utf-8') as file:
              subprocess.run(['gtts-cli', '-f', fileinput, '-o', fileout], check=True)
              time.sleep(90)
        print("<--convert single text to audio ends-->")

def convert_mtext_to_audio(source_path):
    '''
    for root, dirs, files in os.walk(directory):  
        # Read the content of the text file
        for dir_name in dirs:
            source_path = os.path.join(directory,dir_name)
    '''         
    for filename in os.listdir(source_path):
        print("<--convert single text to audio starts-->")
        print("Source path :",source_path)
        if filename.endswith("_audio_model.txt"):
           print("filename:",filename)
           fileinput = os.path.join(source_path, filename)
           fileout = os.path.join(source_path, 'out.mp3') 
           print("fileout:",fileout)
           if os.path.exists(fileout):
              print("file already exist")
           else :
              #with open(os.path.join(source_path, filename), 'r', encoding='utf-8') as file:
              os.chdir(source_path)
              subprocess.run(['espeak', '-v', 'en+5', '-p', '01','-s', '125', '-f', filename , '-w', "out.mp3"], check=True)
              os.chdir("/home/sourojit/Documents/MyOwnwork/scraping/Codes/")
              time.sleep(90)
        print("<--convert single text to audio ends-->")


'''
def convert_text_to_audio(source_path):
    
    for root, dirs, files in os.walk(directory):  
        # Read the content of the text file
        for dir_name in dirs:
            source_path = os.path.join(directory,dir_name)
             
    for filename in os.listdir(source_path):

        print("<--convert single text to audio starts-->")
        print("Source path :",source_path)
        if filename.endswith("_audio_model.txt"):
           print("filename:",filename)
           fileinput = os.path.join(source_path, filename)
           with open(fileinput, 'r') as file:
             
                content = file.read()
                print("before processing", content)
                final_content = process_content(content)
                print("after processing", final_content)
                fileinput = os.path.join(source_path, filename)
                fileout = os.path.join(source_path, 'out.mp3') 
                print("fileout:",fileout)
                if os.path.exists(fileout):
                   print("file already exist")
                else :
                   print("audio starts")
                   engine = pyttsx3.init()
                   rate = engine.getProperty('rate')
                   engine.setProperty('rate', 140)
                   #engine.say(final_content) 
                   voices = engine.getProperty('voices')
                   engine.setProperty('voice',voices[12].id) 
                   engine.save_to_file("'"+final_content+"'", "'"+fileout+"'")
                   engine.runAndWait()
                   print("audio ends")
                   time.sleep(30)
        print("<--convert single text to audio ends-->")
'''

directory = "/home/sourojit/Documents/MyOwnwork/scraping/Codes/NEWS_IMAGES"
dest_directory = "/home/sourojit/Documents/MyOwnwork/scraping/Codes/NEWS_AUDIOS"
print("<--convert text to audio starts-->")
#convert_text_to_audio(directory) 
print("<--convert text to audio ends-->")

for root, dirs, files in os.walk(directory):  
        # Read the content of the text file
        count = 0
        for dir_name in dirs:
            print("dir_name:",dir_name)
            count = count + 1
            source_path = os.path.join(directory,dir_name)
            dest_path = os.path.join(dest_directory,dir_name)
            #for filename in os.listdir(source_path): 
            #if filename.endswith(".jpg") :    
            #face_path = os.path.join(source_path, 'face.jpg')
            #gender = gender_detect(face_path)

            if count%2 == 0:
               print('gender_main:Male')
               convert_ftext_to_audio(source_path)
            else :
               print('gender_main:Female')
               convert_ftext_to_audio(source_path)
 
            try:   
               shutil.copytree(source_path,dest_path)
               shutil.rmtree(source_path)
            except FileNotFoundError as e:
               # Handle the case where the file is not found
               print(f"Error: {e}")
                 
                

                


