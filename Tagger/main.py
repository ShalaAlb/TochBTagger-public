import re
import string
import unicodedata
from pathlib import Path

from nltk.probability import LaplaceProbDist
from nltk.tag import HiddenMarkovModelTrainer

""""
Program: main.py
Author: Alb Shala
Email: Alb.Shala@dal.ca
Description: This program is used to create the Hidden Markov Model, which is trained on the training data created in 
the annotate_data.c program. The tagger is then run on the testing data, and then compared to the correct annotation 
of the test data done via the annotate_data.c program. This determines the accuracy of the Hidden Markov Model, which 
is then displayed.
"""


def init():
    print("Annotating data...")

    # Get the word tag pairs extracted from the training data
    training_data = get_data("training_pairs.txt")

    # Create a Hidden Markov Model Trainer and train it on the training data, with Laplace Probability Distance
    trainer = HiddenMarkovModelTrainer()
    tagger = trainer.train(training_data, estimator=LaplaceProbDist)

    # Read in all the testing set manuscript links into link_list
    file_name = "../TextExtraction/TestingSetLinks.txt"
    link_list = []
    read_links(file_name, link_list)

    # Create word tag pairs for each of the sentences in the testing set manuscripts
    split_pairs_into_sentences("testing_pairs.txt", link_list, "../TestingSet")

    # Build testing_data with gold tags for evaluation
    testing_data = get_data("testing_pairs_sentences.txt")

    # For tagging, get list of words from testing files (no tags)
    words_array = []
    for link in link_list[3:]:
        _, _, manuscript_id = link.partition("?m-")
        manuscript_id = manuscript_id.strip()
        if not manuscript_id:
            print(f"Invalid link format: {link}")
            continue

        filename = manuscript_id + ".txt"
        input_file = Path("../TestingSet") / filename

        if input_file.exists():
            with open(input_file, 'r', encoding='utf-8') as f:
                for line in f:
                    words = line.split()
                    for word in words:
                        word = unicodedata.normalize("NFC", word.lower().strip(string.punctuation))
                        if word:
                            words_array.append(word)
        else:
            print(f"File not found: {input_file}")

    # Evaluate accuracy of the tagger gold testing data
    gold_data_accuracy = tagger.evaluate(testing_data)
    print("\nAccuracy on gold testing data:", gold_data_accuracy)

    # Get an array of raw sentences from the manuscripts without the tags
    raw_sentences = get_raw_testing_sentences("../TestingSet", link_list)

    print(f"Training Pair sentences: {len(training_data)}")
    print(f"Gold sentences: {len(testing_data)}")
    print(f"Raw sentences:  {len(raw_sentences)}")

    # Make sure that the length of the raw sentences and testing data is the same
    if len(raw_sentences) != len(testing_data):
        print(f"Warning: number of raw sentences ({len(raw_sentences)}) does not match gold testing sentences "
              f"({len(testing_data)}). Results may be invalid.")

    # Predict tags for the raw testing set sentences. Add these predicted tags to predicted_data
    predicted_data = []
    for raw_words in raw_sentences:
        if raw_words:
            predicted = tagger.tag(raw_words)
            predicted_data.append(predicted)

    # Compare the predicted tags to the gold testing data tags
    accuracy = compute_accuracy(predicted_data, testing_data)
    print("\nAccuracy on raw testing manuscripts:", accuracy)


