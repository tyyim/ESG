import hashlib
import logging
import pathlib
import json
import time

import pandas as pd
import requests
import bs4
import os
from requests.packages.urllib3.exceptions import InsecureRequestWarning

requests.packages.urllib3.disable_warnings(InsecureRequestWarning)
import urllib3

urllib3.disable_warnings()


def download(url, filename, file_hash_set=set()):
    try:
        os.mkdir(os.path.join(os.getcwd(), output_dir))
    except FileExistsError:
        pass
    try:
        r = requests.get(url, verify=False, timeout=300)
    except requests.Timeout:
        logger.warning('download timeout, url: {}, http status code: {}'.format(url, r.status_code))
        return
    if r.status_code != 200:
        logger.warning('download failed, url: {}, http status code: {}'.format(url, r.status_code))
        return
    if 'pdf' not in r.headers['Content-type']:
        logger.warning('download failed, url: {}, content type is not pdf: {}'.format(url, r.headers['Content-type']))
        return
    if len(r.content) < 1048576:  # 1MB
        logger.warning(
            'skip file, content length too small, url: {}, report file size in bytes: {}'.format(url, len(r.content)))
        return
    if hashlib.md5(r.content).hexdigest() in file_hash_set:
        logger.warning('skip file, content hash already exists, url: {}, report file size in bytes: {}'.format(url, len(
            r.content)))
        return
    else:
        file_hash_set.add(hashlib.md5(r.content).hexdigest())
    with open(os.path.join(os.getcwd(), output_dir, filename), 'wb') as f:
        f.write(r.content)
    logger.info('download complete, url: {}, filename: {}'.format(url, filename))


def output_name_convention(cname, symbol, year):
    return '{}_{}_{}.pdf'.format(symbol, '-'.join(cname.split()), year)


class CustomFormatter(logging.Formatter):
    grey = "\x1b[38;20m"
    yellow = "\x1b[33;20m"
    red = "\x1b[31;20m"
    bold_red = "\x1b[31;1m"
    reset = "\x1b[0m"
    format = '[%(asctime)-15s] %(levelname)s %(message)s'

    FORMATS = {
        logging.DEBUG: grey + format + reset,
        logging.INFO: grey + format + reset,
        logging.WARNING: yellow + format + reset,
        logging.ERROR: red + format + reset,
        logging.CRITICAL: bold_red + format + reset
    }

    def format(self, record):
        log_fmt = self.FORMATS.get(record.levelno)
        formatter = logging.Formatter(log_fmt)
        return formatter.format(record)


def config_output_log(output_dir):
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


output_dir = './output/'
from_date = "20170101"
to_date = "20230208"
config_output_log(output_dir)
log_name = time.strftime('scraper-' + '%Y-%m-%d-%H-%M-%S', time.localtime(time.time())) + '.log'
FORMAT = '[%(asctime)-15s] %(levelname)s %(message)s'
logging.basicConfig(level=logging.INFO, format=FORMAT, datefmt='%a, %d %b %Y %H:%M:%S', filename='./log/' + log_name)
logger = logging.getLogger(__name__)
formatter = CustomFormatter()


def main():
    df = pd.read_excel('./HK-listedco_industrycode.xlsx')
    banks = df[df['GICS Ind Name']=='Banks']
    for index, row in banks.iterrows():
        ticker, cname = row["Ticker"], row["Name"]
        if not ticker or not isinstance(ticker, str) or not cname:
            continue

        symbol = ticker.split()[0]
        if not symbol.isdigit():
            continue
        
        url_get_id = "https://www1.hkexnews.hk/search/prefix.do?&callback=callback&lang=EN&type=A" \
                     "&name={}&market=SEHK&_=1675904168784".format(symbol)
        result = requests.get(url_get_id).content.decode('utf-8')[9:-3]
        result = json.loads(result)
        
        stockId = -1
        for stockInfo in result['stockInfo']:
            if int(stockInfo['code']) == int(symbol):
                stockId = stockInfo['stockId']
                break
        if stockId == -1:
            continue
        
        url = "https://www1.hkexnews.hk/search/titlesearch.xhtml?lang=EN&category=0&market=SEHK&searchType=1&documentType" \
              "=-1&t1code=40000&t2Gcode=-2&t2code=40400&stockId={}&from={}&to={}&MB-Daterange=0&title= ".format(stockId,
                                                                                                           from_date,
                                                                                                           to_date)
        x = requests.get(url)

        soup = bs4.BeautifulSoup(x.content, "html.parser")
        target = soup.find_all("div", class_="doc-link")

        for each in target:
            link = each.a["href"]
            year = link.split("/")[4]
            url = 'https://www1.hkexnews.hk/{}'.format(link)

            filename = output_name_convention(cname, symbol, year)
            download(url, filename)


if __name__ == '__main__':
    main()
