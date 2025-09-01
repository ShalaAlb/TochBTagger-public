# TochBTagger
<img src="Images/Logo.jpeg" alt="Tocharian B Tagger" width="300"/>

## Introduction. 
TochBTagger is a POS tagger designed to help with the analysis of text written in Tocharian B. Note that this is a work in progress so new features (including a GUI using Gtk) and bug fixes will be done gradually.

## Features
The POS tagger is built using a Hidden Markov Model (HMM) with Laplace smoothing, and contains a corpus of words in the Tocharian B language, taken from Douglas Q. Adams' _A dictionary of Tocharian B_. The training and testing set consist of manuscripts taken from the Comprehensive Edition of Tocharian Manuscripts (CEToM) website. The repository also contains programs used to format this data. 

## Functionality
The tagger consists of 95276 word/tag pairs from the training set, which the tagger is trained on. The ability of the tagger to comprehend the pre-generated word/tag pairs from the testing set is determined by calculating what is known as the gold testing data accuracy. The tagger than predicts tags for all of the words in the testing set, and then compares the results to the 1932 sentences worth of word tag pairs in the testing set, to it's accuracy. This gives what is shown in the program as the raw testing data accuracy.

## Results
When running the program, an accuracy of 0.7679 is found on the labeled testing data (labeled as gold testing data in main.py), indicating that the model generalizes reasonably well when the data distribution matches the annotated training data. An accuracy of 0.2002 is found on the raw testing data, which indicates that there is work to be done in ensuring that the tagger can correctly comprehend unannotated data. Reasons for this low accuracy can be found in the Limitations section below.

## Limitations
Due to the relative scarcity of resources available in the Tocharian B language, there is a relatively limited corpus to work with, meaning that the quantity of data in which the tagger was tested and trained on is fairly limited. Furthermore, many of the manuscripts are fragmented, meaning that some words and sentences do not appear in their full form, increasing the amount of words marked as "unknown" in the manuscripts. The fact that the training set has a higher quantity of smaller, fragmented manuscripts, while the testing set has a smaller quantity of larger and more complete manuscripts, may contribute to the low accuracy in the raw testing data. 

## Planned Improvements
The tagger is a work in progress, and new features will gradually be implemented in the tagger, such as probabilistic tagging of unknown/incomplete words, the tagging and analysis of multiple files at once, optional custom data generation for the user, and a GUI implementation via GTK.

## Installation
Follow these steps to install the POS Tagger on your system.

### Prerequisites
- Python 3.6 or higher
- Dependencies: ntlk
- C Compiler (ex: gcc) (only if you want to use annotated_data.c)
- Bash 4.0+  (only if you want to use SortManuscript.sh)

### How to Use
1. Clone the repository
2. Install dependencies
3. Run main.py to run the tagger itself. Other programs can be used to recreate the word/tag pairs and reformat the manuscripts.

### Running SortManuscripts.sh
1. Compile the program using chmod +x SortManuscripts.sh
2. Run ./SortManuscripts.sh

### Running manuscript_file_cleanup.py
1. Navigate to the TextExtraction directory
2. Run python3 manuscript_file_cleanup.py

### Running main.py
1. Navigate to the Tagger directory
2. Run python3 main.py

### Running annotate_data.c
1. Navigate to the Tagger directory
2. Run gcc annotate_data.c ../cJSON/cJSON.c -o annotate_data
3. Run ./annotate_data (Note that the program may take some time to finish running)

** Note that the programs can also be run via an IDE of your choice (for example, CLion for annotate_data.c, or PyCharm for main.py and manuscript_file_cleanup.py) **

## License
This project is licensed under the GPL-3.0 license. It utilizes cJSON, an MIT-licensed JSON parser by Dave Gamble. The full license text is included in LICENSES/cJSON.txt
