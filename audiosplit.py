from pydub import AudioSegment
from pydub.silence import detect_silence
import numpy as np
import subprocess
import os
import time
import shutil
import datetime
import imageio
import cv2
temp = 0
count = 0
duration = 0

def detect_long_pauses(audio_file, min_silence_len=100, silence_thresh=-40):
    """
    Detect pauses longer than `min_silence_len` milliseconds in the audio file.
    :param audio_file: Path to the audio file
    :param min_silence_len: Minimum length of silence to detect (in milliseconds)
    :param silence_thresh: Silence threshold (in dB)
    :return: List of tuples indicating start and end times (in milliseconds) of detected pauses
    """
    audio = AudioSegment.from_file(audio_file)
    pauses = detect_silence(audio, min_silence_len=min_silence_len, silence_thresh=silence_thresh)
    return pauses

def number_images(folder_path):
    
    image_count = 0
    
    # Iterate through all files in the folder
    for filename in os.listdir(folder_path):
        # Check if the file ends with .jpg (case insensitive)
        if filename.lower().endswith('.jpg'):
            image_count += 1
    
    return image_count

def sorted_pauses(pauses,image_count):
    
    # Sort pauses by the gap between end and start in descending order
    pauses.sort(key=lambda x: x[1] - x[0], reverse=True)
    
    # Ensure final_pauses has exactly image_count tuples
    pauses = pauses[:image_count]
    
    pauses.sort(key=lambda x: x[0])
        
    return pauses

def process_time(time):
    
    seconds = 0

    if type(time) is int:

       seconds = int(time)/1000

    else:

       seconds = int(time[0])/1000

    td = datetime.timedelta(seconds=seconds)
    
    # Convert timedelta to hours, minutes, and seconds
    hours = td.seconds // 3600
    minutes = (td.seconds % 3600) // 60
    seconds = td.seconds % 60
    
    # Format the time string as hh:mm:ss
    time_str = '{:02}:{:02}:{:02}'.format(hours, minutes, seconds)
    
    return time_str

def process_pauses(pauses):

    # Sort pauses by the first element (start) of each tuple
    pauses.sort(key=lambda x: x[0])
    
    # Get the first and last tuple after sorting
    start_pause = pauses[0]
    end_pause = pauses[-1]
    
    return start_pause, end_pause

def process_WMR(audio_WMR_file,start_pause,end_pause):

    output_prefix = ""
    
    # Find the last occurrence of '/' or '\' depending on the platform
    last_slash_index = audio_WMR_file.rfind('/') if '/' in audio_WMR_file else audio_WMR_file.rfind('\\')
    
    if last_slash_index != -1:
        # Extract the path up to (but not including) the last slash
        path_until_last_slash = audio_WMR_file[:last_slash_index]
        output_prefix = path_until_last_slash

    else:
        # If no slash found, return the original full_path
        output_prefix = audio_WMR_file

    
    
    audio = AudioSegment.from_file(audio_WMR_file)

    # Get duration in milliseconds
    length = len(audio)

    start_pause = process_time(start_pause)
    end_pause = process_time(end_pause)
    length = process_time(length)

    timestamps = ['00:00:00', start_pause , end_pause ,  length] 
    # Constructing the FFmpeg commands
    commands = []

    start_clip = ''
    end_clip = ''
    audio_clip = ''

    for i in range(len(timestamps) - 1):
        start_time = timestamps[i]
        end_time = timestamps[i + 1]
        output_file = output_prefix + "/" + f"{i + 1}.mp4"
        
        command = [
            'ffmpeg',
            '-i', audio_WMR_file,
            '-ss', start_time,
            '-to', end_time,
            '-c', 'copy',
            output_file
        ]
        subprocess.run(command, check=True)
        if output_file == f"{output_prefix}/1.mp4":
           start_clip = output_prefix + '/start_clip.mp4'
           shutil.move(output_file , start_clip)
        if output_file == f"{output_prefix}/2.mp4":
           audio_clip = output_prefix + '/audio_WMR.mp4'
           shutil.move(output_file , audio_clip)
        if output_file == f"{output_prefix}/3.mp4":
           end_clip = output_prefix + '/end_clip.mp4'
           shutil.move(output_file , end_clip)

    # Running FFmpeg commands
    '''
    for command in commands:
        subprocess.run(command, check=True)
    '''
    
    
    
    return start_clip, end_clip

