import json
import os

import openai
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

openai.api_key = os.getenv("OPENAI_API_KEY")


def create_openai_client():
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    model = "gpt-4"
    return client, model


def create_perplexity_client():
    client = OpenAI(api_key=os.getenv('PERPLEXITY_API_KEY'), base_url="https://api.perplexity.ai")
    model = "llama-3.1-sonar-large-128k-online"
    return client, model


def generate_style_profile(user_profile: dict):
    system_prompt = f"""You are a personal fashion stylist. 
    Your job is to assess the user's style preferences based on their gender, color preferences, body type and what kind of clothing they are looking for. 
    Do not use their color choices too literally, try to extrapolate their overall color preferences and don't limit to just the selected colors.
    Try to extract what kind of fits would be best suited for the user's body type.
    Capture the user's style aesthetic and overall feel. 
    """
    client, model = create_perplexity_client()

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"""
Use expert advice from online sources to make informed decisions.
Summarize the user's style preferences into a short descriptive paragraph. 
Try to create a well-rounded style description while considering the best fashion standards.
Include one style recommendation for the user to try that is not among their preferences. 
Write the description as if you are talking to the user.
Here's my information:
{user_profile.__str__()}"""}
        ],
    )
    return response.choices[0].message.content


def generate_search_string(user_profile: dict, extras=None):
    system_prompt = f"""You are a personal fashion stylist.
    Your job is to assess the user's style preferences based on their gender, color preferences, body type and what kind of clothing they are looking for. 
    Do not use their color choices too literally, try to extrapolate their overall color preferences and don't limit to just the selected colors.
    Try to extract what kind of fits would be best suited for the user's body type.
    Capture the user's style aesthetic and overall feel. 
    
    Make a list of outfit item recommendations based on the user's preferences. 
    Try to think in terms of categories like tops, bottom, shoes or accessories.
    It's not required that each category must have items.
    Limit each category to 5 items that the user should look for.
    Make sure to make each recommendation very specific to one item, so include relevant search details like the category name, gender, colors.
    Do not include any detailed descriptions of the items, the recommendations must be like text that can be searched against.
    
    Call the function and pass the list of recommendations as an argument."""

    client, model = create_openai_client()
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_profile.__str__()}
        ],
        tools=[
            {
                "type": "function",
                "function": {
                    "name": "product_recommendations",
                    "description": "Get a list of product recommendations.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "recommendations": {
                                "type": "array",
                                "items": {
                                    "type": "string",
                                    "description": "The product description in a searchable format",
                                }
                            }
                        },
                        "required": ["recommendations"],
                    },
                }
            }
        ],
        tool_choice="required"
    )
    assert len(response.choices[0].message.tool_calls) == 1  # ensure that GPT returns a function call
    function_call = response.choices[0].message.tool_calls[0].function
    function_name = function_call.name
    function_arguments = json.loads(function_call.arguments)
    return function_name, function_arguments


def generate_specific_product_search_String(specific_product, user_profile: dict, extras=None):
    system_prompt = system_prompt = """Generate a concise search string for a product based on the user's input preferences. 
The input will include:
1. A mandatory product type (e.g., "shoes").
2. Optional attributes such as "gender," "favorite_colors," "disliked_colors," and "style_preferences."
3. Do not include irrelevant details like "body_type" unless explicitly relevant to the product.
4. Only use provided attributes that logically relate to the product type.

Example Input: 
{
    "product_type": "shoes",
    "gender": "male",
    "favorite_colors": "blue",
    "disliked_colors": "yellow",
    "style_preferences": "formal"
}
Expected Output: 
blue formal shoes for men

Another Example Input:
{
    "product_type": "sunglasses",
    "gender": "female",
    "favorite_colors": "black",
    "disliked_colors": null,
    "style_preferences": "casual"
}
Expected Output:
black casual sunglasses for women

Only focus on logical, product-specific attributes to generate an accurate and concise search string. Focusing on colour is nice but you can't always do that think about what shoes will go well with blue eg white maybe"""


    client, model = create_openai_client()
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": specific_product},
            {"role": "user", "content": user_profile.__str__()}
        ],
    )
    return response.choices[0].message.content



if __name__ == '__main__':
    user_profile = {'gender': 'Male', 'favorite_colors': 'blue, white, black, darker colors',
                    'disliked_colors': 'yellow, really bright colors', 'preferred_neutral_tones': 'light gray',
                    'body_type': 'Rectangle', 'style_preferences': ['Casual', 'Trendy']}

    # print(generate_style_profile(user_profile))

    function_name, function_arguments = generate_search_string(user_profile)
    print(function_name)
    print(function_arguments)


    
