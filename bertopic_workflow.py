# %%
target_filename = 'data/extract_result_hkex_reports_clean.csv'
document_col = 'text' # 'tokens' 'Paragraph' 'text'  # column name of the document to be clustered
summary_document_col_flag = False  # whether to use the summary document as the document to be clustered
DEBUG = True
data_dir = 'data'  # source data directory
output_dir = 'output'
output_file_prefix = target_filename.split('.')[0]


import os
from functools import wraps
import time
from datetime import datetime
import logging
from collections import defaultdict
import requests
import tqdm

import numpy as np
import pandas as pd
from bertopic import BERTopic
import seaborn as sns
import matplotlib.pyplot as plt

from sklearn.datasets import fetch_20newsgroups
from sentence_transformers import SentenceTransformer
import umap
import hdbscan
from sklearn.cluster import *
from setfit import SetFitModel
# from cuml.cluster import HDBSCAN
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.feature_extraction.text import CountVectorizer

import openai
from bertopic.representation import OpenAI


logging.basicConfig(level=logging.WARNING, format='[%(asctime)s %(name)s %(levelname)s] %(message)s', datefmt='%H:%M:%S')  # use stderr for logging
logging.getLogger('BERTopic').setLevel(logging.WARNING)
logging.getLogger('sentence_transformers').setLevel(logging.WARNING)

os.environ['TOKENIZERS_PARALLELISM'] = 'false'  # to avoid parallelism issues
os.environ.setdefault('OPENAI_API_KEY', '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')

openai.api_key = os.environ['OPENAI_API_KEY']

logging.info('DEBUG Mode: {}'.format(DEBUG))

# %%
def train_topic_model(docs, min_cluster_size=2, min_samples=1, random_state=None, embeddings=None, embedding_model=None, umap_model=None, hdbscan_model=None, vectorizer_model=None, ctfidf_model=None, representation_model=None):
    """_summary_

    :param docs: list of documents
    :min_samples: min_samples for hdbscan
    :param random_state: random_state for umap
    :return: topic_model
    :raises: ValueError(HDBSCAN), usually when min_samples is larger than the number of documents
    
    TODO: TypeError: Cannot use scipy.linalg.eigh for sparse A with k >= N. Use scipy.linalg.eigh(A.toarray()) or reduce k.
    """
    if embeddings is None:
        sentence_model = SentenceTransformer("all-MiniLM-L6-v2")
        embeddings = sentence_model.encode(docs, show_progress_bar=False)
    
    if umap_model is None:
        # Define UMAP model to reduce embeddings dimension
        umap_model = umap.UMAP(n_neighbors=15,
                            n_components=10,
                            min_dist=0.0,
                            metric='cosine',
                            low_memory=False,
                            random_state=random_state)  # for debugging, use a fixed random state

    if hdbscan_model is None:
        # Define HDBSCAN model to perform documents clustering
        hdbscan_model = hdbscan.HDBSCAN(min_cluster_size=min_cluster_size,
                                        min_samples=min_samples,
                                        metric='euclidean',
                                        cluster_selection_method='eom',
                                        prediction_data=True)

    if vectorizer_model is None:
        # Define vectorizer model to extract words from documents
        if os.path.exists('en_stopwords.txt'):
            en_stopwords = open(os.path.join(data_dir, 'en_stopwords.txt'), 'r').read(
).splitlines()  # list of stop words
            vectorizer_model = CountVectorizer(ngram_range=(1, 3), stop_words=en_stopwords)
        else:
            vectorizer_model = CountVectorizer(ngram_range=(1, 3))
    
    topic_model = BERTopic(top_n_words=10,
                        calculate_probabilities=True,
                        
                        embedding_model=embedding_model,
                        umap_model=umap_model,
                        hdbscan_model=hdbscan_model,
                        vectorizer_model=vectorizer_model,
                        ctfidf_model=ctfidf_model,
                        representation_model=representation_model,
                        # use `pip install -U bertopic` to get the latest version, 0.14.0, to use representation_model parameter
                        
                        verbose=False,)
    # similarity_threshold_merging not supported in BERT 0.13.0


    # Train model, extract topics and probabilities
    topics, probabilities = topic_model.fit_transform(docs, embeddings)
    
    return topic_model

# %%
# utility function to get top topics
def getTopTopics(model, min_score=0.01, stopwords=[]):
    for topics in range(0, (len(model.get_topic_info()))):
        topic = model.get_topic(topics)
        if topic is False:
            continue  # skip topic -1
        print(f"\nTopic: {topics}\n")
        for t in model.get_topic(topics):
            if t[1] >= min_score and t[0] not in stopwords:
                print(f"\t{t[0]:<12} | \t{t[1]}")

