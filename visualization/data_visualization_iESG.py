#!/usr/bin/env python
# coding: utf-8

import pandas as pd 
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from jupyter_dash import JupyterDash
from dash import html, dcc
from dash.dependencies import Input, Output


# #### Load the dataset

df_company = pd.read_csv("report_records.csv")
df_topic = pd.read_excel("commercial_bank_iESG_manual_topic_reduction.xlsx")

# A dictionary storing the company name
company_dict = {
    "ABU DHABI COMMERCIAL BANK PJSC": "Abu Dhabi Commercial Bank PJSC",
    "AMERANT BANCORP INC": "Amerant Bancorp Inc.",
    "ASSOCIATED BANK NA": "Associated Bank NA",
    "BANCO BOLIVARIANO CA": "Banco Bolivariano CA",
    "BANCO COMERCIAL PORTUGUES SA": "Banco Comercial Portugues SA",
    "BANCO SANTANDER BRASIL SA": "Banco Santander Brasil SA",
    "BANK ARTHA GRAHA INTERNASIONAL TBK PT": "Bank Artha Graha Internasional Tbk PT",
    "BANK CENTRAL ASIA TBK PT": "Bank Central Asia Tbk PT",
    "BANK CIMB NIAGA TBK PT": "Bank CIMB Niaga Tbk PT",
    "BANK HAPOALIM BM": "Bank Hapoalim BM",
    "BANK MANDIRI PERSERO TBK PT": "Bank Mandiri Persero Tbk PT",
    "BANK NEGARA INDONESIA PERSE": "Bank Negara Indonesia Perse",
    "BANK OF CYPRUS HOLDINGS PLC": "Bank of Cyprus Holdings PLC",
    "BANK OF NOVA SCOTIA THE": "Bank of Nova Scotia/The",
    "BANK OZK": "Bank OZK",
    "BANK RAKYAT INDONESIA PERSERO TBK PT": "Bank Rakyat Indonesia Persero Tbk PT",
    "BANK TABUNGAN NEGARA PERSERO TBK PT": "Bank Tabungan Negara Persero Tbk PT",
    "BARCLAYS PLC": "Barclays PLC",
    "BERKSHIRE HILLS BANCORP INC": "Berkshire Hills Bancorp Inc",
    "BMO   BANK OF MONTREAL": "BMO - Bank of Montreal",
    "BOC HONG KONG HOLDINGS LTD": "BOC Hong Kong Holdings Ltd",
    "CANADIAN IMPERIAL BANK OF COMMERCE": "Canadian Imperial Bank of Commerce",
    "CIMB GROUP HOLDINGS BHD": "CIMB Group Holdings Bhd",
    "CITIGROUP INC (CITI)": "Citigroup Inc (Citi)",
    "CITIZENS FINANCIAL GROUP INC": "Citizens Financial Group Inc",
    "COMERICA INC": "Comerica Inc",
    "CREDICORP LTD": "Credicorp Ltd",
    "CTBC FINANCIAL HOLDING CO LTD": "CTBC Financial Holding Co Ltd",
    "DBS GROUP HOLDINGS LTD": "DBS Group Holdings Ltd",
    "ENTIE COMMERCIAL BANK CO LTD": "EnTie Commercial Bank Co Ltd",
    "EQUITABLE BANK": "Equitable Bank",
    "FIFTH THIRD BANCORP": "Fifth Third Bancorp",
    "FIRST FINANCIAL HOLDING CO LTD": "First Financial Holding Co Ltd",
    "FIRST HORIZON NATIONAL CORPORATION": "First Horizon National Corporation",
    "FIRST INTERNET BANCORP": "First Internet Bancorp",
    "FIRST REPUBLIC BANK CA": "First Republic Bank/CA",
    "HANG SENG BANK LTD": "Hang Seng Bank Ltd",
    "INDUSTRIAL BANK OF KOREA": "Industrial Bank of Korea",
    "KBC GROUP NV": "KBC Group NV",
    "KING'S TOWN BANK CO LTD": "King's Town Bank Co Ltd",
    "LAURENTIAN BANK OF CANADA": "Laurentian Bank of Canada",
    "M&T BANK CORP": "M&T Bank Corp",
    "MITSUBISHI UFJ FINANCIAL GROUP INC": "Mitsubishi UFJ Financial Group Inc",
    "NATIONAL BANK OF KUWAIT SAKP": "National Bank of Kuwait SAKP",
    "NATWEST GROUP PLC": "Natwest Group PLC",
    "NIBC HOLDING NV": "NIBC Holding NV",
    "O BANK CO LTD": "O-Bank Co Ltd",
    "OCEANFIRST FINANCIAL CORP": "OceanFirst Financial Corp",
    "OTP BANK NYRT": "OTP Bank Nyrt",
    "OVERSEA CHINESE BANKING CORP LTD": "Oversea-Chinese Banking Corp Ltd",
    "PNC FINANCIAL SERVICES GROUP INC THE": "PNC Financial Services Group Inc/The",
    "RBC ROYAL BANK OF CANADA": "RBC - Royal Bank of Canada",
    "REGIONS FINANCIAL CORP": "Regions Financial Corp",
    "ROYAL BANK OF SCOTLAND GROUP PLC": "Royal Bank of Scotland Group PLC",
    "SANTANDER UK GROUP HOLDINGS PLC": "Santander UK Group Holdings PLC",
    "SIAM COMMERCIAL BANK PCL THE": "Siam Commercial Bank PCL/The",
    "SINOPAC FINANCIAL HOLDINGS CO LTD": "SinoPac Financial Holdings Co Ltd",
    "STANDARD CHARTERED PLC": "Standard Chartered PLC",
    "SUNTRUST BANKS INC": "SunTrust Banks Inc",
    "SVB FINANCIAL GROUP": "SVB Financial Group",
    "SWEDBANK AB": "Swedbank AB",
    "TAISHIN FINANCIAL HOLDING CO LTD": "Taishin Financial Holding Co Ltd",
    "TORONTO DOMINION BANK THE (TD)": "Toronto-Dominion Bank/The (TD)",
    "TRUIST FINANCIAL CORP": "Truist Financial Corp",
    "UMB FINANCIAL CORP": "UMB Financial Corp",
    "UMPQUA HOLDINGS CORP": "Umpqua Holdings Corp",
    "UNITED OVERSEAS BANK LTD": "United Overseas Bank Ltd",
    "US BANCORP": "US Bancorp",
    "WESTPAC BANKING CORP": "Westpac Banking Corp",
    "WELLS FARGO & CO": "Wells Fargo & Co"

}

