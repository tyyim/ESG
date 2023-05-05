#%%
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

target_filename = 'Human_extraction_sample_incorp_ESG_credit.csv'
DEBUG = True
logging.info('DEBUG Mode: {}'.format(DEBUG))
output_dir = 'output'
data_dir = 'data'
output_file_prefix = 'bertopic_banks'
openai.api_key = os.environ['OPENAI_API_KEY']
#%%
en_stopwords = open(os.path.join(data_dir, 'en_stopwords.txt'), 'r').read(
).splitlines()  # list of stop words
# stop_words = ['the', 'and', 'in', 'to', 'of', 'with', 'for', 'as', 'by']
# en_stopwords.extend(['BEA', 'hong', 'kong', 'BOC', 'bochk', 'hang', 'seng', 'boc', 'hkma'])
# https://raw.githubusercontent.com/igorbrigadir/stopwords/master/en/terrier.txt

df = pd.read_csv(target_filename, index_col=0)
if df.index.name is not None or df.index.name != 'Unnamed: 0':
    df = pd.read_csv(target_filename)
all_categories = df['categories'].unique().tolist()
#%%

def train_topic_model(docs, min_samples=1, random_state=None, representation_model=None):
    """_summary_

    :param docs: list of documents
    :min_samples: min_samples for hdbscan
    :param random_state: random_state for umap
    :return: topic_model
    :raises: ValueError(HDBSCAN), usually when min_samples is larger than the number of documents
    """
    # print(representation_model)
    # docs = df[df['categories'].str.contains('Incorporation of Environmental')]['tokens'].tolist()
    # docs = incorporation_docs1
    
    # bert stack
    # embedding_model=None,
    # umap_model: UMAP = None,
    # hdbscan_model: hdbscan.HDBSCAN = None,
    # vectorizer_model: CountVectorizer = None,
    # ctfidf_model: TfidfTransformer = None,

    # sentence-transformers, three choices: roberta-base-nli-stsb-mean-tokens, all-MiniLM-L6-v2, Tfidfvectorizer

    # Load sentence transformer model
    # sentence_model = SentenceTransformer("roberta-base-nli-stsb-mean-tokens")
    sentence_model = SentenceTransformer("all-MiniLM-L6-v2")

    # # Create documents embeddings
    embeddings = sentence_model.encode(docs, show_progress_bar=False)
    
    # vectorizer = TfidfVectorizer(min_df=5)
    # embeddings = vectorizer.fit_transform(docs)
    

    # Define UMAP model to reduce embeddings dimension
    umap_model = umap.UMAP(n_neighbors=15,
                        n_components=10,
                        min_dist=0.0,
                        metric='cosine',
                        low_memory=False,
                        random_state=random_state)  # for debugging, use a fixed random state
    # UMAP is stochastic by nature which means that every time you run it, you get different results.
    
    # umap_model = PCA(n_components=5)
    # PCA and k-Means have worked quite well?
    
    # umap_model = TruncatedSVD(n_components=5)

    # Define HDBSCAN model to perform documents clustering
    hdbscan_model = hdbscan.HDBSCAN(min_cluster_size=2,
                                    min_samples=min_samples,
                                    metric='euclidean',
                                    cluster_selection_method='eom',
                                    prediction_data=True)
    # min_samples if set to 1, it will be the same as DBSCAN
    # min_samples could not be larger or an error will be raised? why? ValueError: Cannot take a larger sample than population when 'replace=False'
    
    # n_clusters = the number of topics, fixed value
    # hdbscan_model = KMeans(n_clusters=10)
    
    # hdbscan_model = AgglomerativeClustering(n_clusters=10)
    # Some of these models do not have a .predict() method but still can be used in BERTopic. However, using BERTopic's .transform() function will then give errors.
    

    # Vectorizers will not affect the quality of topic clustering
    # filter out stop words
    vectorizer_model = CountVectorizer(ngram_range=(1, 3), stop_words=en_stopwords)
    # .update_topics() is that it allows you to tweak the topic representations without re-training your model! Thus, here we will be focusing on fine-tuning our topic representations after training our model.
    
    # ctfidf_model = TfidfTransformer()


    # Create BERTopic model
    topic_model = BERTopic(top_n_words=10,  # top 20 words per topic
                        # n_gram_range=(1, 3),  # same as CountVectorizer
                        calculate_probabilities=True,
                        
                        # embedding_model=sentence_model,
                        umap_model=umap_model,
                        hdbscan_model=hdbscan_model,
                        vectorizer_model=vectorizer_model,
                        # ctfidf_model=ctfidf_model,
                        representation_model=representation_model,
                        # use `pip install -U bertopic` to get the latest version, 0.14.0, to use representation_model parameter
                        
                        verbose=False,)
    # similarity_threshold_merging not supported in BERT 0.13.0


    # Train model, extract topics and probabilities
    topics, probabilities = topic_model.fit_transform(docs, embeddings)
    
    return topic_model