# %%
def jaccard_similarity(list1, list2):
    set1 = set(list1)
    set2 = set(list2)
    intersection = set1.intersection(set2)
    union = set1.union(set2)
    similarity = len(intersection) / len(union)
    return similarity

# jaccard_similarity([1,2,3], [2,3,5, 6])

# %%
def group_match(list1, list2):
    # list1 = [(1, 1), (2, 1), (3, 1), (4, 2), (5,2)]
    # list2 = [(1,4), (2,1), (3,1), (4,4), (5,4)]

    grouped_list1 = defaultdict(list)
    for item in list1:
        if item[1] == -1:
            continue
        grouped_list1[item[1]].append(item[0])

    grouped_list2 = defaultdict(list)
    for item in list2:
        grouped_list2[item[1]].append(item[0])

    matching = {}
    matched_groups = set([-1])  # skip -1
    for group1, items1 in grouped_list1.items():
        max_similarity = 0
        match = None
        for group2, items2 in grouped_list2.items():
            if group2 in matched_groups:
                continue
            similarity = jaccard_similarity(items1, items2)
            if similarity > max_similarity:
                max_similarity = similarity
                match = group2
        if match is not None:
            matching[group1] = match
            matched_groups.add(match)

    common_elements = defaultdict(list)
    for group1, group2 in matching.items():
        common = set(grouped_list1[group1]).intersection(grouped_list2[group2])
        common_elements[group1] = list(common)
    
    return common_elements, matching

# group_match([(1, 1), (2, 1), (3, 1), (4, 2), (5,2), (7,5)], [(1,4), (2,1), (3,1), (4,4), (5,4), (6,4)])
# defaultdict(list, {1: [2, 3], 2: [4, 5]})

