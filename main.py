import os
import traceback
import streamlit as st
from style_profiler import generate_style_profile, generate_search_string, generate_specific_product_search_String
from recommendation_engine import make_google_search
from image_analysis import get_image_description

APP_FUNCTIONS = {
    "Generate Recommendations": "generate_recommendations",
    "Rate My Fit": "rate_my_fit",
}

if "style_profile" not in st.session_state:
    st.session_state.style_profile = ""

if "user_profile" not in st.session_state:
    st.session_state.user_profile = {
        "gender": None,
        "favorite_colors": None,
        "disliked_colors": None,
        "preferred_neutral_tones": None,
        "body_type": None,
        "style_preferences": None
    }

if "uploaded_image" not in st.session_state:
    st.session_state.uploaded_image = None


def validate_and_trigger_style_profile():
    required_inputs = ["gender", "favorite_colors", "disliked_colors", "preferred_neutral_tones", "body_type",
                       "style_preferences"]

    for required_input in required_inputs:
        if not st.session_state[required_input]:
            st.toast(f"Please enter all fields!")
            st.session_state.style_profile = ""
            return
        else:
            st.session_state.user_profile[required_input] = st.session_state[required_input]

    # user_profile is complete, generate the style profile now
    st.session_state.style_profile = generate_style_profile(st.session_state.user_profile)


def disable_all_app_functions():
    for app_function in APP_FUNCTIONS.values():
        st.session_state[app_function] = False


def trigger_app_functions():
    if st.session_state.app_function is None:
        disable_all_app_functions()
        return

    selected_app_function = APP_FUNCTIONS.get(st.session_state.app_function, "Not implemented")
    if selected_app_function not in APP_FUNCTIONS.values():
        st.toast("This feature is not available.")
        st.session_state.app_function = None
        disable_all_app_functions()
        return

    for app_function in APP_FUNCTIONS.values():
        if app_function == selected_app_function:
            st.session_state[app_function] = True
        else:
            st.session_state[app_function] = False


with st.sidebar:
    with st.form(key="user-profile-form", enter_to_submit=False):
        st.text_input("Name", key="name")
        st.selectbox("Gender", ["Male", "Female", "Non-Binary", "Other"], index=None,
                     placeholder="Select your gender", key="gender")
        st.text_input("Favorite Colors (comma-separated)", key="favorite_colors")
        st.text_input("Least Favorite Colors (comma-separated)", key="disliked_colors")
        st.text_input("Preferred Neutral Tones (comma-separated)", key="preferred_neutral_tones")
        st.selectbox("Body Type", ["Rectangle", "Hourglass", "Pear", "Apple", "Other"], index=None,
                     key="body_type")
        st.multiselect("Style Inclinations",
                       ["Casual", "Formal", "Minimalist", "Sporty", "Bohemian", "Trendy",
                        "Classic", "Other"], key="style_preferences")

        st.form_submit_button(label="Generate Style Profile", on_click=validate_and_trigger_style_profile)

with st.container() as main_container:
    with st.container() as header_container:
        st.title("Welcome to Your AI Stylist!")
        st.write("""Discover your unique style with personalized outfit recommendations tailored just for you.""")
        st.divider()

    with st.container() as app_container:
        if not st.session_state.style_profile:
            st.write("Create your own style profile by filling the form!")
        else:
            st.write("Now that I know your style preferences, I can give you the best recommendations!")
            with st.expander("Your style profile"):
                st.markdown(st.session_state.style_profile)
                st.button("Redo Analysis", on_click=validate_and_trigger_style_profile)

            with st.container():
                st.selectbox("How can I help you today?", key="app_function",
                             options=["Generate Recommendations", "Rate My Fit"],
                             index=None, on_change=trigger_app_functions)

                # Handle Recommendations
                if st.session_state.get("generate_recommendations", False):
                    with st.container() as generate_recommendations_container:
                        try:
                            fn_name, fn_args = generate_search_string(st.session_state.user_profile)
                        except Exception as e:
                            st.error("There was a problem, please try again.")
                            disable_all_app_functions()
                        else:
                            if fn_name == "product_recommendations":
                                st.write("Here are your recommendations:")
                                for recommendation_string in fn_args['recommendations']:
                                    st.write(recommendation_string)
                                    with st.expander("Products"):
                                        search_results = make_google_search(f"{recommendation_string};region:USA;clothing products")
                                        for item in search_results.get('items', []):
                                            st.write(item['link'])
                                
                                # Updated: Specific Product Search
                                with st.container():
                                    st.write("Looking for a specific product?")
                                    specific_product = st.text_input("Type the product name")
                                    if specific_product:
                                        try:
                                            search_string = generate_specific_product_search_String(
                                                specific_product, st.session_state.user_profile
                                            )
                                            #st.write("Generated Search String:", search_string)

                                            # Updated to use the search string correctly
                                            search_results = make_google_search(f"{search_string};region:USA;clothing products")
                                            # Display search results
                                            st.write("Here are recommendations for your specific product:")
                                            if "items" in search_results:
                                                for item in search_results['items'][:5]:  # Limit to top 5 items
                                                    st.markdown(
                                                        f"- **[{item['title']}]({item['link']})**"
                                                    )
                                            else:
                                                st.write("No recommendations found.")
                                        except Exception as e:
                                            st.error(f"Error generating specific product recommendations: {e}")

                # Handle "Rate My Fit"
                if st.session_state.get("rate_my_fit", False):
                    uploaded_file = st.file_uploader("Upload an image of your outfit", type=["jpg", "jpeg", "png"])
                    if uploaded_file:
                        st.session_state.uploaded_image = uploaded_file
                        st.image(uploaded_file, caption="Uploaded Outfit", use_column_width=True)
                        st.write("Analyzing your fit...")
                        try:
                            # Use function to describe the fit
                            description = get_image_description(uploaded_file)
                            st.write("Fit Analysis:")
                            st.write(description)
                        except Exception as e:
                            st.error(f"Error analyzing the image: {e}")
