## **Task 2: Text extraction tool to obtain text from reports**

### Dependencies

```
pip install -r requirements.txt
```

### Usage
#### extract_pdf.py
```
# Set input file
python extract_pdf.py --file ${FILE_PATH} --output-dir ${OUTPUT_DIR_PATH}
# Set input directory
python extract_pdf.py --dir ${INPUT_DIR_PATH} --output-dir ${OUTPUT_DIR_PATH}
```
#### gen_token.py
```
# Set input file
python extract_pdf.py --file ${FILE_PATH} --output-dir ${OUTPUT_DIR_PATH} --token-size ${TOKEN_SIZE}
# Set input directory
python extract_pdf.py --dir ${INPUT_DIR_PATH} --output-dir ${OUTPUT_DIR_PATH} --token-size ${TOKEN_SIZE} ex
```
### Example
```
python extract_pdf.py --file 97_HENDERSON-INV_2017.pdf --output-dir output
python extract_pdf.py --dir input --output-dir output
python gen_token.py --dir output --output-dir tokens --token-size 64
```
