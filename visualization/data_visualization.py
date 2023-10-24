#!/usr/bin/env python
# coding: utf-8

import pandas as pd 
import json
import numpy as np
import argparse
from collections import defaultdict
import plotly.graph_objects as go
import plotly.express as px
from jupyter_dash import JupyterDash
from dash import html, dcc
from dash.dependencies import Input, Output


parser = argparse.ArgumentParser(description='input parameters')
parser.add_argument('--filepath', help='filepath of the topic file', required=True)
parser.add_argument('--SASB_topic', help='SASB material topics', required=True)
parser.add_argument('--whether_time_series', help='draw time series diagram or not', required=True)
args = parser.parse_args()
path = args.filepath
SASB_topic = args.SASB_topic
time_series_flag = args.whether_time_series

# #### Load the dataset
df_company = pd.read_csv("report_records.csv")
df_topic = pd.read_excel(path)

# A dictionary storing the company name
with open("company_mapping.json") as f:
    company_dict = json.load(f)
f.close()


# A dictionary that stores the region information
with open("region_mapping.json") as f:
    region_dict = json.load(f)
f.close()

# Rename company name & add country column
region_list = [" " for i in range(len(df_topic))]
country_list = [" " for i in range(len(df_topic))]
df_topic['region'] = region_list
df_topic['country'] = country_list
for i in range(len(df_topic)):
    try:
        country = df_company[df_company['company'] == company_dict[df_topic['company_name'][i]]]['country'].tolist()[0]
    except:
        print(i)
    df_topic['company_name'][i] = company_dict[df_topic['company_name'][i]]
    df_topic['country'][i] = country
    df_topic['region'][i] = region_dict[country]

# Compute the number of topics
num_topic = len(df_topic['chatgpt_Headline_Topic'].unique().tolist()) - 1
print("num_topic: ", num_topic)


# #### Data Preprocessing
# Containing five years data: 2016, 2017, 2018, 2019, 2020, 2021 and 2022
def generate_para_words(year):
    """
    Return new dataframe with company name, country, region and words of each topic
    """
    company_topic_list = []
    if year == 2022:
        topic = df_topic[df_topic['year'] == 2022].groupby('company_name')['chatgpt_Headline_Topic']
    elif year == 2021:
        topic = df_topic[df_topic['year'] == 2021].groupby('company_name')['chatgpt_Headline_Topic']
    elif year == 2020:
        topic = df_topic[df_topic['year'] == 2020].groupby('company_name')['chatgpt_Headline_Topic']
    elif year == 2019:
        topic = df_topic[df_topic['year'] == 2019].groupby('company_name')['chatgpt_Headline_Topic']
    elif year == 2018:
        topic = df_topic[df_topic['year'] == 2018].groupby('company_name')['chatgpt_Headline_Topic']
    elif year == 2017:
        topic = df_topic[df_topic['year'] == 2017].groupby('company_name')['chatgpt_Headline_Topic']
    else:
        topic = df_topic[df_topic['year'] == 2016].groupby('company_name')['chatgpt_Headline_Topic']
    
    for key, value in topic:
        
        topic_para_words_dict = dict.fromkeys(range(num_topic),0)
    
        df_temp = df_topic[df_topic['company_name'] == key]
        df_temp = df_temp[df_temp['year']==year]
        # compute the total words of paragraphs
        for j in range(num_topic):
            result = 0
            for m in range(len(list(df_temp[df_temp['chatgpt_Headline_Topic'] == j]['text']))):
                temp_list = list(df_temp[df_temp['chatgpt_Headline_Topic'] == j]['text'])
                word_list = temp_list[m].split(" ")
                result += len(word_list)
            topic_para_words_dict[j] = result
            
        company_topic_list.append([key, topic_para_words_dict])
    
    # store in the dataframe
    topic_words = []
    for i in range(num_topic):
        topic_words.append([])

    company_name = []
    country = []
    region = []
    for j in range(len(company_topic_list)):
        company_name.append(company_topic_list[j][0])
        corresponding_country = df_topic[df_topic['company_name'] == company_topic_list[j][0]]['country'].tolist()[0]
        country.append(corresponding_country)
        region.append(region_dict[corresponding_country])
        for i in range(num_topic):
            topic_words[i].append(company_topic_list[j][1][i])

    dict_1 = {"company_name": company_name, "country": country, "region": region}
    for i in range(num_topic):
        dict_key = "T" + str(i)
        dict_1[dict_key] = topic_words[i]

    df_paragraph_words_sum = pd.DataFrame(dict_1)
    return df_paragraph_words_sum