def split_pairs_into_sentences(pair_file, link_list, testing_dir):
    # Read in all the word tag pairs
    with open(pair_file, 'r', encoding='utf-8') as f:
        all_lines = [line.strip() for line in f if line.strip()]

    # Collect sentence lengths from manuscript files
    sentence_lengths = []
    for link in link_list[3:]:
        # Using the url for the manuscripts, find the file name corresponding to each manuscript
        _, _, manuscript_id = link.partition("?m-")
        filename = manuscript_id.strip() + ".txt"

        # Find the file path to the manuscript file
        input_file = Path(testing_dir) / filename

        # Read each sentence from the manuscript and determine the sentence length
        if input_file.exists():
            with open(input_file, 'r', encoding='utf-8') as f:
                for line in f:
                    words = line.strip().split()
                    sentence_lengths.append(len(words))

    # Adjust total length if there is a mismatch
    total_needed = sum(sentence_lengths)
    total_available = len(all_lines)

    if total_needed > total_available:
        print(f"Warning: More sentence tokens expected ({total_needed}) than available ({total_available}). "
              f"Truncating lengths.")

        # Add up sentence lengths one by one, and stop when adding another sentence exceeds the total number of
        # available word tag pairs
        cutoff = 0
        current_sum = 0
        for i, length in enumerate(sentence_lengths):
            if current_sum + length > total_available:
                break
            current_sum += length
            cutoff += 1
        sentence_lengths = sentence_lengths[:cutoff]
    elif total_needed < total_available:
        print(f"Note: Fewer sentence tokens expected ({total_needed}) than available ({total_available}). Truncating "
              f"extra tags.")
        all_lines = all_lines[:total_needed]

    # Based on the line lengths, add word tag pairs to each line
    sentences = []
    idx = 0

    for length in sentence_lengths:
        sentence = all_lines[idx:idx + length]
        sentences.append(sentence)
        idx += length

    # Write the sentences with the proper word tag pairs to an output file
    with open("testing_pairs_sentences.txt", "w", encoding="utf-8") as out:
        for sentence in sentences:
            for line in sentence:
                out.write(f"{line} ")
            out.write("\n")  # Sentence separator


def get_raw_testing_sentences(testing_dir, link_list):
    raw_words = []

    # Read in all manuscript file ids
    for link in link_list[3:]:
        _, _, manuscript_id = link.partition("?m-")
        manuscript_id = manuscript_id.strip()
        if not manuscript_id:
            continue

        filename = manuscript_id + ".txt"
        input_file = Path(testing_dir) / filename

        # Go through each manuscript, clean the words and add them to raw_words
        if input_file.exists():
            with open(input_file, 'r', encoding='utf-8') as f:
                for line in f:
                    words = line.strip().split()
                    clean_words = [unicodedata.normalize("NFC", w.lower().strip(string.punctuation)) for w in
                                   words if w]
                    raw_words.extend(clean_words)
        else:
            print(f"File not found: {input_file}")

    # Use sentence lengths from gold data
    sentence_lengths = [len(sentence) // 2 for sentence in get_data("testing_pairs_sentences.txt")]

    # Generate sentences from raw_words into raw_sentences
    raw_sentences = []
    idx = 0
    for length in sentence_lengths:
        sentence = raw_words[idx:idx + length]
        raw_sentences.append(sentence)
        idx += length

    return raw_sentences


# Now evaluate
def compute_accuracy(predicted, gold):
    # Compare each of the gold and predicted tags, count the total number of comparisons and the number of similar
    # comparisons
    total = 0
    correct = 0
    for pred_sent, gold_sent in zip(predicted, gold):
        for (pword, ptag), (gword, gtag) in zip(pred_sent, gold_sent):
            total += 1
            if ptag == gtag:
                correct += 1
    # Divide correct by total to get the accuracy
    return correct / total if total > 0 else 0.0


def read_links(file_name, link_list):
    with open(file_name, 'r', encoding='utf-8') as file:
        # Read the lines from the file
        lines = file.readlines()

        # Append each line to link_list
        for line in lines:
            link_list.append(line)


def get_data(file_name):
    data_set = []

    # Use a regex pattern to find the word tag pairs in the sentences
    pattern = re.compile(r'"([^"]+)",\s*"([^"]+)"')

    with open(file_name, 'r', encoding='utf-8') as file:
        for line in file:
            line = line.strip()
            if not line:
                continue

            sentence = []
            for match in pattern.finditer(line):
                word, tag = match.groups()
                sentence.append((word, tag))
            data_set.append(sentence)
    return data_set


init()