#%%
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

#%%
def jaccard_similarity(list1, list2):
    set1 = set(list1)
    set2 = set(list2)
    intersection = set1.intersection(set2)
    union = set1.union(set2)
    similarity = len(intersection) / len(union)
    return similarity

# jaccard_similarity([1,2,3], [2,3,5, 6])

#%%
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
    document_info = document_info[['Document', 'Topic']]
    df = df.merge(document_info, how='inner', left_on=col_name, right_on='Document')
    
    df = df.rename(columns={'Topic': topic_col_name})
    df = df.drop(columns=['Document'])
    return df, topic_model

# df, topic_model = topic_modeling(df)

#%%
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
    return wrapper


#%%

def summarize(df, summarizer, col_name='tokens', summary_col_name=None, show_progress_bar=True, **kwargs):
    "Generate summary for each row in the dataframe."
    # df['tokens'] -> df['tokens', 'Summary'], summarizer
    # this function will add a new column to the dataframe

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

# example usage of davinci summarizer
# summarize(df, rate_limited(openai_summarizer, rate_limit=1), col_name='Paragraph', summary_col_name='davinci_Summary')

# example usage of curie summarizer
# summarize(df, rate_limited(lambda x: openai_summarizer(x, model='text-curie-001'), rate_limit=2, excepted_exceptions=(openai.error.RateLimitError)), col_name='Paragraph', summary_col_name='curie_Summary')


# df.to_csv('Human_extraction_sample_incorp_ESG_credit.openai.summary.csv', index=False)

#%%
all_categories = all_categories[:1] # [:1]for testing
temp_result_list = []

print('min_samples=1')
for category in all_categories:
    # get all documents with the category
    category_df = df[df['categories'].str.contains(category)]
    category_df = category_df.reset_index(drop=True)
    
    print('Category: ', category)
    print('Number of documents: ', len(category_df))
    print('Number of words: ', category_df['tokens'].apply(lambda x: len(x.split())).sum())
    print('------------------------------------')
    for col in ['tokens', 'PEGASUS_summary', 'HCS_summary', 'T5_headline']:
        try:
            category_df, topic_model = topic_modeling(category_df, col_name=col, min_samples=1, random_state=42 if DEBUG else None)  # try min_samples=2 first
        except ValueError as e:
            print(f"Failed to train topic model with {col} column. Trying with min_samples=1. Error: {e}")
            category_df, topic_model = topic_modeling(category_df, col_name=col, min_samples=1)
        print('Token column: ', col)
        print('Number of topics:', len(topic_model.get_topic_info()))
        temp_result_list.append((category, col, topic_model))
        # getTopTopics(topic_model)
    print()
    
    # category_df.to_csv(
    #     os.path.join(output_dir,
    #                  '_'.join([output_file_prefix, f'{category}.csv'])),
    #     index=False)
    
    # compare the overlap between two topic columns
    # for col1, col2 in [('tokens', 'PEGASUS_summary'), ('tokens', 'HCS_summary'), ('tokens', 'T5_headline'), ('PEGASUS_summary', 'HCS_summary'), ('PEGASUS_summary', 'T5_headline'), ('HCS_summary', 'T5_headline')]:
    #     common_eles, matched_group = group_match(list(zip(category_df.index, category_df[col1 + '_Topic'])), list(zip(category_df.index, category_df[col2 + '_Topic'])))
    #     common_count, length = sum([len(v) for k, v in common_eles.items() if len(v) > 0]), len(category_df)
    #     print('{}:{}, common_count: {}, length: {}, common_count/length: {}'.format(col1, col2, common_count, length, common_count/length))

