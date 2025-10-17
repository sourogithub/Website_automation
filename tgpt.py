#!/bin/sh
import shutil
import os
import subprocess
import time
import re
import nltk
from nltk.tokenize import sent_tokenize
import pandas as pd

def read_files_in_directory(directory):
    file_contents = []
    file_names = []
    for root, dirs, files in os.walk(directory):  
        # Read the content of the text file
        for dir_name in dirs:
            source_path = os.path.join(directory,dir_name)
            for filename in os.listdir(source_path):
                if filename.endswith(".txt"):
                   with open(os.path.join(source_path, filename), 'r', encoding='utf-8') as file:
                        file_contents.append(file.read())
                        file_names.append(filename)
    return file_names, file_contents

directory = '/home/sourojit/Documents/MyOwnwork/scraping/Codes/NEWS/'
file_names, file_contents = read_files_in_directory(directory)
#print("file_names:",file_names)
#print("file_contents:",file_contents)

def remove_file_extensions_in_directory(filename):
    
    if filename.endswith(".txt"):  # Only process .txt files
       file_root, _ = os.path.splitext(filename)
       new_filename=file_root
    return new_filename

def remove_punctuation(text):
    # Remove (, ), and :
    translation_table = str.maketrans("", "", "():")
    cleaned_text = text.translate(translation_table)
    
    # Replace multiple spaces with a single space
    cleaned_text = re.sub(r'\s{2,}', ' ', cleaned_text)
    
    # Return the cleaned text
    return cleaned_text.strip()  # Optionally strip leading/trailing spaces

def tgpt(destination_directory, directory, file_names, file_contents):

    prompt = "Hi tgpt, Given content you have to reorganise the content, make it little precise such a way that audience can understand it better and the presentation will be engaging, only answer the content , no extra words , reply in paragraph, summarized but elaborate more and not give any point wise answer."
    
    for i in range(len(file_contents)):

        source_name = remove_file_extensions_in_directory(file_names[i])
        print("Source_name", source_name)
        dest_name = remove_file_extensions_in_directory(file_names[i])
        print("dest_name", dest_name)
        source_file = os.path.join(source_name,file_names[i])
        print("source_file", source_file) 
        organised_file_name = dest_name + '_organise.txt'
        print("organised_file_name", organised_file_name)
        dest_file = os.path.join(dest_name,organised_file_name)
        print("dest_file", dest_file)
        dest_path = os.path.join(destination_directory, dest_file)
        print("dest_path:",dest_path) 
        source_folder = os.path.join(directory, source_name) 
        print("source_folder", source_folder)
        dest_folder = os.path.join(destination_directory,dest_name)
        print("dest_folder", dest_folder)
        #shutil.copytree(source_folder,dest_folder)
        shutil.move(source_folder,dest_folder)
        print("file_contents:",file_contents[i])
        txt = file_contents[i].rstrip() + '"'
        print("txt:",txt)     
        final_prompt = '"' + prompt + ' --------------------------> ' + file_contents[i].rstrip() + '"'
        final_prompt_clean = remove_punctuation(final_prompt)
        print("final_prompt", final_prompt_clean)
        #ans = subprocess.run(['tgpt', '-w', final_prompt], capture_output=True, text=True)
        #ans =  subprocess.run(['tgpt', '-w', final_prompt], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        ans = subprocess.getoutput("tgpt -w "+ final_prompt_clean)
        #ans = subprocess.check_output(['tgpt', '-w', final_prompt], text=True)
        with open(dest_path,'w') as file:
             file.write(ans)
        time.sleep(2)

destination_directory = '/home/sourojit/Documents/MyOwnwork/scraping/Codes/NEWS_Organise/'
tgpt(destination_directory, directory, file_names, file_contents)


# Ensure the NLTK punkt tokenizer data is available
nltk.download('punkt')

def is_sentence_long(sentence):
    # Split the sentence into words
    words = sentence.split()
    
    # Count the number of words
    num_words = len(words)
    
    # Check if the number of words is greater than 6
    if num_words > 6:
        return True
    else:
        return False