# 2022
df_2022 = generate_para_words(2022)
# 2021
df_2021 = generate_para_words(2021)
# 2020
df_2020 = generate_para_words(2020)
# 2019
df_2019 = generate_para_words(2019)
# 2018
df_2018 = generate_para_words(2018)
# 2017
df_2017 = generate_para_words(2017)
# 2016
df_2016 = generate_para_words(2016)

index_ = []
for i in range(num_topic):
    index_.append('T' + str(i))

def figure_ranking(dataframe, index_):
    value = []
    for j in range(num_topic):
        result = 0
        for i in range(len(dataframe[index_].values.tolist())):
            result += dataframe[index_].values.tolist()[i][j]
        value.append(result/len(dataframe[index_].values.tolist()))
    df = pd.DataFrame({"Topics":index_, "Value": value})
    layout = go.Layout(title="Overall Disclosure Word Count Ranking",
                  xaxis=dict(title="Topics"),
                  yaxis=dict(title="Disclosure Word Counts"))
    data = [go.Bar(
        x=df.sort_values("Value",ascending=False)["Topics"].values.tolist(),
        y=df.sort_values("Value",ascending=False)["Value"].values.tolist())]
    return go.Figure(data=data, layout=layout)

# #### Dashboard

def description_card(SASB_topic):
    """
    return: A Div containing dashboard title & descriptions.
    """
    headlines = "Welcome to the Dashboard: Display of disclosure word counts of " + SASB_topic
    return html.Div(
        id="description-card",
        children=[
            html.H2("Dashboard of Statistics", style={
            'textAlign': 'center'}),
            html.H3(headlines),
        ],
        style={'padding': 15, 'flex': 2}
    )

def year_2022_card():
    """
    return: A Div containing dashboard year 2022 graphs.
    """
    return html.Div(
        id="year-2022-card",
        children=[
            html.H3("Year 2022"),
            html.B(["Regions"]),
            html.Br(),
            html.Label(dcc.Dropdown(
                id='regions-dropdown-2022', clearable=False,
                value=df_2022['region'].unique().tolist()[0], options=[
                    {'label': c, 'value': c}
                    for c in df_2022['region'].unique().tolist()
                ])
            ),
            html.Br(),
            html.B("Topics Details"),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-companies-dropdown-2022-2', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id='graph1'),
            dcc.Graph(figure = figure_ranking(df_2022, index_)),
            html.H3("Comparison"),
            html.B(["Topics"]),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-regions-dropdown-2022', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id='graph2'),
            html.B(["Topics"]),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-companies-dropdown-2022', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id='graph3'),
            html.H3("Comparison of disclosure word counts for two companies"),
            html.Div(children="Choose two companies to compare: "),
            dcc.Dropdown(
                    id='companies-dropdown-2022-1', clearable=False,
                    value=1, options=[
                    {'label': df_2022['company_name'].unique().tolist()[c], 'value': c}
                    for c in range(len(df_2022['company_name'].unique().tolist()))
                ]),
            html.Br(),
            dcc.Dropdown(
                    id='companies-dropdown-2022-2', clearable=False,
                    value=2, options=[
                    {'label': df_2022['company_name'].unique().tolist()[c], 'value': c}
                    for c in range(len(df_2022['company_name'].unique().tolist()))
                ]),
            html.Br(),
            html.B("Topics Details"),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-companies-dropdown-2022-3', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id="bi-comparison-2022"),
            html.H3("Comparison of the disclosure word counts between companies and the average disclosure word counts"),
            html.Div(children="Choose the company to compare: "),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='companies-dropdown-2022-3', clearable=False,
                    value=2, options=[
                    {'label': df_2022['company_name'].unique().tolist()[c], 'value': c}
                    for c in range(len(df_2022['company_name'].unique().tolist()))
                ])
            ]),
            html.Br(),
            html.B("Topics Details"),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-companies-dropdown-2022-4', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id="bi-comparison-avg-2022"),
        ],
        style={'padding': 15, 'flex': 2}
    )

