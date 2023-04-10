#%%
import pandas as pd
import os
import openai
from functools import wraps
import logging
import time
import argparse
import tqdm

class CustomFormatter(logging.Formatter):
    
    grey = "\x1b[38;20m"
    yellow = "\x1b[33;20m"
    red = "\x1b[31;20m"
    bold_red = "\x1b[31;1m"
    reset = "\x1b[0m"
    FORMAT = '[%(asctime)s %(levelname)s] %(message)s'

    FORMATTERS = {
        logging.DEBUG: logging.Formatter(grey + FORMAT + reset),
        logging.INFO: logging.Formatter(FORMAT),
        logging.WARNING: logging.Formatter(yellow + FORMAT + reset),
        logging.ERROR: logging.Formatter(red + FORMAT + reset),
        logging.CRITICAL: logging.Formatter(bold_red + FORMAT + reset),
    }

    def format(self, record):
        log_fmt = self.FORMATTERS.get(record.levelno)
        return log_fmt.format(record)

logging.basicConfig(level=logging.INFO, format='[%(asctime)s %(name)s %(levelname)s] %(message)s', datefmt='%H:%M:%S')  # default stderr handler
logger = logging.getLogger()
logger.handlers[0].setFormatter(CustomFormatter())

def rate_limited(func, sleep_time=1, retry=5, excepted_exceptions=(Exception,), *args, **kwargs):
    "Rate limit the function calls, retry if failed, and increase sleep time if failed."
    @wraps(func)
    def wrapper(*args, **kwargs):
        nonlocal sleep_time
        sleep_time = 1  # 1 2 4 8
        logging.debug('sleeping for {:.2f} seconds'.format(sleep_time))
        time.sleep(sleep_time)
        retry_counter = 0
        while retry_counter < retry:

            try:
                return func(*args, **kwargs)
            except excepted_exceptions as e:
                retry_counter += 1
                sleep_time *= 2
                
                logging.warning('Retrying {} time. Increase sleep time to {:.2f}. Error: {} {}'.format(retry_counter, sleep_time, type(e), e))
                
                if retry_counter == retry:
                    raise
                else:
                    time.sleep(sleep_time)
    return wrapper


def get_parser():
    parser = argparse.ArgumentParser()

    # log
    parser.add_argument('--log', default='INFO', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'], help='log level')

    return parser

DEFAULT_OPENAI_SETTINGS = {
    "model": "gpt-3.5-turbo",
    "temperature": 0.1,
    "n": 1,
    "stream": False,
}
GPT4_SETTINGS = DEFAULT_OPENAI_SETTINGS.copy()
GPT4_SETTINGS['model'] = 'gpt-4'
openai.api_key = os.environ['OPENAI_API_KEY']
DEBUG = os.environ.get('DEBUG', False)
# %%
@rate_limited
def get_openai_gpt_result(message, config=DEFAULT_OPENAI_SETTINGS):
    dict_message = {"role": "user", "content": message}
    
    _config = DEFAULT_OPENAI_SETTINGS.copy()
    _config.update(config)
    dict_messages = [dict_message]
    logger.debug('openai message: {}'.format(dict_messages))
    try:
        result = openai.ChatCompletion.create(messages=dict_messages, **_config)
        logger.debug('openai result: {}'.format(result))
        return result
    except (openai.error.InvalidRequestError,
            openai.error.AuthenticationError,
            openai.error.RateLimitError,) as e:
        logger.error('Error: {} {}'.format(type(e), e))
        raise

def parse_openai_result(result):
    try:
        return {
            'response': result['choices'][0]['message']['content'],
            'usage': result['usage']['total_tokens'],
        }
    except (KeyError, IndexError) as e:
        logger.error('Error: {} {}'.format(type(e), e))
        raise

example_result = {
  "choices": [
    {
      "finish_reason": "stop",
      "index": 0,
      "message": {
        "content": "Systemic Risk Management",
        "role": "assistant"
      }
    }
  ],
  "created": 1680530064,
  "id": "chatcmpl-71EvY2FJEsFX39dmOlWzlWVxRzv5v",
  "model": "gpt-4-0314",
  "object": "chat.completion",
  "usage": {
    "completion_tokens": 4,
    "prompt_tokens": 172,
    "total_tokens": 176
  }
}

# print(parse_openai_result(example_result))
    
# %%
def classify_paragraph(paragraph, config=DEFAULT_OPENAI_SETTINGS, question_template = '''"{}"
which topic the paragraph belongs to:
Business Ethics
Financial Inclusion & Capacity Building
Incorporation of Environmental, Social, and Governance Factors in Credit Analysis
Not Material
Systemic Risk Management'''):
    question = question_template.format(paragraph)
    result = get_openai_gpt_result(question, config=config)
    return parse_openai_result(result)


# %%

def classify(df, col_name, classification_col_name='Classification', show_progress_bar=True, classifier=lambda x: classify_paragraph(x, DEFAULT_OPENAI_SETTINGS)['response']):
    """
    @param df: dataframe with columns 'Paragraph' and 'Label', changes will be made inplace
    """
    df[classification_col_name] = None
    
    if show_progress_bar:
        enumerator = tqdm.tqdm(df.iterrows(), total=len(df))
    else:
        enumerator = df.iterrows()
    
    for i, row in enumerator:
        doc = row[col_name]
        # classifier
        summary = classifier(doc)
        # summary = classify_paragraph(doc, config)['response']
        df.loc[i, classification_col_name] = summary

#%%

#%%
# classify(df, 'text', config=GPT4_SETTINGS, classification_col_name='gpt4_Classification')
# df['gpt4_Classification'].value_counts()

# # %%
# sample_df = df.groupby('categories').apply(lambda x: x.sample(3)).reset_index(drop=True)
# t = '['
# for i, row in sample_df.iterrows():
#     # print(row)
#     t += """{{{{"text": "{}", "label": "{}"}}}},""".format(row['text'], row['categories'])
# t = t[:-1] + ']'

# # %%
# ret = classify_paragraph(df.iloc[0]['text'], config=GPT4_SETTINGS, question_template = t+'''\ngiven the above examples, which topic the paragraph "{}" belongs to:
#     Financial Inclusion & Capacity Building
# Incorporation of Environmental, Social, and Governance Factors in Credit Analysis
# Not Material
# Systemic Risk Management''')


# # %%
df = pd.read_excel('Labelled_data_for_setfit_training.xlsx')

# %%
temp_df = df.copy()
# get the first 10 rows
temp_df = temp_df.iloc[:10]

#%%
prompt = """Your task is to classify the given statements as either "Specific" or "Generic". A specific statement contains detailed information or actions that directly relate to a subject or entity, while a generic statement is vague, high-level, or not directly related to the subject or entity. Your response should be a single word: "Specific" or "Generic".
{}"""
classifier = lambda x: classify_paragraph(x, GPT4_SETTINGS, question_template=prompt)['response']
classify(df, 'text', classification_col_name='Specific/Generic', classifier=classifier)

# %%
df.to_csv('Labelled_data_for_setfit_training.specific.csv', index=False)