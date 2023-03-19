from sqlalchemy import select
import pandas as pd
import tqdm

from db import Session
from models import *

def read_csv(filename, document_col, company_name_col=None, industry_name_col=None, topic_name_col=None):
    df = pd.read_csv(filename, index_col=0)
    
    if company_name_col:
        with Session() as session:
            for company_name in df[company_name_col].unique():
                company = session.query(Company).filter(Company.name == company_name).first()
                if not company:
                    company = Company(name=company_name)
                    session.add(company)
            
            session.commit()

    if industry_name_col:
        with Session() as session:
            for industry_name in df[industry_name_col].unique():
                industry = session.query(Industry).filter(Industry.name == industry_name).first()
                if not industry:
                    industry = Industry(name=industry_name)
                    session.add(industry)
            
            session.commit()
    
    if topic_name_col:
        with Session() as session:
            for topic_name in df[topic_name_col].unique():
                topic = session.query(Topic).filter(Topic.name == topic_name).first()
                if not topic:
                    topic = Topic(name=topic_name)
                    session.add(topic)
            
            session.commit()
    
    for index, row in df.iterrows():
        document = row[1][document_col]
        company_name = row[1][company_name_col] if company_name_col else None
        industry_name = row[1][industry_name_col] if industry_name_col else None
        topic_name = row[1][topic_name_col] if topic_name_col else None
        
        yield document, company_name, industry_name, topic_name


def benchmark():
    pass