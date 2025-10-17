import os
import pandas as pd

# Paths to the files
unique_headlines_file_path = 'unique_headlines.txt'
output_file_path = 'output.xlsx'
output_directory = 'NEWS'
input_directory =  '/home/sourojit/Documents/MyOwnwork/scraping/excel_files/'

# Column names
headline_column = 'news_headline'
content_column = 'News_Content'


# List all Excel files in the input directory
excel_files = [f for f in os.listdir(input_directory) if f.endswith('.xlsx')]

# Process each Excel file
for excel_file in excel_files:
    print("excel file scraping started",excel_file)
    # Read the Excel file
    #print("excel_file:",excel_file)
    file_path = os.path.join(input_directory, excel_file)
    df = pd.read_excel(file_path)

    # Read the Excel file
    #df = pd.read_excel(excel_file_path)

    # Extract the news headline column and remove duplicates
    unique_headlines = df[headline_column].drop_duplicates()

    # Save the unique headlines to a text file
    with open(unique_headlines_file_path, 'a') as file:
         for headline in unique_headlines:
             file.write(f"{headline}\n")

    # Read the unique headlines from the text file
    with open(unique_headlines_file_path, 'r') as file:
         unique_headlines_list = [line.strip() for line in file.readlines()]

    # Initialize a list to store the final rows
    news_data = []

    # Loop through the DataFrame and append matching rows to news_data
    for _, row in df.iterrows():
        if row[headline_column] in unique_headlines_list:
           #print("headlines:",row[headline_column])
           #print("contents:",row[content_column])
           if content_column in df.columns:
              news_data.append({
                  headline_column: row[headline_column],
                  content_column: row[content_column]
              })

    #print("News_data:",news_data)
    # Create a new DataFrame from the news_data
    news_df = pd.DataFrame(news_data)

    # Save the new DataFrame to an Excel file
    news_df.to_excel(output_file_path, index=False)

    # Paths to the files
    input_file_path = output_file_path

    # Ensure the output directory exists
    os.makedirs(output_directory, exist_ok=True)


    # Read the Excel file
    df = pd.read_excel(input_file_path)

    # Group by the "news headline" column and concatenate the "news content"
    grouped = df.groupby('news_headline')['News_Content'].apply(lambda x: ','.join(x.astype(str))).reset_index()

    def word_count(text):
        # Count the number of words in the text
        return len(text.split())

    def sanitize_filename(filename):
        # Remove invalid characters
        valid_chars = "-_.() abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        sanitized = ''.join(c for c in filename if c in valid_chars)
        # Limit length to avoid filesystem limits
        return sanitized[:255]

    for _, row in grouped.iterrows():
        
        # Check if the news content has more than 60 words
        if word_count(row['News_Content']) <= 60:
            continue  # Skip if the content has 60 words or fewer

        # Clean the headline to create a valid file name
        file_name = sanitize_filename(f"{row['news_headline']}.txt")
        file_folder = sanitize_filename(f"{row['news_headline']}") + '/'
        
        # Path to save the file
        primary_file_path = os.path.join(output_directory, file_folder)
        os.makedirs(primary_file_path, exist_ok=True)
        file_path = os.path.join(primary_file_path, file_name)
        
        # Write the headline and its content to the file
        with open(file_path, 'w', encoding='utf-8') as file:
             #file.write(f"Headline: {row['news_headline']}\n")
             file.write(f"{row['News_Content']}\n")

    print(f"Files have been saved in {output_directory}")
    print("excel file scraping ended:",excel_file)
    os.remove(file_path)
    
