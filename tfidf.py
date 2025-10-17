import os
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
import os
import shutil

import re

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
        
        if num_sentences > 5 and character_count < 4000:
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

def compute_tfidf(file_contents):
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(file_contents)
    feature_names = vectorizer.get_feature_names_out()
    return tfidf_matrix, feature_names

def rank_documents(tfidf_matrix, feature_names, file_names):
    scores = []
    for doc_idx in range(tfidf_matrix.shape[0]):
        doc_vector = tfidf_matrix[doc_idx].tocoo()
        word_scores = zip(doc_vector.col, doc_vector.data)
        sorted_word_scores = sorted(word_scores, key=lambda x: x[1], reverse=True)[:35]
        top_20_sum = sum(score for _, score in sorted_word_scores)
        scores.append((file_names[doc_idx], top_20_sum))
    ranked_documents = sorted(scores, key=lambda x: x[1], reverse=True)
    return ranked_documents

def remove_file_extensions_in_directory(filename):
    
    if filename.endswith(".txt"):  # Only process .txt files
       file_root, _ = os.path.splitext(filename)
       new_filename=file_root
    return new_filename

def copy_top_documents(ranked_documents,directory, destination_directory, top_n=50):
    if not os.path.exists(destination_directory):
        os.makedirs(destination_directory)
    for i in range(top_n):
        source_path = ranked_documents[i][0]
        source_folder_path = os.path.join(directory, remove_file_extensions_in_directory(os.path.basename(source_path)))
        file_path = os.path.join(source_folder_path,source_path)
        dest_path = os.path.join(destination_directory, remove_file_extensions_in_directory(os.path.basename(source_path)))
        if count_sentences_in_file(file_path):
           # Proceed with further processing
           print("Proceeding with further processing.")
           shutil.copytree(source_folder_path, dest_path)
        else:
           # Do not proceed
           print("Not enough sentences to proceed.")
        

def copy_bottom_documents(ranked_documents,directory, destination_directory, bottom_n=30):
    rank = len(ranked_documents)
    print('rank:', rank)
    if not os.path.exists(destination_directory):
        os.makedirs(destination_directory)
    for i in range(bottom_n):
        source_path = ranked_documents[rank-i-1][0]
        source_folder_path = os.path.join(directory, remove_file_extensions_in_directory(os.path.basename(source_path)))
        file_path = os.path.join(source_folder_path,source_path)
        dest_path = os.path.join(destination_directory, remove_file_extensions_in_directory(os.path.basename(source_path)))
        if count_sentences_in_file(file_path):
           # Proceed with further processing
           print("Proceeding with further processing.")
           shutil.copytree(source_folder_path, dest_path)
        else:
           # Do not proceed
           print("Not enough sentences to proceed.")

# Define the directory containing the text files
directory = '/home/sourojit/Documents/MyOwnwork/scraping/Codes/NEWS_ALL/'
destination_directory = '/home/sourojit/Documents/MyOwnwork/scraping/Codes/NEWS/'
# Read and corpus the text files
file_names, file_contents = read_files_in_directory(directory)

# Compute TF-IDF scores
tfidf_matrix, feature_names = compute_tfidf(file_contents)

print('tfidf_matrix:',tfidf_matrix)
print('feature_names:', feature_names)

# Rank documents based on the top 20 TF-IDF word sum
ranked_documents = rank_documents(tfidf_matrix, feature_names, file_names)

# Convert the ranked documents to a DataFrame and display
ranked_df = pd.DataFrame(ranked_documents, columns=['Document', 'Top 35 TF-IDF Sum'])
print(ranked_df)


# Copy the top 20 documents to the destination directory
copy_top_documents(ranked_documents, directory, destination_directory, top_n=60)
copy_bottom_documents(ranked_documents,directory, destination_directory, bottom_n=60)
# Optionally, print out the ranked documents and their scores
ranked_df = pd.DataFrame(ranked_documents, columns=['Document Path', 'Top 35 TF-IDF Sum'])
print(ranked_df.head(20))