# %%
# decorator for calculating execution time
def timeit(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        logging.info(f"{func.__name__} took {end - start} seconds")
        return result
    return wrapper

@timeit
def topic_modeling(df, col_name='tokens', topic_col_name=None, **kwargs):
    # df['tokens'] -> df['tokens', 'Topic'], topic_model
    topic_model = None
    if topic_col_name is None:
        topic_col_name = col_name + '_Topic'
    
    docs = df[col_name].tolist()
    topic_model = train_topic_model(docs, **kwargs)
    document_info = topic_model.get_document_info(docs)
    document_info = document_info[['Document', 'Topic', 'Top_n_words']]
    df = df.merge(document_info, how='inner', left_on=col_name, right_on='Document')
    df['Top_n_words'] = df['Top_n_words'].apply(lambda x: x.replace('-', ' ').strip())
    
    
    df = df.rename(columns={'Topic': topic_col_name, 'Top_n_words': topic_col_name + '_Representation'})
    df = df.drop(columns=['Document'])
    return df, topic_model

# df, topic_model = topic_modeling(df)

# %%
def openai_summarizer(text, prompt='TL;DR', model='text-davinci-003', **kwargs):
    kwargs.setdefault("temperature", 0.7)
    kwargs.setdefault("max_tokens", 60)
    kwargs.setdefault("top_p", 1.0)
    kwargs.setdefault("frequency_penalty", 0.0)
    kwargs.setdefault("presence_penalty", 1.0)

    response = openai.Completion.create(
        model=model,
        prompt=text + '\n\n' + prompt + '\n',
        **kwargs
        )
    # TODO: raise what error?
    
    return response.choices[0].text.strip()

def rate_limited(func, rate_limit=1, retry=5, excepted_exceptions=(Exception,), *args, **kwargs):
    "Rate limit the function calls, retry if failed, and increase sleep time if failed."
    sleep_time = rate_limit
    error_resolved = False
    @wraps(func)
    def wrapper(*args, **kwargs):
        nonlocal sleep_time
        logging.debug('sleeping for {:.2f} seconds'.format(sleep_time))
        time.sleep(sleep_time)
        retry_counter = 0
        while retry_counter < retry:

            try:
                return func(*args, **kwargs)
            except excepted_exceptions as e:
                retry_counter += 1
                sleep_time += rate_limit
                
                logging.warning('Retrying {} time. Increase sleep time to {:.2f}. Error: {} {}'.format(retry_counter, sleep_time, type(e), e))
                time.sleep(sleep_time)
                
                if retry_counter == retry:
                    raise
            # else:
                
    return wrapper

if not hasattr(OpenAI, 'original_extract_topics'):
    # should only excute once
    OpenAI.original_extract_topics = OpenAI.extract_topics
    OpenAI.extract_topics = rate_limited(OpenAI.original_extract_topics, rate_limit=4)

# %%
def summarize(df, summarizer, col_name='tokens', summary_col_name=None, show_progress_bar=True, **kwargs):
    "Generate summary for each row in the dataframe."
    # df['tokens'] -> df['tokens', 'Summary'], summarizer
    # this function will add a new column to the dataframe
    # will display progress bar if show_progress_bar is True

    if summary_col_name is None:
        summary_col_name = col_name + '_Summary'
    df[summary_col_name] = None
    
    if show_progress_bar:
        enumerator = tqdm.tqdm(df.iterrows(), total=len(df))
    else:
        enumerator = df.iterrows()
    
    for i, row in enumerator:
        doc = row[col_name]
        summary = summarizer(doc, **kwargs)
        df.loc[i, summary_col_name] = summary
    return df

if __name__ == '__main__':

    # %%
    en_stopwords = open(os.path.join(data_dir, 'en_stopwords.txt'), 'r').read(
    ).splitlines()  # list of stop words
    # stop_words = ['the', 'and', 'in', 'to', 'of', 'with', 'for', 'as', 'by']
    # en_stopwords.extend(['BEA', 'hong', 'kong', 'BOC', 'bochk', 'hang', 'seng', 'boc', 'hkma'])
    # https://raw.githubusercontent.com/igorbrigadir/stopwords/master/en/terrier.txt

    df = pd.read_csv(target_filename, index_col=0)
    if df.index.name is not None or df.index.name != 'Unnamed: 0':
        df = pd.read_csv(target_filename)


    # %%
    # perform summarization
    if summary_document_col_flag:
        # davinci
        # summarize(df, rate_limited(openai_summarizer, rate_limit=1), col_name=document_col, summary_col_name='davinci_Summary')

        # curie
        summarize(df, rate_limited(lambda x: openai_summarizer(x, model='text-curie-001'), rate_limit=2, excepted_exceptions=(openai.error.RateLimitError)), col_name=document_col, summary_col_name='curie_Summary')

    # %%
    topic_modeling_kwargs = {
        'min_samples': 1,
        "random_state": 42 if DEBUG else None,
    }
    df, topic_model = topic_modeling(df, col_name=document_col, **topic_modeling_kwargs)

    # %%
    all_categories = df['categories'].unique().tolist()
    all_categories = all_categories[:] # [:1]for testing
    temp_result_list = []

    representation_model = OpenAI(prompt='TL;DR', model='text-davinci-003')
    topic_modeling_kwargs = {
        'min_samples': 1,
        "random_state": 42 if DEBUG else None,
        "representation_model": representation_model
    }
    save_category_df_flag = False
    topic_modeling_cols = [document_col, 'davinci_Summary', 'curie_Summary']

    merge_category_df_flag = True
    save_merged_df_flag = True
    merged_df = None

    # split dataframe by category
    for category in all_categories:
        # get all documents with the category
        category_df = df[df['categories'].str.contains(category)]
        category_df = category_df.reset_index(drop=True)
        
        print('Category: ', category)
        print('Number of documents: ', len(category_df))
        print('Number of words: ', category_df[document_col].apply(lambda x: len(x.split())).sum())
        print('------------------------------------')
        for col in topic_modeling_cols:
            try:
                category_df, topic_model = topic_modeling(category_df, col_name=col, **topic_modeling_kwargs)
            except ValueError as e:
                print(f"Failed to train topic model with {col} column. Trying with min_samples=1. Error: {e}")
                alerted_topic_modeling_kwargs = topic_modeling_kwargs.copy()
                alerted_topic_modeling_kwargs['min_samples'] = 1
                category_df, topic_model = topic_modeling(category_df, col_name=col, **alerted_topic_modeling_kwargs)
            except TypeError as e:
                print(f"Failed to train topic model with {col} column. Error: {e}")
                # TypeError: Cannot use scipy.linalg.eigh for sparse A with k >= N. Use scipy.linalg.eigh(A.toarray()) or reduce k.
                continue
            
            print('Token column: ', col)
            print('Number of topics:', len(topic_model.get_topic_info()))
            temp_result_list.append((category, col, category_df, topic_model))
        print()
        
        # merge category_df into one DataFrame summarized_df
        if merge_category_df_flag:
            if merged_df is None:
                merged_df = category_df
            else:
                merged_df = pd.concat([merged_df, category_df], ignore_index=True)

        if not save_category_df_flag:
            continue
        
        # save category_df
        if not os.path.exists(os.path.join(output_dir, output_file_prefix)):
            os.makedirs(os.path.join(output_dir, output_file_prefix))
        
        # category_df will be saved at output_dir/output_file_prefix/category.csv
        output_filename = os.path.join(output_dir, output_file_prefix, f'{category}.csv')
        category_df.to_csv(output_filename, index=False)
        
    if merge_category_df_flag:
        df = merged_df
        if save_merged_df_flag:
            output_filename = os.path.join(output_dir, output_file_prefix + '.merged.csv')
            df.to_csv(output_filename, index=False)


    # %%
    merged_df