def merge_video(folder_path,dir_name):

    previous_folder_path = '/home/sourojit/Documents/MyOwnwork/scraping/Codes/Testing_video/' + dir_name + '/'
    file_path = folder_path + 'list.txt' 

    
    #file_path1 = previous_folder_path + 'list1.txt' 
    mp4_files = [file for file in os.listdir(folder_path) if file.endswith('.mp4')]
    count_mp4 = len(mp4_files)
    '''
    output_line1 = 'file ' + '\'' + start_clip + '\''
    with open(file_path1, 'a') as file:
             file.write(output_line1)
             file.write('\n')
    '''


    for i in range(count_mp4):
        output_line = 'file ' + '\'' + 'out_' + str(i+1) + '.mp4' + '\''
        with open(file_path, 'a') as file:
             file.write(output_line)
             file.write('\n')

    

    time.sleep(5)
    
    output_image = previous_folder_path + 'images.mp4'
    output_audio = previous_folder_path + 'out.mp3'
    #final_video = previous_folder_path + dir_name + '.mp4'
    output_video = previous_folder_path + dir_name + '.mp4'
    #output_video1 = previous_folder_path + 'images.mp4'
    #output_face = previous_folder_path + 'audio_WMR.mp4'
    #output_finalface = previous_folder_path + 'audio_final.mp4'
    # Define the ffmpeg command
    ffmpeg_cmd = [
            'ffmpeg',
            '-f', 'concat',      # input format
            '-i', file_path,  # input file containing list of videos
            '-c', 'copy',        # codec copy (no re-encoding)
            output_image         # output file name
    ]
    subprocess.run(ffmpeg_cmd)
    '''
    ffmpeg_cmd = [
             'ffmpeg',
             '-i', output_face,
             '-filter_complex', '[0:v]crop=200:50:300:100[cropped],[0:v][cropped]overlay=x=300:y=100', 
             '-c:v','libx264',
             output_finalface
    ]
    '''
    #subprocess.run(ffmpeg_cmd)
    '''
    # Define the ffmpeg command
    ffmpeg_cmd = [
        'ffmpeg',
        '-i', output_face,        # Input 1 (video file or stream)
        '-i', output_image,            # Input 2 (video file or stream)
        '-filter_complex', '[0:v]scale=480:360[small];[1:v]scale=1920:1080[large];[large][small]overlay=main_w-overlay_w-10:main_h-overlay_h-10',
        '-c:a', 'aac',
        '-b:a', '256k',
        '-strict', 'experimental',
        output_video1              # Output file name
    ]
    subprocess.run(ffmpeg_cmd)
    '''
    # Define the ffmpeg command
    ffmpeg_cmd = [
         'ffmpeg',
         '-i', output_image,   # input video file
         '-i', output_audio,   # input audio file
         '-c:v', 'libx264',    # Video codec for encoding video
         '-c:a', 'aac',       # re-encode audio to AAC      
         output_video         # output file name
    ]
    subprocess.run(ffmpeg_cmd)
    '''
    output_line1 = 'file ' + '\'' + dir_name + '.mp4' + '\''
    with open(file_path1, 'a') as file:
             file.write(output_line1)
             file.write('\n')

    output_line1 = 'file ' + '\'' + end_clip + '\''
    with open(file_path1, 'a') as file:
             file.write(output_line1)
             file.write('\n')

    ffmpeg_cmd = [
            'ffmpeg',
            '-f', 'concat',      # input format
            '-i', file_path1,  # input file containing list of videos
            '-c', 'copy',        # codec copy (no re-encoding)
            final_video         # output file name
    ]
    subprocess.run(ffmpeg_cmd)
    '''
    return output_video

def preprocess(folder):

    for root, dirs, files in os.walk(folder):

        for dir_name,j in zip(dirs,range(len(dirs))):
            
            dir_path = os.path.join(root, dir_name)

            dir_file = dir_path + '/audio_1.mp4'
    
            file_name = 'audio_1.mp4'
       
            for filename in os.listdir(dir_path):
 
                if filename.endswith(".mp4") :
                   file_path =  os.path.join(dir_path, filename)
                   shutil.move(file_path,dir_file)


