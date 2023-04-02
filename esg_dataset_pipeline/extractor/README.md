## **Task 2: Text extraction tool to obtain text from reports**

### Dependencies

```
pip install -r requirements.txt
```

Download en_core_web_sm 3.2.0 on this link: https://newreleases.io/project/github/explosion/spacy-models/release/en_core_web_sm-3.2.0. 

```
pip install file path/en_core_web_sm-3.2.0.tar.gz
```

### Usage
#### new_extractor.py
Extract words and complete segmentation and tagging according to paragraphing in pdf files. Input: pdf files; Output: text and metadata of paragraph
```
python new_extractor.py --dir ${INPUT_DIR_PATH}
 ```

### Example
```
python new_extractor.py --dir input
```
