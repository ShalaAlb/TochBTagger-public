#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <dirent.h>
#include "../cJSON/cJSON.h"

#define MAX_WORD_LEN 1024
#define MAX_TAG_LEN 128
#define MAX_LINE_LEN 2048
#define MAX_PATH_LEN 4096

/**
 * Program: annotate_data.c
 * Author: Alb Shala
 * Email: Alb.Shala@dal.ca
 * Description: This program is designed to create a set of word/tag pairs from the manuscripts, for both the training
 * set and testing set, storing them in training_pairs.txt and testing_pairs.txt respectively.
 */

typedef struct {
    char word[MAX_WORD_LEN];
    char tag[MAX_TAG_LEN];
} WordPair;

WordPair* existing_pairs = NULL;
size_t pair_count = 0;
size_t pair_capacity = 0;

/**
 * process_directory - Compares two word tag pairs and checks if they are the same
 *
 * @a: The first word tag pair
 * @b: The second word tag pair
 *
 * Returns: cmp if cmp != 0. Otherwise, return strcmp(p1->tag, p2->tag)
 */
int compare_pairs(const void* a, const void* b) {
    // Compare the words in two word tag pairs and check if they are the same
    const WordPair* p1 = (const WordPair*)a;
    const WordPair* p2 = (const WordPair*)b;
    int cmp = strcmp(p1->word, p2->word);

    // If the words are the same, check to see if the tags are also the same
    return cmp != 0 ? cmp : strcmp(p1->tag, p2->tag);
}



/**
 * add_pair - Adds a word tag pair to the existing_pairs struct. It will set the size of existing_pairs to 256 if not
 * initialized. Otherwise, it will double it's size if it has no more space left.
 *
 * @word: The word of the word tag pair
 * @tag: The tag of the word tag pair
 * @filename: The file to which the word tag pair will be added (in our case, testing_pairs.txt and training_pairs.txt)
 */
void add_pair(const char* word, const char* tag, const char* filename) {

    FILE* file = fopen(filename, "a");
    if (!file) {
        perror("Failed to open file");
        return;
    }

    // Add the word tag pairs to the file
    fprintf(file, "\"%s\", \"%s\"\n", word, tag);
    fclose(file);

    // If the word tag pair count reaches the max amount, reallocate the memory size, or set it to 256 if not initialized
    if (pair_count == pair_capacity) {
        pair_capacity = pair_capacity ? pair_capacity * 2 : 256;
        existing_pairs = realloc(existing_pairs, pair_capacity * sizeof(WordPair));
    }

    // Copy the word tag pairs to the existing_pairs array and increment the pair count
    strncpy(existing_pairs[pair_count].word, word, MAX_WORD_LEN);
    strncpy(existing_pairs[pair_count].tag, tag, MAX_TAG_LEN);
    pair_count++;
}

/**
 * search_text - Searches through the Tocharian B dictionary for a specific word and it's word class (for example: noun,
 * verb, etc.)
 *
 * @word: The word of the word tag pair
 * @root: Pointer to a cJSON root object representing the Tocharian B dictionary
 *
 * Returns: A string representing the tag for the word. If no tag is found, return "Unknown", which will serve as the
 * word's tag.
 */
char* search_text(const char* word, cJSON* root) {
    static char tag[MAX_TAG_LEN];
    tag[0] = '\0';

    // Iterate through each entry in the json file
    cJSON* entry;
    cJSON_ArrayForEach(entry, root) {

        // Find the word and word class
        cJSON* word_obj = cJSON_GetObjectItem(entry, "word");
        cJSON* class_obj = cJSON_GetObjectItem(entry, "word_class");


        // Ensure that both the word and word class are valid strings
        if (cJSON_IsString(word_obj) && cJSON_IsString(class_obj)) {

            // Check to see if the word is the same as the word we are looking for
            if (strcmp(word_obj->valuestring, word) == 0) {

                // Copy the tag to the tag array, and return that
                strncpy(tag, class_obj->valuestring, MAX_TAG_LEN - 1);
                tag[MAX_TAG_LEN - 1] = '\0';
                return tag;
            }
        }
    }

    // If no tag could be found, or the word is not in the dictionary, return unknown
    return "Unknown";
}