def year_2021_card():
    """
    return: A Div containing dashboard year 2022 graphs.
    """
    return html.Div(
        id="year-2021-card",
        children=[
            html.H3("Year 2021"),
            html.B(["Regions"]),
            html.Br(),
            html.Label(dcc.Dropdown(
                id='regions-dropdown-2021', clearable=False,
                value=df_2021['region'].unique().tolist()[0], options=[
                    {'label': c, 'value': c}
                    for c in df_2021['region'].unique().tolist()
                ])
            ),
            html.Br(),
            html.B("Topics Details"),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-companies-dropdown-2021-2', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id='graph4'),
            dcc.Graph(figure = figure_ranking(df_2021, index_)),
            html.H3("Comparison"),
            html.B(["Topics"]),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-regions-dropdown-2021', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id='graph5'),
            html.B(["Topics"]),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-companies-dropdown-2021', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id='graph6'),
            html.H3("Comparison of disclosure word counts for two companies"),
            html.Div(children="Choose two companies to compare: "),
            dcc.Dropdown(
                    id='companies-dropdown-2021-1', clearable=False,
                    value=1, options=[
                    {'label': df_2021['company_name'].unique().tolist()[c], 'value': c}
                    for c in range(len(df_2021['company_name'].unique().tolist()))
                ]),
            html.Br(),
            dcc.Dropdown(
                    id='companies-dropdown-2021-2', clearable=False,
                    value=2, options=[
                    {'label': df_2021['company_name'].unique().tolist()[c], 'value': c}
                    for c in range(len(df_2021['company_name'].unique().tolist()))
                ]),
            html.Br(),
            html.B("Topics Details"),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-companies-dropdown-2021-3', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id="bi-comparison-2021"),
            html.H3("Comparison of the disclosure word counts between companies and the average disclosure word counts"),
            html.Div(children="Choose the company to compare: "),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='companies-dropdown-2021-3', clearable=False,
                    value=2, options=[
                    {'label': df_2021['company_name'].unique().tolist()[c], 'value': c}
                    for c in range(len(df_2021['company_name'].unique().tolist()))
                ])
            ]),
            html.Br(),
            html.B("Topics Details"),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-companies-dropdown-2021-4', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id="bi-comparison-avg-2021"),
        ],
        style={'padding': 15, 'flex': 2}
    )

def year_2020_card():
    """
    return: A Div containing dashboard year 2022 graphs.
    """
    return html.Div(
        id="year-2020-card",
        children=[
            html.H3("Year 2020"),
            html.B(["Regions"]),
            html.Br(),
            html.Label(dcc.Dropdown(
                id='regions-dropdown-2020', clearable=False,
                value=df_2020['region'].unique().tolist()[0], options=[
                    {'label': c, 'value': c}
                    for c in df_2020['region'].unique().tolist()
                ])
            ),
            html.Br(),
            html.B("Topics Details"),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-companies-dropdown-2020-2', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id='graph7'),
            dcc.Graph(figure = figure_ranking(df_2020, index_)),
            html.H3("Comparison"),
            html.B(["Topics"]),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-regions-dropdown-2020', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id='graph8'),
            html.B(["Topics"]),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-companies-dropdown-2020', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id='graph9'),
            html.H3("Comparison of disclosure word counts for two companies"),
            html.Div(children="Choose two companies to compare: "),
            dcc.Dropdown(
                    id='companies-dropdown-2020-1', clearable=False,
                    value=1, options=[
                    {'label': df_2020['company_name'].unique().tolist()[c], 'value': c}
                    for c in range(len(df_2020['company_name'].unique().tolist()))
                ]),
            html.Br(),
            dcc.Dropdown(
                    id='companies-dropdown-2020-2', clearable=False,
                    value=2, options=[
                    {'label': df_2020['company_name'].unique().tolist()[c], 'value': c}
                    for c in range(len(df_2020['company_name'].unique().tolist()))
                ]),
            html.Br(),
            html.B("Topics Details"),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-companies-dropdown-2020-3', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id="bi-comparison-2020"),
            html.H3("Comparison of the disclosure word counts between companies and the average disclosure word counts"),
            html.Div(children="Choose the company to compare: "),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='companies-dropdown-2020-3', clearable=False,
                    value=2, options=[
                    {'label': df_2020['company_name'].unique().tolist()[c], 'value': c}
                    for c in range(len(df_2020['company_name'].unique().tolist()))
                ])
            ]),
            html.Br(),
            html.B("Topics Details"),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-companies-dropdown-2020-4', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id="bi-comparison-avg-2020"),
        ],
        style={'padding': 15, 'flex': 2}
    )

