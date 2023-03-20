import os

import pandas as pd
import argparse
import logging
import pathlib
import time

import fitz
from operator import itemgetter
import re


# Find the most used font as text font
def find_text_style(doc):
    styles = {}
    font_counts = {}

    for page in doc:
        blocks = page.getText("dict")["blocks"]
        for b in blocks:  # iterate through the text blocks
            if b['type'] == 0:  # block contains text
                for l in b["lines"]:  # iterate through the text lines
                    for s in l["spans"]:  # iterate through the text spans

                        identifier = "{0}_{1}_{2}_{3}".format(s['size'], s['flags'], s['font'], s['color'])
                        styles[identifier] = {'size': s['size'], 'flags': s['flags'], 'font': s['font'],
                                              'color': s['color']}

                        font_counts[identifier] = font_counts.get(identifier, 0) + 1  #

    font_counts = sorted(font_counts.items(), key=itemgetter(1), reverse=True)

    if len(font_counts) < 1:
        raise ValueError("Zero discriminating fonts found!")

    return styles[font_counts[0][0]]


# Find the largest font in most page
def find_title_font(doc):
    sizes = []
    fonts = []

    for page in doc:
        largest_size = 0
        font = ""

        blocks = page.getText("dict")["blocks"]
        for b in blocks:  # iterate through the text blocks
            if b['type'] == 0:  # block contains text
                for l in b["lines"]:  # iterate through the text lines
                    for s in l["spans"]:  # iterate through the text spans

                        if (s['size'] > largest_size and len(s['text']) > 3):
                            largest_size = s['size']
                            font = s['font']

        if largest_size != 0:
            sizes.append(largest_size)
            fonts.append(font)

    title_size = max(set(sizes), key=sizes.count)
    title_font = max(set(fonts), key=fonts.count)
    return {"size": title_size, "font": title_font}


# clean data
def data_cleaning(text):
    # Eliminate \n
    s = text.replace("\n", " ")
    # Reserve names
    name = re.compile(r'[A-Z]+(\.[A-Za-z]+)+')
    s = re.sub(name, "XXX", s)
    # Eliminate URLs
    s = re.sub(r'(https|http)?:\/\/(\w|\.|\/|\?|\=|\&|\%)*\b', '', s, flags=re.MULTILINE)
    # Eliminate special characters
    s = re.sub(r'[/$^&*()–à•>""[]“”:'';《》©�（）]•', ' ', s)
    # Eliminate Chinese words
    s = re.sub('[\u4e00-\u9fa5]', '', s)
    # Eliminate non-ASCII
    s = re.sub(r'[^\x00-\x7F]+', ' ', s)
    s = ' '.join(s.strip().split())
    return s


# exract paragraphs with a page
def text_within_page(page, text_style, title_style):
    flag = -1  # 0: text 1: title 2: subtitle(candidate)
    size = -1
    text = []
    subtitles = []

    subtitle = ""
    incomplete_sent = ""
    title = ""

    blocks = page.getText("dict")["blocks"]
    for i in range(len(blocks)):
        b = blocks[i]
        if b["type"] == 0:
            paragraph = ""
            blockstring = ""

            for l in b["lines"]:  # iterate through the text lines
                for s in l["spans"]:
                    if not s['text'].strip():
                        continue

                    blockstring += s['text']
                    if s['size'] == text_style['size'] and s['flags'] == text_style['flags'] and s['font'] == \
                            text_style['font'] and s['color'] == text_style['color']:
                        flag = 0

                    if s['size'] == title_style['size'] and s['font'] == title_style['font']:
                        flag = 1

                    size = s["size"]
                    font = s["font"]

            blockstring = data_cleaning(blockstring)

            if flag == 0:

                # fix seperate paragraph exception
                if incomplete_sent:
                    paragraph = incomplete_sent + " " + blockstring
                else:
                    paragraph = blockstring

                if paragraph:
                    if not paragraph.endswith("."):
                        incomplete_sent = paragraph
                    else:
                        text.append(paragraph)
                        subtitles.append(subtitle)
                        incomplete_sent = ""

            if flag == 1:
                title = blockstring

            if flag == -1:
                if size > text_style['size'] and size < title_style['size'] and font != text_style['font'] and len(
                        blockstring) > 3:
                    subtitle = blockstring

            flag = -1

    titles = [title] * len(text)
    return text, titles, subtitles


# filter page without text


def pdf_to_txt(fname):
    doc = fitz.open(fname)

    # get title and text font style
    title_style = find_title_font(doc)
    text_style = find_text_style(doc)

    result = {"page": [], "title": [], "subtitle": [], "text": []}
    for i in range(len(doc)):
        page = doc[i]

        text, titles, subtitles = text_within_page(page, text_style, title_style)
        result["text"] += text
        result["subtitle"] += subtitles
        result["title"] += titles
        result["page"] += [i + 1] * len(text)

    return result


def save_file(df, input_path, output_path):
    try:
        logging.info("Saving file: " + input_path + ", lines=" + str(df.shape[0]))
        df.to_csv(output_path, index=False, sep=',')
    except IOError:
        logging.warning("Failed to save file: " + output_path)


def load_dir(input_dir):
    res = {"ticker": [], "company name": [], "year": [],
           "page": [],
           "title": [], "subtitle": [], "text": []}

    files = os.listdir(input_dir)
    for file in files:
        if file.split(".")[-1] != "pdf":
            logging.warning("file" + file + " is not a pdf file")
            continue

        logging.info("Extracting report: " + file)

        info = file.split("_")
        ticker, name = info[0], " ".join(info[1].split("-"))
        date = info[-1].split(".")[0]
        report, year = file, date
        try:
            fname = str(pathlib.Path.cwd().joinpath(input_dir, file))
            data = pdf_to_txt(fname)
            num = len(data["text"])

            res["ticker"] += [ticker] * num
            res["company name"] += [name] * num
            res["year"] += [year] * num
            res["page"] += data["page"]
            res["title"] += data["title"]
            res["subtitle"] += data["subtitle"]
            res["text"] += data["text"]

            logging.info("Successfully Extracting report: " + file)
        except Exception:
            logging.warning("Something went wrong in file " + name)

    df = pd.DataFrame(res)
    df.to_csv("result.csv", index=False, sep=',')
    logging.info("Saving extracting result: " + " lines=" + str(df.shape[0]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='input parameters')
    parser.add_argument('--dir', help='Directory of input file', required=True)
    # parser.add_argument('--output-dir', help='Directory of output file', required=True)
    # parser.add_argument('--log', help='Filename of log')

    args = parser.parse_args()

    input_dir = args.dir
    # output_dir = args.output_dir
    # log = args.log
    log = 'extract-pdf_' + time.strftime('%Y-%m-%d_%H-%M-%S', time.localtime(time.time()))
    log_path = str(pathlib.Path.cwd().joinpath('log', log + ".log"))
    logging.basicConfig(filename=log_path, filemode="w", format="%(asctime)s %(levelname)s: %(message)s",
                        datefmt="%d-%m-%Y %H:%M:%S", level=logging.DEBUG)
    logger = logging.getLogger()
    console = logging.StreamHandler()
    console.setLevel(logging.DEBUG)
    console_formatter = logging.Formatter("%(asctime)s %(levelname)s: %(message)s")
    console.setFormatter(console_formatter)
    logger.addHandler(console)



    load_dir(input_dir)
