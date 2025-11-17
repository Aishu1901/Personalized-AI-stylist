import os
import json
from urllib.parse import urlencode

from dotenv import load_dotenv
from urllib3 import request

load_dotenv()

API_URL = f"https://www.googleapis.com/customsearch/v1"


def make_google_search(query):
    url_params = urlencode({
        "key": os.environ['GOOGLE_SEARCH_API_KEY'],
        "cx": os.environ['GOOGLE_SEARCH_CX'],
        "q": query,
        "num": 5})
    response = request("GET", f"{API_URL}?{url_params}")
    if response.status != 200:
        raise Exception("Failed google search.")

    return response.json()


if __name__ == "__main__":
    print(json.dumps(make_google_search("male light grey casual chinos;clothing products; products"), indent=4))