def time_series_card():
    """
    return: A Div containing dashboard (time-series).
    """
    return html.Div(
        id="time-series-card",
        children=[
            html.H3("Hang Seng Bank Ltd: Topics over Time"),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-companies-dropdown-time-series', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id='graph-time-series')
        ],
        style={'padding': 15, 'flex': 2}
    )

app = JupyterDash(__name__)
if int(time_series_flag) == 1:
    app.layout = html.Div(
        [description_card(SASB_topic), year_2022_card(), year_2021_card(), year_2020_card(), time_series_card()]
    )
else:
    app.layout = html.Div(
        [description_card(SASB_topic), year_2022_card(), year_2021_card(), year_2020_card()]
    )

@app.callback(
    Output('graph1', 'figure'),
    [Input("regions-dropdown-2022", "value")]
)
def update_figure_region(regions):
    df_new = df_2022[df_2022['region'] == regions]
    value = []
    for j in range(num_topic):
        result = 0
        for i in range(len(df_new[index_].values.tolist())):
            result += df_new[index_].values.tolist()[i][j]
        value.append(result/len(df_new[index_].values.tolist()))
    df = pd.DataFrame({"Topics":index_, "Value": value})
    layout = go.Layout(title="disclosure word counts Ranking per Region",
                  xaxis=dict(title="Topics"),
                  yaxis=dict(title="disclosure word counts"))
    data = [go.Bar(
        x=df.sort_values("Value",ascending=False)["Topics"].values.tolist(),
        y=df.sort_values("Value",ascending=False)["Value"].values.tolist(), marker_color="green")]
    return go.Figure(data=data, layout=layout)

@app.callback(
    Output('graph2', 'figure'),
    [Input("topics-regions-dropdown-2022", "value")]
)
def update_figure_topic_region(topics_regions):
    df_new = df_2022[['region', topics_regions]]
    value = []
    
    for item in df_2022['region'].unique().tolist():
        result = 0
        num = 0 
        for i in range(len(df_new)):
            if df_new['region'][i] == item:
                result += df_new[topics_regions][i]
                num += 1
            else:
                continue
        value.append(result/num)
    df = pd.DataFrame({'region': df_2022['region'].unique().tolist(), topics_regions: value})
    layout = go.Layout(title="disclosure word counts Comparison by Region",
                  xaxis=dict(title="Regions"),
                  yaxis=dict(title="disclosure word counts"))
    data = [go.Bar(
        x=df['region'],
        y=df[topics_regions])]
    return go.Figure(data=data, layout=layout)

@app.callback(
    Output('graph3', 'figure'),
    [Input("topics-companies-dropdown-2022", "value")]
)
def update_figure_topic_company(topics_companies):
    df_new = df_2022[['company_name', topics_companies]]
    layout = go.Layout(title="disclosure word counts Comparison by Company",
                  xaxis=dict(title="Companies"),
                  yaxis=dict(title="disclosure word counts"))
    data = [go.Bar(
        x=df_new['company_name'],
        y=df_new[topics_companies])]
    return go.Figure(data=data, layout=layout)

@app.callback(
    Output('graph4', 'figure'),
    [Input("regions-dropdown-2021", "value")]
)
def update_figure_region(regions):
    df_new = df_2021[df_2021['region'] == regions]
    value = []
    for j in range(num_topic):
        result = 0
        for i in range(len(df_new[index_].values.tolist())):
            result += df_new[index_].values.tolist()[i][j]
        value.append(result/len(df_new[index_].values.tolist()))
    df = pd.DataFrame({"Topics":index_, "Value": value})
    layout = go.Layout(title="disclosure word counts Ranking per Region",
                  xaxis=dict(title="Topics"),
                  yaxis=dict(title="disclosure word counts"))
    data = [go.Bar(
        x=df.sort_values("Value",ascending=False)["Topics"].values.tolist(),
        y=df.sort_values("Value",ascending=False)["Value"].values.tolist(), marker_color="green")]
    return go.Figure(data=data, layout=layout)


