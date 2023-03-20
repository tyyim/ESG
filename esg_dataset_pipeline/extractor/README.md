## **Task 2: Text extraction tool to obtain text from reports**

### Dependencies

```
pip install -r requirements.txt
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