# A dictionary that stores the region information
region_dict = {"United States": "North America",
               "Canada": "North America",
               "Taiwan": "GC (Greater China)",
               "Indonesia": "ASEAN (Association of Southeast Asian Nations)",
               "Singapore": "ASEAN (Association of Southeast Asian Nations)",
               "Hong Kong": "GC (Greater China)",
               "Britain": "Europe",
               "Uae": "Middle East",
               "Portugal": "Europe",
               "Israel": "Middle East",
               "Cyprus": "Europe",
               "Malaysia": "ASEAN (Association of Southeast Asian Nations)",
               "Belgium": "Europe",
               "Kuwait": "Middle East",
               "Hungary": "Europe",
               "Thailand": "ASEAN (Association of Southeast Asian Nations)",
               "Japan": "Asia",
               "South Korea": "Asia",
               "China": "GC (Greater China)",
               "Brazil": "Latin America",
               "Netherlands": "Europe",
               "Sweden": "Europe",
               "Italy": "Europe",
               "Peru": "Latin America",
               "Spain": "Europe",
               "Ecuador": "Latin America",
               "Argentina": "Latin America",
               "Germany": "Europe",
               "Australia": "Asia"}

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


df_topic.head()


# #### Data Preprocessing
# Containing five years data: 2018, 2019, 2020, 2021 and 2022


