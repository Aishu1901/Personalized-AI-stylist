import openai
import os
import streamlit as st
from PIL import Image
import pytesseract

# openai key
openai.api_key = os.getenv("OPENAI_API_KEY")

# image to text function
def process_image(image):
    return pytesseract.image_to_string(image)

# style profile 
def bot_response(ans, img):
    prompt = f""" 
You are a fashion stylist chatbot. Based on the following user inputs, provide a structured description of their preferences and suggest clarifying questions if needed.

User Input:
-> Name: {ans['name']}
-> Gender: {ans['gender']}
-> Favorite Colors: {', '.join(ans.get('favorite_colors', []))}
-> Least Favorite Colors: {', '.join(ans.get('least_favorite_colors', []))}
-> Preferred Neutral Tones: {', '.join(ans.get('neutral_tones', []))}
-> Body Type: {ans['body_type']}
-> Style Inclination: {', '.join(ans.get('style_inclinations', []))}
-> Image Paths: {', '.join(img)}

Provide a structured description and any follow-up questions.
"""
    response = openai.chat.completions.create(
        model='gpt-4',
        messages=[
            {"role": "system", "content": "You are a helpful fashion stylist assistant."},
            {"role": "user", "content": prompt}
        ],
    )
    return response.choices[0].message.content

# chatbot interaction
def chat_with_bot(user_input):
    response = openai.chat.completions.create(
        model='gpt-4',
        messages=[
            {"role": "system", "content": "You are a helpful fashion stylist assistant."},
            {"role": "user", "content": user_input}
        ],
    )
    return response.choices[0].message.content

#  chat history
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []

# Streamlit UI setup
st.title("Personalized Fashion Stylist Bot")
st.write("Fill out the questionnaire below and upload your outfit photos!")

# User input fields
name = st.text_input("Name")
gender = st.selectbox("Gender", ["Male", "Female", "Non-Binary", "Other"])
favorite_colors = st.text_input("Favorite Colors (comma-separated)")
least_favorite_colors = st.text_input("Least Favorite Colors (comma-separated)")
neutral_tones = st.text_input("Preferred Neutral Tones (comma-separated)")
body_type = st.selectbox("Body Type", ["Rectangle", "Hourglass", "Pear", "Apple", "Other"])
style_inclinations = st.multiselect("Style Inclinations", ["Casual", "Formal", "Minimalist", "Sporty", "Bohemian", "Trendy", "Classic", "Other"])
uploaded_images = st.file_uploader("Upload Outfit Images", type=["png", "jpg", "jpeg"], accept_multiple_files=True)

# generate response when the button is pressed
if st.button("Generate Style Profile"):
    if not name or not favorite_colors:
        st.error("Please fill out all fields!")
    else:
        ans = {
            "name": name,
            "gender": gender,
            "favorite_colors": favorite_colors.split(","),
            "least_favorite_colors": least_favorite_colors.split(","),
            "neutral_tones": neutral_tones.split(","),
            "body_type": body_type,
            "style_inclinations": style_inclinations,
        }

        # Image handling
        image_path = []
        image_text = ""
        if uploaded_images:
            for image_file in uploaded_images:
                img = Image.open(image_file)
                image_path.append(image_file.name)
                image_text += process_image(img)  

        # bots response 
        bot_res = bot_response(ans, image_path)
        image_analysis = ""
        if image_text.strip(): 
            image_analysis = chat_with_bot(f"The following text was extracted from an image: {image_text}. Can you analyze or provide insights?")

        st.success("Style Profile")
        st.markdown(f"**Style profile for {name}:**")
        st.write(bot_res)
        if image_analysis:
            st.markdown("**Image Analysis:**")
            st.write(image_analysis)

# ongoing chat
st.subheader("Chat with the Stylist")
chat_input = st.text_input("Your Message", key='chat+input', placeholder="Ask me anything about fashion.")
chat_container = st.container()

if st.button("Send") or chat_input.strip():
    if chat_input.strip():
        user_message = chat_input.strip()
        bot_message = chat_with_bot(user_message)
        st.session_state["chat_history"].append({"user": user_message, "bot": bot_message})
        st.session_state["chat_input"] = ""

if st.session_state['chat_history']:
    with chat_container:
        st.markdown("Chat History")
        for entry in st.session_state['chat_history']:
            st.markdown(f"you: {entry['user']}")
            st.markdown(f"stylist: {entry['bot']}")
