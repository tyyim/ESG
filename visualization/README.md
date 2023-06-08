## **Visualization**

### Dependencies

```
pip install -r requirements.txt
```

### Usage

#### You need to input three parameters
- filepath: file path for the topics clustering file
- SASB_topic: SASB material topics like business ethics / iESG
- whether_time_series: Plot the time-series diagram or not (0: not plot / 1: plot)

```
python data_visualization_iESG.py --filepath "commercial_bank.HASE.iESG.6Jun.xlsx" --SASB_topic "iESG" --whether_time_series 0
```

```
python data_visualization_iESG.py --filepath "commercial_bank.HASE.iESG.6Jun.xlsx" --SASB_topic "iESG" --whether_time_series 1
```