from collections import defaultdict
def generate_para_words(year):
    """
    Return new dataframe with company name, country, region and words of each topic
    """
    company_topic_list = []
    if year == 2022:
        topic = df_topic[df_topic['year'] == 2022].groupby('company_name')['chatgpt_Headline_v3.2_Topic']
    elif year == 2021:
        topic = df_topic[df_topic['year'] == 2021].groupby('company_name')['chatgpt_Headline_v3.2_Topic']
    elif year == 2020:
        topic = df_topic[df_topic['year'] == 2020].groupby('company_name')['chatgpt_Headline_v3.2_Topic']
    elif year == 2019:
        topic = df_topic[df_topic['year'] == 2019].groupby('company_name')['chatgpt_Headline_v3.2_Topic']
    else:
        topic = df_topic[df_topic['year'] == 2018].groupby('company_name')['chatgpt_Headline_v3.2_Topic']
    
    for key, value in topic:
        
        topic_para_words_dict = dict.fromkeys(range(33),0)
    
        df_temp = df_topic[df_topic['company_name'] == key]
        df_temp = df_temp[df_temp['year']==year]
        # compute the total words of paragraphs
        for j in range(33):
            result = 0
            for m in range(len(list(df_temp[df_temp['chatgpt_Headline_v3.2_Topic'] == j]['text']))):
                temp_list = list(df_temp[df_temp['chatgpt_Headline_v3.2_Topic'] == j]['text'])
                word_list = temp_list[m].split(" ")
                result += len(word_list)
            topic_para_words_dict[j] = result
            
        company_topic_list.append([key, topic_para_words_dict])
    
    # store in the dataframe
    topic_33_words = []
    for i in range(33):
        topic_33_words.append([])

    company_name = []
    country = []
    region = []
    for j in range(len(company_topic_list)):
        company_name.append(company_topic_list[j][0])
        corresponding_country = df_topic[df_topic['company_name'] == company_topic_list[j][0]]['country'].tolist()[0]
        country.append(corresponding_country)
        region.append(region_dict[corresponding_country])
        for i in range(33):
            topic_33_words[i].append(company_topic_list[j][1][i])

    dict_1 = {"company_name": company_name, "country": country, "region": region,
          "T0": topic_33_words[0], "T1": topic_33_words[1], "T2": topic_33_words[2], "T3": topic_33_words[3], "T4": topic_33_words[4], 
          "T5": topic_33_words[5], "T6": topic_33_words[6], "T7": topic_33_words[7], "T8": topic_33_words[8], "T9": topic_33_words[9],
          "T10": topic_33_words[10], "T11": topic_33_words[11], "T12": topic_33_words[12], "T13": topic_33_words[13], "T14": topic_33_words[14],
          "T15": topic_33_words[15], "T16": topic_33_words[16], "T17": topic_33_words[17], "T18": topic_33_words[18], "T19": topic_33_words[19],
          "T20": topic_33_words[20], "T21": topic_33_words[21], "T22": topic_33_words[22], "T23": topic_33_words[23], "T24": topic_33_words[24],
          "T25": topic_33_words[25], "T26": topic_33_words[26], "T27": topic_33_words[27], "T28": topic_33_words[28], "T29": topic_33_words[29],
          "T30": topic_33_words[30], "T31": topic_33_words[31], "T32": topic_33_words[32]}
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
df_2018.head()


index_ = ['T0', 'T1', 'T2', 'T3', 'T4', 'T5', 'T6',
       'T7', 'T8', 'T9', 'T10', 'T11', 'T12', 'T13', 'T14', 'T15', 'T16',
       'T17', 'T18', 'T19', 'T20', 'T21', 'T22', 'T23', 'T24', 'T25', 'T26', 'T27', 'T28',
       'T29', 'T30', 'T31', 'T32']
def figure_ranking(dataframe):
    index_ = ['T0', 'T1', 'T2', 'T3', 'T4', 'T5', 'T6',
       'T7', 'T8', 'T9', 'T10', 'T11', 'T12', 'T13', 'T14', 'T15', 'T16',
       'T17', 'T18', 'T19', 'T20', 'T21', 'T22', 'T23', 'T24', 'T25', 'T26', 'T27', 'T28',
       'T29', 'T30', 'T31', 'T32']
    value = []
    for j in range(33):
        result = 0
        for i in range(len(dataframe[index_].values.tolist())):
            result += dataframe[index_].values.tolist()[i][j]
        value.append(result/len(dataframe[index_].values.tolist()))
    df = pd.DataFrame({"Topics":index_, "Value": value})
    layout = go.Layout(title="Overall Disclosure Intensity Ranking",
                  xaxis=dict(title="Topics"),
                  yaxis=dict(title="Disclosure Intensity"))
    data = [go.Bar(
        x=df.sort_values("Value",ascending=False)["Topics"].values.tolist(),
        y=df.sort_values("Value",ascending=False)["Value"].values.tolist())]
    return go.Figure(data=data, layout=layout)