def count_sentences_in_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            text = file.read()
            
        # Regular expression to match sentence-ending punctuation
        sentences = re.split(r'[.!?]', text)
        # Filter out empty strings after splitting
        sentences = [s for s in sentences if s.strip()]
        
        num_sentences = len(sentences)
        character_count = len(text)
        
        if num_sentences > 3 and character_count < 4000:
            print(f'The file has {num_sentences} sentences, which is greater than 5.')
            return True
        else:
            print(f'The file has {num_sentences} sentences, which is not greater than 5.')
            return False
            
    except FileNotFoundError:
        print(f'The file at {file_path} was not found.')
        return False
    except Exception as e:
        print(f'An error occurred: {e}')
        return False

# Function to split sentences while handling ". followed by "
def custom_sent_tokenize(text): 
    sentences = sent_tokenize(text)  # Tokenize the text into sentences using NLTK's sent_tokenize
    new_sentences = []  # Create an empty list to store the modified sentences

    for sentence in sentences:  # Iterate over each sentence in the list of tokenized sentences
      if is_sentence_long(sentence):
        # Check if the sentence contains '."'
        if '.' in sentence:
            # Split the sentence into two sentences based on '."'
            split_sentences = sentence.split('.')
            #split_sentences = re.split(r'(?<=[.!?]) (?=")|(?<=[.!?])\n|(?<=[.!?])(?: {5,})', sentence)
            # Add the first part of the split sentence as a separate sentence
            new_sentences.append(split_sentences[0] + '.')
            # Add the remaining part of the split sentence as a separate sentence
            for i in range(1, len(split_sentences)):
                new_sentences.append(split_sentences[i].strip())

        elif '."' in sentence:
            # Split the sentence into two sentences based on '."'
            split_sentences = sentence.split('."')
            split_sentences = re.split(r'(?<=[.!?]) (?=")|(?<=[.!?])\n|(?<=[.!?])(?: {5,})', sentence)
            # Add the first part of the split sentence as a separate sentence
            new_sentences.append(split_sentences[0] + '."')
            # Add the remaining part of the split sentence as a separate sentence
            for i in range(1, len(split_sentences)):
                new_sentences.append(split_sentences[i].strip())

        else:
            # If the sentence does not contain '."', add it as it is
            new_sentences.append(sentence)
      else:
        continue  
    return new_sentences  # Return the list of modified sentences

source_folder = '/home/sourojit/Documents/MyOwnwork/scraping/Codes/NEWS_Organise'

for root, dirs, files in os.walk(source_folder):  
    # Read the content of the text file
    for dir_name in dirs:
        source_path = os.path.join(source_folder,dir_name)
        source_file_name = f"{dir_name}_organise.txt"
        source_file_path = os.path.join(source_path, source_file_name)
        if os.path.isfile(source_file_path) and count_sentences_in_file(source_file_path):
           print(f"Extracting content from: {source_file_path}") 
           with open(source_file_path, 'r') as file:
             
                paragraph = file.read()

                # Split the paragraph into sentences using custom sentence tokenizer
                sentences = custom_sent_tokenize(paragraph)
                new_sentences = []
                for sentence in sentences:
                         if is_sentence_long(sentence):
                            new_sentences.append(sentence)
                         
                text_file = source_path + '/input_sentences_to_audio_model.txt'
                
                # Create a DataFrame from the sentences
                df = pd.DataFrame(new_sentences, columns=['Sentence'])
                
                with open(text_file, 'w') as file:
                     file.write("Welcome, viewers. Today, we bring you the latest updates and insights from around the world.\n")
                     for sentence in sentences:
                         if is_sentence_long(sentence):
                            file.write(sentence + '\n')
                         
                     file.write("Thanks for watching! Don't forget to like, comment, and subscribe for more content like this.\n")

                print(f'Sentences have been successfully saved to {text_file}')

                # Save the DataFrame to an Excel file
                excel_file = source_path + '/input_sentences_to_image_model.xlsx'
                #df_data = df.iloc[1:].reset_index(drop=True)
                #df_data.to_excel(excel_file, index=False)
                df.to_excel(excel_file, index=False)
                print(f'Sentences have been successfully saved to {excel_file}')
        else:
           
           os.remove(source_file_path)
           shutil.rmtree(source_path)
