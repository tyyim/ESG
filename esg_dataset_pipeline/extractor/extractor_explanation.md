### Basic Logic

- Get the information of pdfs using PyMuPDF which returns a Python multi-layered dictionary of dictionaries. The top level are block dictionaries which represent a text paragraph.
- Extract each block which contains text
- Find the most used font as text font
- Find the largest font and size in most page
- Extract the texts ( == text font & == text font size & == text font color & text flags ) and titles ( == largest font & == largest font size )
- Extract subtitles (font size > text size & font size < title size & font != text font & the length of block string is larger than 3)
- Generate csv file

### Main Purpose of Each Function

|  Function   | Purpose  |
|  ---------  | -------  |
| find_text_style  | Find the most used font and its corresponding style of this pdf |
| find_title_font  | Find the largest font and size in pages |
| text_within_page | Extract titles, texts and subtitles |
| data_cleaning    | Data cleansing |
| pdf_to_txt       | Main function of extracting paragraphs |
| save_file & load_dir | Loading files and saving |