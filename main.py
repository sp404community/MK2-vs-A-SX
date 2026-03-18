import deepl
from dotenv import load_dotenv
import json
import os
import re
# import textwrap

load_dotenv()  # reads variables from a .env file and sets them in os.environ

deepl_count = 0
deepl_length = 0


def get_deepl_client():
    """
    Provide singleton DeepL client instance
    """
    if not hasattr(get_deepl_client, "client"):
        auth_key = os.getenv("DEEPL_API_KEY")
        proxy = os.getenv("PROXY")
        get_deepl_client.client = deepl.DeepLClient(auth_key, proxy=proxy)

    return get_deepl_client.client


def deepl_translate(text, source_lang="EN", target_lang="RU"):
    """
    Translate a single piece of text
    """
    global deepl_count
    global deepl_length

    deepl_count += 1
    deepl_length += len(text)

    deepl_client = get_deepl_client()
    result = deepl_client.translate_text(text, source_lang=source_lang, target_lang=target_lang)

    return result.text


def translate_file(
    src_json_filename="src.json", dest_json_filename="ru.json"
):
    """
    Read saved and manually adjusted JSON file,
    translate every entry's last item from English to Russian
    and save resulting array to another JSON file.
    """

    translated = []

    with open(src_json_filename, "r") as fp_json:
        data_en = json.load(fp_json)
        for row in data_en:
            cells = []
            for cell in row:
                if len(cell) == 0:
                    cells.append("")
                    continue
                
                cell_translated = deepl_translate(cell)
                cells.append(cell_translated)
                # entry[0] = deepl_translate(entry[0])
            translated.append(cells)

    with open(dest_json_filename, "w") as fp_out:
        json.dump(translated, fp_out, ensure_ascii=False, indent=2)

    print(f"DeepL calls count: {deepl_count}, sent text length: {deepl_length} bytes")

def make_md(src_json_filename="ru.json"):
    with open(src_json_filename, "r") as fp_json, open('result.md', "w") as fp_md:
        rows = json.load(fp_json)
        for row in rows:
            inner = " | ".join(map(lambda txt: txt.replace("\n", "<br>"), row))
            fp_md.write(f"| {inner} |\n")

def row_to_header_row(cells):
    tds = "".join(map(lambda txt: f"    <th>{txt.replace("\n", "<br>")}</th>\n", cells[1:]))
    
    return f"<tr>\n{tds}</tr>\n"
    
def row_to_2rows(cells):
    if not len(cells) == 3:
        raise ValueError("Not exactly 3 cells")
    cells_br = list(map(lambda txt: txt.replace("\n", "<br>"), cells))
    row1 = f"<tr><th colspan=\"2\"> <br>{cells_br[0]}</th></tr>\n"
    tds = "".join(map(lambda txt: f"    <td>{txt}</td>\n", cells_br[1:]))
    row2 = f"<tr>\n{tds}</tr>\n"
    
    return row1 + row2
    
    
def make_html(src_json_filename="ru-edited.json"):
    with open(src_json_filename, "r") as fp_json, open('result.html', "w") as fp_html:
        rows = json.load(fp_json)
        html = "<table>"
        for i, row in enumerate(rows):
            if i == 0:
                html += "<thead>\n"
                html += row_to_header_row(row)
                html += "</thead>\n<tbody>\n"
            else:
                html += row_to_2rows(row)

        html += "</tbody>\n</table>\n\n"
        fp_html.write(html)

if __name__ == "__main__":
    # translate_file()
    # make_md()
    make_html()
    
    