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
import csv

urllib3.disable_warnings()


def download(url, filename, file_hash_set=set()):
    try:
        os.mkdir(os.path.join(os.getcwd(), output_dir))
    except FileExistsError:
        pass
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/112.0.0.0 Safari/537.36"
        }
        r = requests.get(url, verify=False, timeout=300, headers=headers)
        time.sleep(1)
    except requests.Timeout:
        logger.warning('download timeout, url: {}, http status code: {}'.format(url, r.status_code))
        return
    except ConnectionResetError:
        logger.warning('ConnectionResetError: [Errno 54] Connection reset by peer, url: {}, http status code: {}'.format(url, r.status_code))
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
    # no stock code
    if symbol == '':
        return '{}_{}.pdf'.format('-'.join(cname.split()).upper(), year)

    return '{}_{}_{}.pdf'.format(symbol, '-'.join(cname.split()).upper(), year)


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
config_output_log(output_dir)
log_name = time.strftime('scraper-' + '%Y-%m-%d-%H-%M-%S', time.localtime(time.time())) + '.log'
FORMAT = '[%(asctime)-15s] %(levelname)s %(message)s'
logging.basicConfig(level=logging.INFO, format=FORMAT, datefmt='%a, %d %b %Y %H:%M:%S', filename='./log/' + log_name)
logger = logging.getLogger(__name__)
formatter = CustomFormatter()


def main(industry_list, type_list):
    """
    industry_list: the industries we need to filter
    type_list: the document types we need to filter
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/112.0.0.0 Safari/537.36"
    }
    URL = "https://www.sasb.org/company-use/sasb-reporters/"
    response = requests.get(URL, headers = headers)

    print(response)
    soup = bs4.BeautifulSoup(response.content, "html.parser")
    
    # get the table information
    items = soup.select('div.reporters-results > table > tr')

    publication_list = [] # define a list storing report's company's name, report URL...

    # get each report's information (company, report URL, industry, country, document_type, publication_year)
    for i in range(1, len(items)):
        industry = items[i].select('td')[1].text
        document_type = items[i].select('td')[4].text
        if industry in industry_list and document_type in type_list:
            try:
                company_name = items[i].select('td.name > a > span.text')[0].text
                if company_name != "China Development Financial Holding Corp" and company_name != "DGB Financial Group Inc" and \
                company_name != "Grupo Financiero Ficohsa SA":
                    print(str(company_name))
                else:
                    continue
            except:
                print("No links: ", items[i].select('td.name > span.no-link > span.text')[0].text)
                continue
            url = items[i].find('a', href=True)['href']
            country = items[i].select('td')[3].text
            publication_year = int(items[i].select('td')[5].text)-1

            
            filename = output_name_convention(str(company_name).replace("/", " "), "", str(publication_year))
            download(url, filename)

            publication_dict = {'company': company_name, 'url': url, 'country': country, 'year': publication_year, 
                                'industry': industry, 'document_type': document_type}

            publication_list.append(publication_dict)


    # store the downloaded report information in the csv file
    with open("report_records.csv", "a+") as f:
        writer = csv.writer(f)
        writer.writerow(["company", "industry", "country", "year", "document_type", "url"])
        for i in range(len(publication_list)):
            writer.writerow([publication_list[i]['company'], publication_list[i]['industry'], 
                            publication_list[i]['country'], publication_list[i]['year'], 
                            publication_list[i]['document_type'], publication_list[i]['url']])
    f.close()


if __name__ == '__main__':
    main(['Investment Banking & Brokerage'], ['ESG Report'])