# #### Dashboard

def description_card():
    """
    return: A Div containing dashboard title & descriptions.
    """
    return html.Div(
        id="description-card",
        children=[
            html.H2("Dashboard of Statistics", style={
            'textAlign': 'center'}),
            html.H3("Welcome to the Dashboard: Display of disclosure intensity of sub-topics"),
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
                value='Europe', options=[
                    {'label': c, 'value': c}
                    for c in ["ASEAN (Association of Southeast Asian Nations)", 
                         "Europe", "Latin America"]
                ])
            ),
            html.Br(),
            html.B("Topics Details"),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-companies-dropdown-2022-2', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_v3.2_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_v3.2_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id='graph1'),
            dcc.Graph(figure = figure_ranking(df_2022)),
            html.H3("Comparison"),
            html.B(["Topics"]),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-regions-dropdown-2022', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_v3.2_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_v3.2_Topic_Representation'].tolist()[0], 'value': c}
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
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_v3.2_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_v3.2_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id='graph3'),
            html.H3("Comparison of disclosure intensity for two companies"),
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
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_v3.2_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_v3.2_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id="bi-comparison-2022")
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
                value='Europe', options=[
                    {'label': c, 'value': c}
                    for c in ["ASEAN (Association of Southeast Asian Nations)", 
                         "Europe", "GC (Greater China)", "Middle East", "North America"]
                ])
            ),
            html.Br(),
            html.B("Topics Details"),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-companies-dropdown-2021-2', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_v3.2_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_v3.2_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id='graph4'),
            dcc.Graph(figure = figure_ranking(df_2021)),
            html.H3("Comparison"),
            html.B(["Topics"]),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-regions-dropdown-2021', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_v3.2_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_v3.2_Topic_Representation'].tolist()[0], 'value': c}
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
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_v3.2_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_v3.2_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id='graph6'),
            html.H3("Comparison of disclosure intensity for two companies"),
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
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_v3.2_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_v3.2_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id="bi-comparison-2021")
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
                value='Europe', options=[
                    {'label': c, 'value': c}
                    for c in ["ASEAN (Association of Southeast Asian Nations)", 
                         "Europe", "GC (Greater China)", "North America"]
                ])
            ),
            html.Br(),
            html.B("Topics Details"),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-companies-dropdown-2020-2', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_v3.2_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_v3.2_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id='graph7'),
            dcc.Graph(figure = figure_ranking(df_2020)),
            html.H3("Comparison"),
            html.B(["Topics"]),
            html.Br(),
            html.Label([
                dcc.Dropdown(
                    id='topics-regions-dropdown-2020', clearable=False,
                    value='T1', options=[
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_v3.2_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_v3.2_Topic_Representation'].tolist()[0], 'value': c}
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
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_v3.2_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_v3.2_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id='graph9'),
            html.H3("Comparison of disclosure intensity for two companies"),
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
                    {'label': c + ": " + df_topic[df_topic['chatgpt_Headline_v3.2_Topic'] == int(c.replace("T", ""))]['chatgpt_Headline_v3.2_Topic_Representation'].tolist()[0], 'value': c}
                    for c in index_
                ])
            ]),
            dcc.Graph(id="bi-comparison-2020"),
        ],
        style={'padding': 15, 'flex': 2}
    )

app = JupyterDash(__name__)
app.layout = html.Div(
    [description_card(), year_2022_card(), year_2021_card(), year_2020_card()]
)