@app.callback(
    Output('graph5', 'figure'),
    [Input("topics-regions-dropdown-2021", "value")]
)
def update_figure_topic_region(topics_regions):
    df_new = df_2021[['region', topics_regions]]
    value = []
    
    for item in df_2021['region'].unique().tolist():
        result = 0
        num = 0 
        for i in range(len(df_new)):
            if df_new['region'][i] == item:
                result += df_new[topics_regions][i]
                num += 1
            else:
                continue
        value.append(result/num)
    df = pd.DataFrame({'region': df_2021['region'].unique().tolist(), topics_regions: value})
    layout = go.Layout(title="disclosure word counts Comparison by Region",
                  xaxis=dict(title="Regions"),
                  yaxis=dict(title="disclosure word counts"))
    data = [go.Bar(
        x=df['region'],
        y=df[topics_regions])]
    return go.Figure(data=data, layout=layout)

@app.callback(
    Output('graph6', 'figure'),
    [Input("topics-companies-dropdown-2021", "value")]
)
def update_figure_topic_company(topics_companies):
    df_new = df_2021[['company_name', topics_companies]]
    layout = go.Layout(title="disclosure word counts Comparison by Company",
                  xaxis=dict(title="Companies"),
                  yaxis=dict(title="disclosure word counts"))
    data = [go.Bar(
        x=df_new['company_name'],
        y=df_new[topics_companies])]
    return go.Figure(data=data, layout=layout)

@app.callback(
    Output('graph7', 'figure'),
    [Input("regions-dropdown-2020", "value")]
)
def update_figure_region(regions):
    df_new = df_2020[df_2020['region'] == regions]
    value = []
    for j in range(num_topic):
        result = 0
        for i in range(len(df_new[index_].values.tolist())):
            result += df_new[index_].values.tolist()[i][j]
        value.append(result/len(df_new[index_].values.tolist()))
    df = pd.DataFrame({"Topics":index_, "Value": value})
    layout = go.Layout(title="disclosure word counts Ranking per Region",
                  xaxis=dict(title="Topics"),
                  yaxis=dict(title="disclosure word counts"))
    data = [go.Bar(
        x=df.sort_values("Value",ascending=False)["Topics"].values.tolist(),
        y=df.sort_values("Value",ascending=False)["Value"].values.tolist(), marker_color="green")]
    return go.Figure(data=data, layout=layout)


@app.callback(
    Output('graph8', 'figure'),
    [Input("topics-regions-dropdown-2020", "value")]
)
def update_figure_topic_region(topics_regions):
    df_new = df_2020[['region', topics_regions]]
    value = []
    
    for item in df_2020['region'].unique().tolist():
        result = 0
        num = 0 
        for i in range(len(df_new)):
            if df_new['region'][i] == item:
                result += df_new[topics_regions][i]
                num += 1
            else:
                continue
        value.append(result/num)
    df = pd.DataFrame({'region': df_2020['region'].unique().tolist(), topics_regions: value})
    layout = go.Layout(title="disclosure word counts Comparison by Region",
                  xaxis=dict(title="Regions"),
                  yaxis=dict(title="disclosure word counts"))
    data = [go.Bar(
        x=df['region'],
        y=df[topics_regions])]
    return go.Figure(data=data, layout=layout)

@app.callback(
    Output('graph9', 'figure'),
    [Input("topics-companies-dropdown-2020", "value")]
)
def update_figure_topic_company(topics_companies):
    df_new = df_2020[['company_name', topics_companies]]
    layout = go.Layout(title="disclosure word counts Comparison by Company",
                  xaxis=dict(title="Companies"),
                  yaxis=dict(title="disclosure word counts"))
    data = [go.Bar(
        x=df_new['company_name'],
        y=df_new[topics_companies])]
    return go.Figure(data=data, layout=layout)

@app.callback(
    Output('bi-comparison-2022', 'figure'),
    [Input("companies-dropdown-2022-1", "value"), Input("companies-dropdown-2022-2", "value")]
)
def update_bi_comparison_2022(comp_first, comp_second):
    comp_list = [comp_first, comp_second]
    df_new = df_2022.loc[comp_list]
    company_1 = df_new['company_name'][comp_first]
    company_2 = df_new['company_name'][comp_second]
    company = [company_1 for i in range(num_topic)] + [company_2 for i in range(num_topic)]
    value = df_new[index_].values.tolist()[0] + df_new[index_].values.tolist()[1]
    df = pd.DataFrame({"Topics":index_+index_, "Company": company, "Value": value})
    temp_df = df[df.Company.isin([company_1, company_2])]
    temp_df.loc[temp_df.Company == company_2, "Value"] = -temp_df[
    temp_df.Company == company_2].Value.values
    fig = px.bar(temp_df, title='Comparision: ' + company_1 + ' | ' + company_2, x="Topics", y="Value"
             , color="Company", template='plotly_white', color_discrete_sequence=px.colors.qualitative.Bold,
            labels={'Company': 'Company', 'Topics': 'Topics'})
    fig.update_layout(legend_orientation="h")
    fig.update_layout(legend=dict(x=0.1, y=1.1))
    fig.update_yaxes(title='', showticklabels=False)
    return fig