#%%
# from bertopic.representation import KeyBERTInspired
# from bertopic import BERTopic

# Create your representation model
# representation_model = KeyBERTInspired()  # AttributeError: 'NoneType' object has no attribute 'embed_documents'

# from bertopic.representation import PartOfSpeech
# from bertopic import BERTopic

# # Create your representation model
# # execute `python3 -m spacy download en_core_web_sm`
# representation_model = PartOfSpeech("en_core_web_sm")  # work, install spacy model first

# from bertopic.representation import MaximalMarginalRelevance
# from bertopic import BERTopic

# Use the representation model in BERTopic on top of the default pipeline
# representation_model = MaximalMarginalRelevance(diversity=0.3)  # work, no thing changed

# from bertopic.representation import ZeroShotClassification
# from bertopic import BERTopic

# # Create your representation model
# candidate_topics = ["space and nasa", "bicycles", "sports"]
# representation_model = ZeroShotClassification(candidate_topics, model="facebook/bart-large-mnli")  # work, no thing changed


# from transformers import pipeline
# from bertopic.representation import TextGeneration

# prompt = "I have a topic described by the following keywords: [banks]. Based on the previous keywords, what is this topic about?"

# # Create your representation model
# generator = pipeline('text2text-generation', model='google/flan-t5-base')
# representation_model = TextGeneration(generator)  # work, reduce the keyword to only one word

# import cohere
# from bertopic.representation import Cohere
# from bertopic import BERTopic
# from requests.exceptions import RetryError

# Cohere.original_extract_topics_func = Cohere.extract_topics
# def rate_limited(func, rate_limit=120, retry=5, *args, **kwargs):
#     def wrapper(*args, **kwargs):
#         logging.debug('sleeping for {} seconds'.format(rate_limit))
#         time.sleep(rate_limit)
#         retry_counter = 0
#         while retry_counter < retry:

#             try:
#                 return func(*args, **kwargs)
#             except RetryError as e:
#                 logging.warning('retrying {} time, Error: {}'.format(retry_counter, e))
#                 retry_counter += 1
#                 time.sleep(rate_limit * retry_counter)
        
#     return wrapper
# Cohere.extract_topics = rate_limited(Cohere.original_extract_topics_func, rate_limit=120)

# # Create your representation model
# co = cohere.Client('dWso174a1cOBQmQie8SzpvXXqjw7RbdljWUacK2J')
# representation_model = Cohere(co)  # work, trial token rate limit -> RetryError, very very slow


import openai
from bertopic.representation import OpenAI
from bertopic import BERTopic

# Create your representation model
openai.api_key = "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"
representation_model = OpenAI()  # work, good, recommended

# Use the representation model in BERTopic on top of the default pipeline
# topic_model = BERTopic(representation_model=representation_model)
cdf, model = topic_modeling(category_df, representation_model=representation_model, col_name='tokens', min_samples=1, random_state=42)

cdf, topic_model = topic_modeling(category_df, col_name='tokens', min_samples=1, random_state=42)



print(topic_model.get_topic(1))
print(model.get_topic(1))

#%%


#%%
# topic_model.get_topic_info()
#%% Data Visualization and Analysis

# intertopic distance map
# topic_model.visualize_topics()
# topic_model.hdbscan_model.condensed_tree_.plot(select_clusters=True, selection_palette=sns.color_palette())


# # %%
# # topic probability distribution
# topic_distr, _ = topic_model.approximate_distribution(docs)
# topic_model.visualize_distribution(topic_distr[1])

# #%%
# # Calculate the topic distributions on a token-level
# topic_distr, topic_token_distr = topic_model.approximate_distribution(docs, calculate_tokens=True)

# # Visualize the token-level distributions
# df = topic_model.visualize_approximate_distribution(docs[1], topic_token_distr[1])
# df


# visualize documents
# AttributeError: 'NoneType' object has no attribute 'embed_documents'
# %%
# the number of topics depends on documents
# idea1: use hbscan to cluster the topics get the number of topics and then use kmeans to cluster the topics?
