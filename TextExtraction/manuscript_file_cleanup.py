import re
from pathlib import Path

""""
Program: manuscript_file_cleanup.py
Author: Alb Shala
Email: Alb.Shala@dal.ca
Description: This program is used to properly clean up and format the manuscript files to ensure that they can be read
properly in other parts of the program. Generally speaking, this program should only be used when changes have been made
to the manuscripts.
"""


def remove_blank_lines(input_filename, output_filename):
    # Check the input file and create an array of lines which are not empty
    with open(input_filename, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    filtered_lines = [line for line in lines if line.strip()]

    # Write the filtered lines to the output file (the input file, since we are making changes to it)
    with open(output_filename, 'w', encoding='utf-8') as file:
        file.writelines(filtered_lines)


def process_lines_with_brackets(input_filename, output_filename):
    # Define a regex pattern to match words in each line which contain brackets on the inside.
    pattern = re.compile(r'(.*)?[\(\{](.*?)[\)\}](.*)?')

    # Check the input file and create an array of filtered words which do not match the regular expression
    with open(input_filename, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    # List to hold the filtered words
    processed_lines = []

    # Process each line
    for line in lines:
        # Split the line into words
        words = line.strip().split()

        # Process each word
        processed_words = []

        for word in words:
            match = pattern.match(word)
            if match:
                # Extract parts of the word and reconstruct it without the brackets
                part1 = match.group(1) or ""
                part2 = match.group(2)
                part3 = match.group(3) or ""
                processed_word = part1 + part2 + part3
                processed_words.append(processed_word)
            else:
                # If no match, keep the word as is, since there are no brackets
                processed_words.append(word)

        # Reconstruct the line
        processed_lines.append(" ".join(processed_words) + "\n")

    # Write the processed_lines array contents to the output file (the input file)
    with open(output_filename, 'w', encoding='utf-8') as file:
        file.writelines(processed_lines)


def process_special_characters(input_filename, output_filename):
    # Define a regex pattern to remove special characters that appear in the lines of text
    pattern = re.compile(r'[·°¬†→]')

    # Check the input file and create an array of filtered words which do not match the regular expression
    with open(input_filename, 'r', encoding='utf-8') as file:
        lines = file.readlines()  # Read all lines into a list

    # Create a list to hold the filtered words
    processed_lines = []

    # Iterate through each of the lines
    for line in lines:
        # Remove any leading/trailing whitespace from the line
        line = line.strip()

        # Remove the special characters from the line
        processed_line = re.sub(pattern, '', line)

        # Add the new line to the processed_lines array
        processed_lines.append(processed_line + "\n")

    # Write the processed_lines array contents to the output file (usually the same as the input file)
    with open(output_filename, 'w', encoding='utf-8') as file:
        file.writelines(processed_lines)


def remove_line_names(input_filename, output_filename):
    # Define a regex pattern to remove the line names which may occasionally appear in the text
    pattern = re.compile(r'\b[a-z][0-9]\b')

    # Check the input file and create an array of filtered words which do not match the regular expression
    with open(input_filename, 'r', encoding='utf-8') as file:
        lines = file.readlines()  # Read all lines into a list

    # List to hold the filtered words
    processed_lines = []

    # Iterate through each of the lines
    for line in lines:
        # Remove any leading/trailing whitespace from the line
        line = line.strip()

        # Remove the special characters from the line
        processed_line = re.sub(pattern, '', line)

        # Add the new line to the processed_lines array
        processed_lines.append(processed_line + "\n")

    # Write the processed_lines array contents to the output file (usually the same as the input file)
    with open(output_filename, 'w', encoding='utf-8') as file:
        file.writelines(processed_lines)


def remove_spaces(input_filename, output_filename):
    # Define a regex pattern to remove the spaces which occasionally appear in the end of the text
    with open(input_filename, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    cleaned_lines = []
    for line in lines:
        cleaned_line = re.sub(r'\s+', ' ', line.strip())
        cleaned_lines.append(cleaned_line + '\n')

    with open(output_filename, 'w', encoding='utf-8') as file:
        file.writelines(cleaned_lines)


def read_links():
    # Open the file with the manuscript links, add each of these links to link_list. We use this to find the file names
    with open(fileName, 'r', encoding='utf-8') as file:
        lines = file.readlines()
        for line in lines:
            link_list.append(line)


def init():
    # Iterate through each link in link_list, representing each manuscript. We find the path to the respective file
    for link in link_list[3:]:
        input_file = f'../TestingSet/{link[30:len(link) - 1]}.txt'

        # If the path to the manuscript is valid and in the TestingSet directory, we call the various methods
        # needed to properly format the manuscript
        path = Path(input_file)
        if path.exists():
            remove_blank_lines(input_file, input_file)
            process_lines_with_brackets(input_file, input_file)
            process_special_characters(input_file, input_file)
            remove_line_names(input_file, input_file)
            remove_spaces(input_file, input_file)
            remove_blank_lines(input_file, input_file)
        # If the path to the manuscript is invalid, we assume it is in the TrainingSet directory, and call the same
        # methods
        else:
            input_file = f'../TrainingSet/{link[30:len(link) - 1]}.txt'
            remove_blank_lines(input_file, input_file)
            process_lines_with_brackets(input_file, input_file)
            process_special_characters(input_file, input_file)
            remove_line_names(input_file, input_file)
            remove_spaces(input_file, input_file)
            remove_blank_lines(input_file, input_file)


fileName = "TrainingSetLinks.txt"
link_list = []
read_links()
init()
