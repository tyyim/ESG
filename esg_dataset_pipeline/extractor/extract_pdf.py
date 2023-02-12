import os
import os.path
import pathlib
import re
import time
import string
import argparse
import func_timeout
import pandas as pd

import fitz

# spacy tokenizer and tagger
from spacy.lang.en import English
import en_core_web_sm

# Config logging
import logging


# Clean data
def data_cleaning(text):
    # Eliminate \n
    s = text.replace("\n", " ")
    # Reserve names
    name = re.compile(r'[A-Z]+(\.[A-Za-z]+)+')
    s = re.sub(name, "XXX", s)
    # Eliminate URLs
    s = re.sub(r'(https|http)?:\/\/(\w|\.|\/|\?|\=|\&|\%)*\b', '', s, flags=re.MULTILINE)
    # Eliminate special characters
    s = re.sub(r'[/$^&*()–à•>""[]“”:'';《》©�（）]', ' ', s)
    # Eliminate Chinese words
    s = re.sub('[\u4e00-\u9fa5]', '', s)
    # Eliminate non-ASCII
    s = re.sub(r'[^\x00-\x7F]+', ' ', s)
    s = ' '.join(s.strip().split())
    return s


# Load English tokenizer and tagger
nlp = English()
nlp.add_pipe('sentencizer')
nlp_word = en_core_web_sm.load()
punc = string.punctuation


# Check if sentence is complete
def is_complete(s):
    doc = nlp_word(s)

    has_noun = 2
    has_verb_aux = 1
    for token in doc:
        if len(token.text) == 1 and token.text != 'I':
            continue

        pos = token.pos_
        if pos in ["NOUN", "PROPN", "PRON", "NUM"]:
            has_noun -= 1
        elif pos in ["VERB", "AUX"]:
            has_verb_aux -= 1

        if has_noun <= 0 and has_verb_aux <= 0:
            return True

    return False


# Tokenize paragraph into sentences
def spacy_tokenize(text):
    # Split paragraph into sentences
    doc = nlp(text)

    a = ""
    for sent in doc.sents:
        s = " ".join(sent.text.strip().split())
        if is_complete(s):
            if a:
                a += " " + s
            else:
                a += s

    return a


# Extract text from pdf file
def pdf_to_txt(fname):
    doc = fitz.open(fname)
    pg = []
    text = []
    for i in range(len(doc)):
        page = doc[i]
        s = page.getText()

        pg_clean = data_cleaning(s)
        pg_res = spacy_tokenize(pg_clean)

        if len(pg_res) > 0:
            text.append(pg_res)
            pg.append(i)

    df = pd.DataFrame({'page': pg, 'paragraph': text})
    return df


def save_file(df, input_path, output_path):
    try:
        logging.info("Saving file: " + input_path + ", lines=" + str(df.shape[0]))
        df.to_csv(output_path, index=False, sep=',')
    except IOError:
        logging.warning("Failed to save file: " + output_path)


def load_file(input_path, filename):
    tmp = filename.split(".")
    name, typ = ''.join(tmp[:len(tmp) - 1]), tmp[-1]
    logging.info("Extracting report: " + name)

    try:
        df = pdf_to_txt(filename)
        if not df.empty:
            output_path = str(pathlib.Path.cwd().joinpath(output_dir, name + ".csv"))
            save_file(df, name, output_path)

    except Exception:
        logging.warning("Something went wrong in file " + name)


def load_dir(input_dir, output_dir):
    files = os.listdir(input_dir)
    for file in files:
        tmp = file.split(".")
        name, typ = ''.join(tmp[:len(tmp) - 1]), tmp[-1]
        if typ == "pdf":
            input_path = str(pathlib.Path.cwd().joinpath(input_dir, file))
            output_path = str(pathlib.Path.cwd().joinpath(output_dir, name + ".csv"))

            logging.info("Extracting report: " + file)

            try:
                df = pdf_to_txt(input_path)
                if not df.empty:
                    save_file(df, name, output_path)
                else:
                    to_file.append(name)
                    to_page.append(-1)

            except Exception:
                logging.warning("Something went wrong in file " + file)
                to_file.append(name)
                to_page.append(-1)



def config_output(output_dir, log):
    output_folder = pathlib.Path.cwd().joinpath(output_dir)
    if output_folder.is_dir():
        pass
    else:
        output_folder.mkdir(parents=True, exist_ok=False)
    log_folder = pathlib.Path.cwd().joinpath('log')
    if log_folder.is_dir():
        pass
    else:
        log_folder.mkdir(parents=True, exist_ok=False)

    # Config logging
    if log:
        log_path = str(pathlib.Path.cwd().joinpath('log', log + ".log"))
        logging.basicConfig(filename=log_path, filemode="w", format="%(asctime)s %(levelname)s: %(message)s",
                            datefmt="%d-%m-%Y %H:%M:%S", level=logging.DEBUG)
        logger = logging.getLogger()
        console = logging.StreamHandler()
        console.setLevel(logging.DEBUG)
        console_formatter = logging.Formatter("%(asctime)s %(levelname)s: %(message)s")
        console.setFormatter(console_formatter)
        logger.addHandler(console)
    else:
        logging.basicConfig(format="%(asctime)s %(levelname)s: %(message)s", datefmt="%d-%m-%Y %H:%M:%S",
                            level=logging.DEBUG)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='input parameters')
    parser.add_argument('--file', help='Input file')
    parser.add_argument('--dir', help='Directory of input file')
    parser.add_argument('--output-dir', help='Directory of output file', required=True)
    # parser.add_argument('--log', help='Filename of log')

    args = parser.parse_args()

    file = args.file
    input_dir = args.dir
    output_dir = args.output_dir
    # log = args.log
    log = 'extract-pdf_' + time.strftime('%Y-%m-%d_%H-%M-%S', time.localtime(time.time()))

    config_output(output_dir, log)

    # Time out file and page
    to_file = []
    to_page = []

    if file:
        filename = os.path.basename(file)
        load_file(file, filename)

    elif input_dir:
        load_dir(input_dir, output_dir)

    to_df = pd.DataFrame({"error file": to_file})
    to_df.to_csv(input_dir + "-error.txt", index=False, sep=',')


