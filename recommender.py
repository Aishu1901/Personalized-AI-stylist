import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.environ['PERPLEXITY_API_KEY'], base_url="https://api.perplexity.ai")


def generate_recommendations(search_string):
    system_prompt = f"""You are a personal shopper.
    Respond only in a list of URLS.
"""
    # """You need to search the web for clothing recommendations for the user from top fashion brands.
    #     Return a list of recommendations with their product links."""
    response = client.chat.completions.create(
        model='llama-3.1-sonar-large-128k-online',
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"""Give me at least 5 product recommendations from various brands for: {search_string}\
            Format the recommendations in CSV format. DO NOT include any other text. Make sure to not repeat the same URL.
            Include the product URL as "product_url", price as "price" and product name as "product_name".
            """}
            #DO NOT include pages with multiple products or blog posts.
        ]
    )
    return response.choices[0].message.content


def generate_products_list(style_profile):
    pass


if __name__ == "__main__":
    generate_recommendations("Trendy Blue Shoes")
