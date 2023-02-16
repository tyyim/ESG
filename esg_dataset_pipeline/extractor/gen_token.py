import os
import pandas as pd

import argparse
import os
import pathlib
import re

import nltk
import pandas as pd
from extract_pdf import save_file


def sent_tokenize(text):
    EndPunctuation = re.compile(r'([\.\?\!]\s+)')
    # Reserve float number
    regFloat = '\d+\.\d+'
    # Reserve person name
    regName = '[A-Z]+(\.[A-Za-z]+)+'
    regNonEndings = regName + '|' + regFloat
    NonEndings = re.compile(regNonEndings)
    parts = EndPunctuation.split(text)
    res = []
    sentence = []
    for part in parts:
        if len(part) and len(sentence) and EndPunctuation.match(sentence[-1]) and not NonEndings.search(
                ''.join(sentence)):
            res.append(''.join(sentence))
            sentence = []
        if len(part):
            sentence.append(part)
    if len(sentence):
        further_split = False
        # check if a full stop has been split as a separate element
        for i, fragment in enumerate(sentence):
            if all(x in ('.', ' ') for x in fragment):
                # merge with previous element
                sentence[i - 1: i + 1] = [''.join(sentence[i - 1: i + 1])]
                further_split = True
        if further_split:
            res.extend(sentence)
        else:
            res.append(''.join(sentence))

    return res


def tokenize(text, token_size):
    doc = sent_tokenize(text)
    res = []

    token = ""
    for sent in doc:
        tmp = token + sent
        if len(tmp.split()) >= token_size and token:
            res.append(token)
            token = sent
        else:
            token += sent + " "

    if token not in res:
        res.append(token)

    return res


def extract_tokens(df, token_size):
    pg = []
    tokens = []
    for index, row in df.iterrows():
        page = row["num"]
        text = row["text"]
        pg_tokens = tokenize(text, token_size)
        tokens.extend(pg_tokens)
        pg += [page] * len(pg_tokens)

    return pg, tokens


def load_dir(input_dir):
    tickers, names, pgs, reports, years, tokens = [], [], [], [], [], []

    files = os.listdir(input_dir)
    for file in files:
        info = file.split("_")
        ticker, name = info[0], " ".join(info[1].split("-"))
        date = info[-1].split(".")[0]
        report, year = file, date

        input_path = str(pathlib.Path.cwd().joinpath(input_dir, file))
        # output_path = str(pathlib.Path.cwd().joinpath(output_dir, name + ".csv"))

        df = pd.read_csv(input_path, header=None, skiprows=1, names=["num", "text"])
        pg, token = extract_tokens(df, token_size)

        tickers += [ticker] * len(pg)
        names += [name] * len(pg)
        reports += [report] * len(pg)
        years += [year] * len(pg)
        pgs += pg
        tokens += token
        # save_file(df_res, file, output_path)

    df_res = pd.DataFrame(
        {'ticker': tickers, 'company name': names, 'years': years, 'page': pgs, 'tokens': tokens})
    df_res.to_csv("result.csv", index=False, sep=',')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='input parameters')
    parser.add_argument('--dir', help='Directory of input file')
    parser.add_argument('--token-size', help='Token size', required=True)

    args = parser.parse_args()

    input_dir = args.dir
    token_size = int(args.token_size)

    if input_dir:
        load_dir(input_dir)