@app.callback(
    Output('graph1', 'figure'),
    [Input("regions-dropdown-2022", "value")]
)
def update_figure_region(regions):
    index_ = ['T0', 'T1', 'T2', 'T3', 'T4', 'T5', 'T6',
       'T7', 'T8', 'T9', 'T10', 'T11', 'T12', 'T13', 'T14', 'T15', 'T16',
       'T17', 'T18', 'T19', 'T20', 'T21', 'T22', 'T23', 'T24', 'T25', 'T26', 'T27', 'T28',
       'T29', 'T30', 'T31', 'T32']
    df_new = df_2022[df_2022['region'] == regions]
    value = []
    for j in range(33):
        result = 0
        for i in range(len(df_new[index_].values.tolist())):
            result += df_new[index_].values.tolist()[i][j]
        value.append(result/len(df_new[index_].values.tolist()))
    df = pd.DataFrame({"Topics":index_, "Value": value})
    layout = go.Layout(title="Disclosure Intensity Ranking per Region",
                  xaxis=dict(title="Topics"),
                  yaxis=dict(title="Disclosure Intensity"))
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
    layout = go.Layout(title="Disclosure Intensity Comparison by Region",
                  xaxis=dict(title="Regions"),
                  yaxis=dict(title="Disclosure Intensity"))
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
    layout = go.Layout(title="Disclosure Intensity Comparison by Company",
                  xaxis=dict(title="Companies"),
                  yaxis=dict(title="Disclosure Intensity"))
    data = [go.Bar(
        x=df_new['company_name'],
        y=df_new[topics_companies])]
    return go.Figure(data=data, layout=layout)

@app.callback(
    Output('graph4', 'figure'),
    [Input("regions-dropdown-2021", "value")]
)
def update_figure_region(regions):
    index_ = ['T0', 'T1', 'T2', 'T3', 'T4', 'T5', 'T6',
       'T7', 'T8', 'T9', 'T10', 'T11', 'T12', 'T13', 'T14', 'T15', 'T16',
       'T17', 'T18', 'T19', 'T20', 'T21', 'T22', 'T23', 'T24', 'T25', 'T26', 'T27', 'T28',
       'T29', 'T30', 'T31', 'T32']
    df_new = df_2021[df_2021['region'] == regions]
    value = []
    for j in range(33):
        result = 0
        for i in range(len(df_new[index_].values.tolist())):
            result += df_new[index_].values.tolist()[i][j]
        value.append(result/len(df_new[index_].values.tolist()))
    df = pd.DataFrame({"Topics":index_, "Value": value})
    layout = go.Layout(title="Disclosure Intensity Ranking per Region",
                  xaxis=dict(title="Topics"),
                  yaxis=dict(title="Disclosure Intensity"))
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
    layout = go.Layout(title="Disclosure Intensity Comparison by Region",
                  xaxis=dict(title="Regions"),
                  yaxis=dict(title="Disclosure Intensity"))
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
    layout = go.Layout(title="Disclosure Intensity Comparison by Company",
                  xaxis=dict(title="Companies"),
                  yaxis=dict(title="Disclosure Intensity"))
    data = [go.Bar(
        x=df_new['company_name'],
        y=df_new[topics_companies])]
    return go.Figure(data=data, layout=layout)

@app.callback(
    Output('graph7', 'figure'),
    [Input("regions-dropdown-2020", "value")]
)
def update_figure_region(regions):
    index_ = ['T0', 'T1', 'T2', 'T3', 'T4', 'T5', 'T6',
       'T7', 'T8', 'T9', 'T10', 'T11', 'T12', 'T13', 'T14', 'T15', 'T16',
       'T17', 'T18', 'T19', 'T20', 'T21', 'T22', 'T23', 'T24', 'T25', 'T26', 'T27', 'T28',
       'T29', 'T30', 'T31', 'T32']
    df_new = df_2020[df_2020['region'] == regions]
    value = []
    for j in range(33):
        result = 0
        for i in range(len(df_new[index_].values.tolist())):
            result += df_new[index_].values.tolist()[i][j]
        value.append(result/len(df_new[index_].values.tolist()))
    df = pd.DataFrame({"Topics":index_, "Value": value})
    layout = go.Layout(title="Disclosure Intensity Ranking per Region",
                  xaxis=dict(title="Topics"),
                  yaxis=dict(title="Disclosure Intensity"))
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
    layout = go.Layout(title="Disclosure Intensity Comparison by Region",
                  xaxis=dict(title="Regions"),
                  yaxis=dict(title="Disclosure Intensity"))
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
    layout = go.Layout(title="Disclosure Intensity Comparison by Company",
                  xaxis=dict(title="Companies"),
                  yaxis=dict(title="Disclosure Intensity"))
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
    company = [company_1 for i in range(33)] + [company_2 for i in range(33)]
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
    company = [company_1 for i in range(33)] + [company_2 for i in range(33)]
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
    company = [company_1 for i in range(33)] + [company_2 for i in range(33)]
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
    
app.run_server()