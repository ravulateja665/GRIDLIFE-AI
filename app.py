
import streamlit as st
import numpy as np
import pandas as pd
from PIL import Image
from pathlib import Path
import uuid

from database import (
    create_table,
    register_user,
    get_users,
    get_user_by_id,
    get_dashboard_stats,
    update_user
)
from face_detection import detect_faces
from face_matching import recognize_person

# Page configuration
st.set_page_config(
    page_title="LIFEGRID AI | Person Identification",
    page_icon="👤",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------
# APPLICATION CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="LIFEGRID AI | Person Identification",
    page_icon="👤",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Create database
create_table()

# Load custom CSS
css_path = Path("assets/style.css")

if css_path.exists():
    with open(css_path, "r", encoding="utf-8") as css_file:
        st.markdown(
            f"<style>{css_file.read()}</style>",
            unsafe_allow_html=True
        )

# Sidebar
with st.sidebar:
    st.title("🧠 LIFEGRID AI")
    st.caption("Person Identification System")
    st.divider()

    st.markdown("### Navigation")
    st.info("Use the application tabs to access all features.")

    st.divider()
    st.caption("AI-powered face analysis")
    st.caption("Version 1.0")
    
# Main heading
st.title("👤 AI Person Identification System")
st.caption("Smart face detection, profile management and similarity analysis")
st.divider()


# Create three tabs
registration_tab, detection_tab, users_tab, search_tab, dashboard_tab, export_tab, update_tab, recognition_tab = st.tabs(
    [
        "User Registration",
        "Face Detection",
        "Registered Users",
        "Search Profile",
        "Dashboard",
        "Export Data",
        "Update Profile",
        "Face Recognition"
    ]
)
# --------------------------------
# 1. USER REGISTRATION
# --------------------------------

with registration_tab:

    st.header("Register Your Profile")

    st.info("Register using your own photograph and permission.")

    with st.form("registration_form"):

        name = st.text_input("Enter your name")

        city = st.text_input("Enter your city (optional)")

        uploaded_photo = st.file_uploader(
            "Upload your photograph",
            type=["jpg", "jpeg", "png"],
            key="registration_photo"
        )

        consent = st.checkbox(
            "I agree to store my photograph and profile "
            "information for this project."
        )

        submit = st.form_submit_button("Register")

    if submit:

        if not name.strip():
            st.error("Please enter your name.")

        elif uploaded_photo is None:
            st.error("Please upload your photograph.")

        elif not consent:
            st.error("Please provide your permission.")

        else:
            try:
                image = Image.open(uploaded_photo).convert("RGB")

                upload_folder = Path("uploads")
                upload_folder.mkdir(exist_ok=True)

                filename = f"{uuid.uuid4().hex}.jpg"
                photo_path = upload_folder / filename

                image.save(photo_path, format="JPEG")

                register_user(
                    name.strip(),
                    city.strip(),
                    str(photo_path),
                    1
                )

                st.success("Registration successful!")

                st.image(
                    image,
                    caption="Your registered photograph",
                    width=250
                )

                st.write("Name:", name)
                st.write("City:", city or "Not provided")

            except Exception as error:
                st.error(f"Registration failed: {error}")


# --------------------------------
# 2. FACE DETECTION
# --------------------------------

with detection_tab:

    st.header("Face Detection")

    uploaded_file = st.file_uploader(
        "Upload a photograph for face detection",
        type=["jpg", "jpeg", "png"],
        key="detection_upload"
    )

    if uploaded_file is not None:

        image = Image.open(uploaded_file).convert("RGB")
        image_array = np.array(image)

        try:
            result, face_count = detect_faces(image_array)

            st.image(
                result,
                caption="Face Detection Result",
                use_container_width=True
            )

            st.success(f"{face_count} face(s) detected!")

        except Exception as error:
            st.error(f"Detection error: {error}")


# --------------------------------
# 3. REGISTERED USERS
# --------------------------------

with users_tab:

    st.header("Registered Users")

    users = get_users()

    if users:

        st.success(
            f"Total registered users: {len(users)}"
        )

        for user in users:

            user_id, name, city, photo_path, consent = user

            if consent == 1:

                with st.expander(f"User: {name}"):

                    st.write("User ID:", user_id)
                    st.write("Name:", name)
                    st.write("City:", city or "Not provided")

                    if Path(photo_path).exists():

                        st.image(
                            photo_path,
                            caption=name,
                            width=200
                        )

    else:
        st.info("No registered users found.")
        
# --------------------------------
# 4. SEARCH REGISTERED PROFILE
# --------------------------------

with search_tab:

    st.header("Search Registered Profile")

    search_user_id = st.number_input(
        "Enter Registration ID",
        min_value=1,
        step=1,
        key="search_registration_id"
    )

    if st.button("Search Profile"):

        user = get_user_by_id(int(search_user_id))

        if user:
            st.success("Profile found!")

            st.write("Registration ID:", user[0])
            st.write("Name:", user[1])
            st.write("City:", user[2] or "Not provided")

            if Path(user[3]).exists():
                st.image(user[3], width=250)

        else:
            st.warning("Profile not found.")


# --------------------------------
# 5. PROFESSIONAL AI DASHBOARD
# --------------------------------

with dashboard_tab:

    st.header("📊 AI Analytics Dashboard")
    st.caption("Overview of registered profiles and system activity")

    users = get_users()
    total_users, total_cities = get_dashboard_stats()

    # Metric cards
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total Registered Users",
            total_users,
            help="Number of consented registered profiles"
        )

    with col2:
        st.metric(
            "Cities Represented",
            total_cities
        )

    with col3:
        st.metric(
            "System Status",
            "Active"
        )

    st.divider()

    # City analytics
    st.subheader("📍 User Registration by City")

    if users:
        df = pd.DataFrame(
            users,
            columns=["ID", "Name", "City", "Photo Path", "Consent"]
        )

        city_data = (
            df["City"]
            .fillna("")
            .replace("", "Not provided")
            .value_counts()
            .reset_index()
        )

        city_data.columns = ["City", "Users"]

        import plotly.express as px

        fig = px.bar(
            city_data,
            x="City",
            y="Users",
            title="Registered Users by City",
            template="plotly_dark",
            color="Users"
        )

        fig.update_layout(
            paper_bgcolor="#0b1120",
            plot_bgcolor="#0b1120",
            font_color="white"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("👥 Registered Profile Overview")

        st.dataframe(
            df[["ID", "Name", "City"]],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No registered profiles available yet.")

# --------------------------------
# 7. UPDATE PROFILE
# --------------------------------

with update_tab:

    st.subheader("Update Registered Profile")

    update_user_id = st.number_input(
        "Enter Registration ID",
        min_value=1,
        step=1,
        key="update_registration_id"
    )

    if st.button("Load Profile"):

        user = get_user_by_id(int(update_user_id))

        if user:
            st.session_state["edit_user"] = user
            st.success("Profile loaded successfully!")

        else:
            st.error("Profile not found.")

    if "edit_user" in st.session_state:

        user = st.session_state["edit_user"]

        with st.form("update_form"):

            new_name = st.text_input(
                "Name",
                value=user[1]
            )

            new_city = st.text_input(
                "City",
                value=user[2] or ""
            )

            submitted = st.form_submit_button("Save Changes")

            if submitted:

                if new_name.strip():

                    result = update_user(
                        user[0],
                        new_name.strip(),
                        new_city.strip()
                    )

                    if result:
                        st.success("Profile updated successfully!")
                        del st.session_state["edit_user"]

                    else:
                        st.error("Could not update profile.")

                else:
                    st.warning("Name cannot be empty.")
                    
# --------------------------------
# 8. FACE RECOGNITION
# --------------------------------

with recognition_tab:

    st.header("Face Recognition")

    st.info(
        "Upload a photograph with the person's permission "
        "to compare it against consented registered profiles."
    )

    recognition_photo = st.file_uploader(
        "Upload photograph for recognition",
        type=["jpg", "jpeg", "png"],
        key="recognition_upload"
    )

    if recognition_photo is not None:

        if st.button("Recognize Person", key="recognize_button"):

            import tempfile

            with tempfile.NamedTemporaryFile(
                suffix=".jpg",
                delete=False
            ) as temp_file:

                image = Image.open(recognition_photo).convert("RGB")
                image.save(temp_file.name, format="JPEG")
                temp_path = temp_file.name

            try:
                users = get_users()

                matched_user, message = recognize_person(
                    temp_path,
                    users
                )

                if matched_user:
                    st.success("Possible matching profile found!")

                    st.write("Registration ID:", matched_user[0])
                    st.write("Name:", matched_user[1])
                    st.write(
                        "City:",
                        matched_user[2] or "Not provided"
                    )

                    st.warning(
                        "This is an automated similarity result, "
                        "not proof of identity."
                    )

                else:
                    st.warning(message)

            except Exception as error:
                st.error(f"Recognition error: {error}")

            finally:
                Path(temp_path).unlink(missing_ok=True)