/**
 * process_file - Opens each manuscript, extracts each word and finds the corresponding tag by calling search_text. The
 * word tag pair is then added to existing_pairs by calling add_pair
 *
 * @filepath: The filepath for the manuscript
 * @json_root: Pointer to a cJSON root object representing the Tocharian B dictionary
 * @filename: The name of the file meant to hold the word tag pair
 */
void process_file(const char* filepath, cJSON* json_root, const char* filename) {

    // Open the file at the specific path
    FILE* file = fopen(filepath, "r");
    if (!file) {
        perror(filepath);
        return;
    }

    // Find the tag for each word and call add_pair on the word tag pairs
    char word[MAX_WORD_LEN];
    while (fscanf(file, "%1023s", word) == 1) {
        char* tag = search_text(word, json_root);
        add_pair(word, tag, filename);
    }

    fclose(file);
}

/**
 * process_directory - Reads all files in a directory and extracts word/tag pairs by calling process_file.
 *
 * @path: Path to the directory to scan.
 * @json_root: Pointer to a cJSON root object where extracted pairs will be added.
 * @filename: Name of the JSON file to update.
 */
void process_directory(const char* path, cJSON* json_root, const char* filename) {

    // Determine the path to the directory. Throw an error if not found.
    DIR* dir = opendir(path);
    if (!dir) {
        perror(path);
        return;
    }

    struct dirent* entry;
    char fullpath[MAX_PATH_LEN];

    // Iterate through each file in the directory
    while ((entry = readdir(dir)) != NULL) {

        // Check if the entry is a regular file, and if it ends in ".txt"
        if (entry->d_type == DT_REG && strstr(entry->d_name, ".txt")) {

            // Build the full path to the file
            snprintf(fullpath, sizeof(fullpath), "%s/%s", path, entry->d_name);

            process_file(fullpath, json_root, filename);
        }
    }

    closedir(dir);
}

/**
 * read_json_file - Opens up the JSON file in read binary mode, finds out how big the file is using fseek and ftell,
 * allocate memory for the file, and then reads the file into a buffer
 *
 * @filename: Name of the JSON file to be read.
 *
 * Returns: A buffer which contains the contents of the file
 */
char* read_json_file(const char* filename) {
    FILE* file = fopen(filename, "rb");
    if (!file) return NULL;

    // Put the cursor at the very end of the file, and find the size using ftell. Then place the cursor back to the front
    fseek(file, 0, SEEK_END);
    long size = ftell(file);
    rewind(file);

    // Allocate memory for the file content
    char* buffer = malloc(size + 1);
    if (!buffer) {
        fclose(file);
        return NULL;
    }

    // Read the file into the buffer
    size_t bytes_read = fread(buffer, 1, size, file);

    // Check if the bytes read matches the file size
    if (bytes_read != size) {
        fprintf(stderr, "Warning: only read %zu of %ld bytes from file\n", bytes_read, size);
        free(buffer);
        fclose(file);
        return NULL;
    }

    // Read the file
    buffer[size] = '\0';
    fclose(file);
    return buffer;
}


int main() {
    // Read in the Tocharian B dictionary
    char* json_data = read_json_file("../Dictionary/tocharian_b_dictionary.json");

    if (!json_data) {
        fprintf(stderr, "Failed to load dictionary\n");
        return 1;
    }

    // Properly parse the json data
    cJSON* root = cJSON_Parse(json_data);

    // Ensure the json data is properly parsed
    if (!root || !cJSON_IsArray(root)) {
        fprintf(stderr, "Failed to parse JSON dictionary\n");
        free(json_data);
        return 1;
    }

    // Get the rest of the word tag pairs from the manuscripts
    process_directory("../TestingSet", root, "testing_pairs.txt");
    process_directory("../TrainingSet", root, "training_pairs.txt");

    // Free up allocated memory
    cJSON_Delete(root);
    free(json_data);
    free(existing_pairs);

    return 0;
}
