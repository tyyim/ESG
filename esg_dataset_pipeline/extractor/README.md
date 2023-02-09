## **Task 2: Text extraction tool to obtain text from reports**

### Dependencies

```
pip install -r requirements.txt
```

### Usage
#### extract_pdf.py
extract words from pdf file and save as csv file(#page, #content) in output folder
```
# Set input file
python extract_pdf.py --file ${FILE_PATH} --output-dir ${OUTPUT_DIR_PATH}
# Set input directory
python extract_pdf.py --dir ${INPUT_DIR_PATH} --output-dir ${OUTPUT_DIR_PATH}
```
#### gen_token.py
generate fixed_size tokens from content and save as csv file (#ticker, #company name, #years, #tokens)
```
# Set extraction result folder as input folder
python extract_pdf.py --dir ${INPUT_DIR_PATH} --output-dir ${OUTPUT_DIR_PATH} --token-size ${TOKEN_SIZE} ex
```
### Example
```
python extract_pdf.py --file 97_HENDERSON-INV_2017.pdf --output-dir output
python extract_pdf.py --dir input --output-dir output
python gen_token.py --dir output --token-size 64
```
