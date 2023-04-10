from sqlalchemy import Column, Integer, String, ForeignKey, Table
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class Company(Base):
    __tablename__ = "company"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    region = Column(String)
    country = Column(String)
    exchange = Column(String)
    
    reports = relationship("Report", back_populates="company")
    industries = relationship("Industry", secondary="company_industry", back_populates="companies")
    categories = relationship("Category", secondary="category_company", back_populates="companies")

class Report(Base):
    __tablename__ = "report"
    id = Column(Integer, primary_key=True)
    title = Column(String)
    year = Column(Integer)
    company_id = Column(Integer, ForeignKey("company.id"))
    
    company = relationship("Company", back_populates="reports")
    documents = relationship("Document", back_populates="report")

class Industry(Base):
    __tablename__ = "industry"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    
    companies = relationship("Company", secondary="company_industry", back_populates="industries")
    topics = relationship("Topic", secondary="topic_industry", back_populates="industries")
    categories = relationship("Category", back_populates="industry")

class Category(Base):
    __tablename__ = "category"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    industry_id = Column(Integer, ForeignKey("industry.id"))
    
    industry = relationship("Industry", back_populates="categories")
    companies = relationship("Company", back_populates="categories", secondary="category_company")

class Topic(Base):
    __tablename__ = "topic"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    description = Column(String)
    parent_id = Column(Integer, ForeignKey("topic.id"))

    parent = relationship("Topic", remote_side=[id], back_populates="subtopics")
    subtopics = relationship("Topic", back_populates="parent")
    documents = relationship("Document", secondary="document_topic", back_populates="topics")
    industries = relationship("Industry", secondary="topic_industry", back_populates="topics")
    benchmarks = relationship("BenchMark", secondary="benchmark_topic", back_populates="topics")


class Document(Base):
    __tablename__ = "document"
    id = Column(Integer, primary_key=True)
    content = Column(String)
    summary_label = Column(String, default="")
    report_id = Column(Integer, ForeignKey("report.id"))
    original_id = Column(Integer, ForeignKey("document.id"))

    report = relationship("Report", back_populates="documents")
    original = relationship("Document", remote_side=[id], back_populates="summaries")
    summaries = relationship("Document", back_populates="original")
    topics = relationship("Topic", secondary="document_topic", back_populates="documents")

class BenchMark(Base):
    __tablename__ = "benchmark"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    description = Column(String)
    
    topics = relationship("Topic", secondary="benchmark_topic", back_populates="benchmarks")

company_industry = Table("company_industry", Base.metadata,
    Column("id", Integer, primary_key=True),
    Column("company_id", Integer, ForeignKey("company.id")),
    Column("industry_id", Integer, ForeignKey("industry.id"))
)

topic_industry = Table("topic_industry", Base.metadata,
    Column("id", Integer, primary_key=True),
    Column("topic_id", Integer, ForeignKey("topic.id")),
    Column("industry_id", Integer, ForeignKey("industry.id"))
)

document_topic = Table("document_topic", Base.metadata,
    Column("id", Integer, primary_key=True),
    Column("document_id", Integer, ForeignKey("document.id")),
    Column("topic_id", Integer, ForeignKey("topic.id"))
)

benchmark_topic = Table("benchmark_topic", Base.metadata,
    Column("id", Integer, primary_key=True),
    Column("benchmark_id", Integer, ForeignKey("benchmark.id")),
    Column("topic_id", Integer, ForeignKey("topic.id"))
)

category_company = Table("category_company", Base.metadata,
                         Column("id", Integer, primary_key=True),
                         Column("category_id", Integer, ForeignKey("category.id")),
                         Column("company_id", Integer, ForeignKey("company.id")))


REGIONS = [
    "North America",
    "South America",
    "Europe",
    "Asia",
    "Africa",
    "Oceania"
]

EXCHANGES = [
    "NYSE",  # New York Stock Exchange
    "NASDAQ",
    "TSX",  # Toronto Stock Exchange
    "CSE",  # Canadian Securities Exchange
    "LSE",  # London Stock Exchange
    "ENX",  # Euronext
    "FWB",  # Frankfurt Stock Exchange
    "HKEX",  # Hong Kong Stock Exchange
    "TSE",  # Tokyo Stock Exchange
    "SSE",  # Shanghai Stock Exchange
    "SZSE",  # Shenzhen Stock Exchange
    "BSE",  # Bombay Stock Exchange
    "NSE",  # National Stock Exchange of India
    "JSE",  # Johannesburg Stock Exchange
    "DFM",  # Dubai Financial Market
    "ADX",  # Abu Dhabi Securities Exchange
    "B3",   # São Paulo Stock Exchange
    "BMV",  # Mexican Stock Exchange
    "BCBA", # Argentinian Stock Exchange
    "ASX",  # Australian Securities Exchange
    "NZX"   # New Zealand Stock Exchange
]