@app.callback(
    Output('bi-comparison-2021', 'figure'),
    [Input("companies-dropdown-2021-1", "value"), Input("companies-dropdown-2021-2", "value")]
)
def update_bi_comparison_2021(comp_first, comp_second):
    comp_list = [comp_first, comp_second]
    df_new = df_2021.loc[comp_list]
    company_1 = df_new['company_name'][comp_first]
    company_2 = df_new['company_name'][comp_second]
    company = [company_1 for i in range(num_topic)] + [company_2 for i in range(num_topic)]
    value = df_new[index_].values.tolist()[0] + df_new[index_].values.tolist()[1]
    df = pd.DataFrame({"Topics":index_+index_, "Company": company, "Value": value})
    temp_df = df[df.Company.isin([company_1, company_2])]
    temp_df.loc[temp_df.Company == company_2, "Value"] = -temp_df[
    temp_df.Company == company_2].Value.values
    fig = px.bar(temp_df, title='Comparision: ' + company_1 + ' | ' + company_2, x="Topics", y="Value"
             , color="Company", template='plotly_white', color_discrete_sequence=px.colors.qualitative.Bold,
            labels={'Company': 'Company', 'Topics': 'Topics'})
    fig.update_layout(legend_orientation="h")
    fig.update_layout(legend=dict(x=0.1, y=1.1))
    fig.update_yaxes(title='', showticklabels=False)
    return fig

@app.callback(
    Output('bi-comparison-2020', 'figure'),
    [Input("companies-dropdown-2020-1", "value"), Input("companies-dropdown-2020-2", "value")]
)
def update_bi_comparison_2020(comp_first, comp_second):
    comp_list = [comp_first, comp_second]
    df_new = df_2020.loc[comp_list]
    company_1 = df_new['company_name'][comp_first]
    company_2 = df_new['company_name'][comp_second]
    company = [company_1 for _ in range(num_topic)] + [company_2 for _ in range(num_topic)]
    value = df_new[index_].values.tolist()[0] + df_new[index_].values.tolist()[1]
    df = pd.DataFrame({"Topics":index_+index_, "Company": company, "Value": value})
    temp_df = df[df.Company.isin([company_1, company_2])]
    temp_df.loc[temp_df.Company == company_2, "Value"] = -temp_df[
    temp_df.Company == company_2].Value.values
    fig = px.bar(temp_df, title='Comparision: ' + company_1 + ' | ' + company_2, x="Topics", y="Value"
             , color="Company", template='plotly_white', color_discrete_sequence=px.colors.qualitative.Bold,
            labels={'Company': 'Company', 'Topics': 'Topics'})
    fig.update_layout(legend_orientation="h")
    fig.update_layout(legend=dict(x=0.1, y=1.1))
    fig.update_yaxes(title='', showticklabels=False)
    return fig

@app.callback(
    Output('graph-time-series', 'figure'),
    [Input("topics-companies-dropdown-time-series", "value")]
)
def update_figure_time_series(topics_company):
    time_list = ['2016', '2017', '2018', '2019', '2020', '2021']
    topic_list = []
    for item in df_topic['chatgpt_Headline_Topic'].unique().tolist():
        if item == -1:
            continue
        else:
            topic_list.append("T" + str(item))
    topic_dict = {}
    for i in range(len(topic_list)):
        list1 = []
        for item in time_list:
            topic = "T" + str(i)
            if item == "2016":
                list1.append(df_2016[df_2016['company_name'] == "Hang Seng Bank Ltd"][topic].values[0])
            elif item == "2017":
                list1.append(df_2017[df_2017['company_name'] == "Hang Seng Bank Ltd"][topic].values[0])
            elif item == "2018":
                list1.append(df_2018[df_2018['company_name'] == "Hang Seng Bank Ltd"][topic].values[0])
            elif item == "2019":
                list1.append(df_2019[df_2019['company_name'] == "Hang Seng Bank Ltd"][topic].values[0])
            elif item == "2020":
                list1.append(df_2020[df_2020['company_name'] == "Hang Seng Bank Ltd"][topic].values[0])
            else:
                list1.append(df_2021[df_2021['company_name'] == "Hang Seng Bank Ltd"][topic].values[0])
        list1 = np.array(list1)
        list1 = list1.tolist()
        topic_dict[topic] = list1
    
    topic_dict['year'] = time_list
    df = pd.DataFrame(topic_dict)
    fig = px.area(df, x="year", y=topics_company)
    return fig

