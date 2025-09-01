#!/bin/bash

# Program: SortManuscripts.sh
# Author: Alb Shala
# Email: Alb.Shala@dal.ca
# Description: This program is used to find the top 50 biggest files in the TrainingSet and then move them to the
# TestingSet directory. Use this if you want to increase the size of the TestingSet directory.

TESTING_SET="../TestingSet"
TRAINING_SET="../TrainingSet"

# List all text files, count their lines, and then take the top 50 biggest files
biggest_files=$(find "$TESTING_SET" -maxdepth 1 -type f -name "*.txt" -exec wc -l {} + | sort -nr | head -n 50 | awk '$2 != "total" {print $2}')

# Move the top 50 biggest files to the TestingSet directory
for file in $biggest_files; do
	mv "$file" "$TRAINING_SET/"
done

echo "Done!"