def main():

  global temp, count , duration
  parent_folder = '/home/sourojit/Documents/MyOwnwork/scraping/Codes/NEWS_AUDIOS/'
  destination_folder = '/home/sourojit/Documents/MyOwnwork/scraping/Codes/NEWS_VIDEO/'
  #preprocess(parent_folder)
  #time.sleep(500)
  for root, dirs, files in os.walk(parent_folder):
    for dir_name,j in zip(dirs,range(len(dirs))):
      temp = 0
      count = 0
      duration = 0


      print("<<<<<<<<<<<<<<<process started for extract audio>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
      destination_path = os.path.join(destination_folder, dir_name)
      dir_path = os.path.join(root, dir_name)
      temp_path = '/home/sourojit/Documents/MyOwnwork/scraping/Codes/Testing_video/' 
      #temp_folder = os.path.join(temp_path,dir_name)
      
      temp_dir = os.path.join(temp_path,dir_name) 
      shutil.copytree(dir_path,temp_dir)
      #audio_file = temp_dir + '/audio_1.mp4'  # Replace with your audio file path
      audio_file = temp_dir + '/out.mp3'


      if os.path.exists(audio_file):
        audio = AudioSegment.from_file(audio_file)

        # Get duration in milliseconds
        length = len(audio)
        if length > 30000:   
         audio_final_file = temp_dir + '/audio.aac'  # Replace with your audio file path
         ffmpeg_command = [
                   'ffmpeg',
                   '-i', audio_file,         # Input file
                   '-acodec', 'copy',        # Duration (15 seconds)
                   audio_final_file          # Output file
         ]
           
         # Run ffmpeg command
         subprocess.run(ffmpeg_command)
         print("<<<<<<<<<<<<<<<process ended for extract audio>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")



         time.sleep(10)

         '''
         print("<<<<<<<<<<<<<<<process started for remove thumbnail>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
         audio_WMR_file = temp_dir + '/audio_WMR.mp4'  # Replace with your audio file path
      
         script_directory = '/home/sourojit/Documents/MyOwnwork/scraping/Codes/'
         python_file = script_directory + 'get_watermark.py'
         temp_file = '/home/sourojit/Documents/MyOwnwork/scraping/Codes/tmp/'
         script_path = script_directory + 'audio_1.mp4'
         script_head_name = script_directory + 'remove_watermark_head.sh'
         script_tail_name = script_directory + 'remove_watermark_tail.sh'
         input_param = script_directory + 'audio_1.mp4'  # Replace with your actual input parameter
         output_param = script_directory + 'audio_out.mp4'  # Replace with your actual output parameter
         script_out_path = script_directory + 'audio_out.mp4'
      
         shutil.copy(audio_file,script_path)
         # Change to the script directory
         subprocess.run(['cd', script_directory], check=True, shell=True)
         time.sleep(1)
         # Run the script with input and output parameters
         subprocess.run([script_head_name, input_param, output_param], check=True)
         time.sleep(1)
         subprocess.run(['python3', python_file , temp_file], check=True)
         time.sleep(1)
         subprocess.run([script_tail_name, input_param, output_param], check=True)
         time.sleep(1)
         shutil.move(script_out_path,audio_WMR_file)
         os.remove(input_param)
         time.sleep(1)
         # Change back to the original directory
         #subprocess.run(['cd', '..'], check=True, shell=True)
         print("<<<<<<<<<<<<<<<process ended for remove thumbnail>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")

         '''

         time.sleep(10)
         print("<<<<<<<<<<<<<<<process started for split audio and crete video chunk from images>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")


         min_pause_length = 100  # Pause length in milliseconds (1 second)
         folder_path = temp_dir + '/images/'

         image_count = number_images(folder_path)

         pauses = detect_long_pauses(audio_file, min_pause_length)
         
         pauses = sorted_pauses(pauses,image_count)
         '''
         start_pause,end_pause = process_pauses(pauses)

         start_clip,end_clip = process_WMR(audio_WMR_file,start_pause,end_pause)
         '''
         if not pauses:
           print("No pauses longer than 1 second detected.")
         else:
           print(f"Detected pauses longer than 1 second:")



        
           for start, end in pauses:
              count = count + 1
              input_str = folder_path + 'image_' + str(count) + '.jpg'
              image = cv2.imread(input_str)
              resized_image = cv2.resize(image, (1920, 1080))
              cv2.imwrite(input_str,resized_image)
              output_str = folder_path + 'out_' + str(count) + '.mp4'
              duration = str(start/1000 - temp/1000)
              temp = end
              print(f"Pause from {start} ms to {end} ms (Duration: {end - start} ms)")
              # Define the ffmpeg command as a list of strings
              ffmpeg_command = [
                   'ffmpeg',
                   '-r', '25',             # Command
                   '-loop', '1',          # Loop input image (image_1.jpg)
                   '-i', input_str,       # Input file
                   '-c:v', 'libx264',     # Video codec
                   '-t', duration,        # Duration (15 seconds)
                   '-pix_fmt', 'yuv420p', # Pixel format
                   '-vf', 'scale=640:480',# Video filter to scale to 640x480
                   output_str             # Output file
              ]
           
              # Run ffmpeg command
              subprocess.run(ffmpeg_command)
           
           print("<<<<<<<<<<<<<<<process ended for split audio and crete video chunk from images>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")


           time.sleep(10)
           print("<<<<<<<<<<<<<<<process started for merge video>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
           out = merge_video(folder_path,dir_name) 
           print("<<<<<<<<<<<<<<<<<<process ended for merge video>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")


           #shutil.copy(temp_dir,destination_folder)
           time.sleep(10)
           print("<<<<<<<<<<<<<<<process started for final video>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
           dest = destination_folder + dir_name + '.mp4'
           shutil.copy(out,dest)
           print("<<<<<<<<<<<<<<<process ended for final video>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
           time.sleep(10)

        else:
          continue 
      else:
         
         continue        

if __name__ == "__main__":
    main()