@app.callback(
    Output('bi-comparison-avg-2022', 'figure'),
    [Input("companies-dropdown-2022-3", "value")]
)
def update_bi_comparison_avg_2022(companies):
    df_new = df_2022.loc[[companies]]
    company_1 = df_new['company_name'][companies]
    value = df_new[index_].values.tolist()[0]
    for item in index_:
        value.append(df_2022[[item]].mean().values[0])
    company = [company_1 for i in range(num_topic)] + ["AVG" for i in range(num_topic)]
    df = pd.DataFrame({"Topics":index_+index_, "Company": company, "Value": value})
    temp_df = df[df.Company.isin([company_1, "AVG"])]
    fig = px.bar(temp_df, title='Comparision: ' + company_1 + ' | ' + "AVG", x="Topics", y="Value"
             , color="Company", template='plotly_white', color_discrete_sequence=px.colors.qualitative.Bold,
            labels={'Company': 'Company', 'Topics': 'Topics'}, barmode="overlay")
    fig.update_layout(legend_orientation="h")
    fig.update_layout(legend=dict(x=0.1, y=1.1))
    fig.update_yaxes(title='', showticklabels=False)
    return fig

@app.callback(
    Output('bi-comparison-avg-2021', 'figure'),
    [Input("companies-dropdown-2021-3", "value")]
)
def update_bi_comparison_avg_2021(companies):
    df_new = df_2021.loc[[companies]]
    company_1 = df_new['company_name'][companies]
    value = df_new[index_].values.tolist()[0]
    for item in index_:
        value.append(df_2021[[item]].mean().values[0])
    company = [company_1 for i in range(num_topic)] + ["AVG" for i in range(num_topic)]
    df = pd.DataFrame({"Topics":index_+index_, "Company": company, "Value": value})
    temp_df = df[df.Company.isin([company_1, "AVG"])]
    fig = px.bar(temp_df, title='Comparision: ' + company_1 + ' | ' + "AVG", x="Topics", y="Value"
             , color="Company", template='plotly_white', color_discrete_sequence=px.colors.qualitative.Bold,
            labels={'Company': 'Company', 'Topics': 'Topics'}, barmode="overlay")
    fig.update_layout(legend_orientation="h")
    fig.update_layout(legend=dict(x=0.1, y=1.1))
    fig.update_yaxes(title='', showticklabels=False)
    return fig

@app.callback(
    Output('bi-comparison-avg-2020', 'figure'),
    [Input("companies-dropdown-2020-3", "value")]
)
def update_bi_comparison_avg_2020(companies):
    df_new = df_2020.loc[[companies]]
    company_1 = df_new['company_name'][companies]
    value = df_new[index_].values.tolist()[0]
    for item in index_:
        value.append(df_2020[[item]].mean().values[0])
    company = [company_1 for i in range(num_topic)] + ["AVG" for i in range(num_topic)]
    df = pd.DataFrame({"Topics":index_+index_, "Company": company, "Value": value})
    temp_df = df[df.Company.isin([company_1, "AVG"])]
    fig = px.bar(temp_df, title='Comparision: ' + company_1 + ' | ' + "AVG", x="Topics", y="Value"
             , color="Company", template='plotly_white', color_discrete_sequence=px.colors.qualitative.Bold,
            labels={'Company': 'Company', 'Topics': 'Topics'}, barmode="overlay")
    fig.update_layout(legend_orientation="h")
    fig.update_layout(legend=dict(x=0.1, y=1.1))
    fig.update_yaxes(title='', showticklabels=False)
    return fig
 
if __name__ == '__main__':
    app.run_server()
    
