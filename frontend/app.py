import html
import os

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")

st.set_page_config(page_title="Student Management System", page_icon="🎓", layout="centered")

st.markdown(
    """
    <style>
    .block-container {padding-top: 3rem; max-width: 820px;}
    .hero {
        background: linear-gradient(135deg, #4f46e5, #7c3aed);
        color: #fff; border-radius: 16px; padding: 24px 28px;
        display: flex; align-items: center; gap: 18px; margin-bottom: 8px;
    }
    .avatar {
        width: 58px; height: 58px; flex: none; border-radius: 50%;
        background: rgba(255,255,255,.2); display: flex;
        align-items: center; justify-content: center;
        font-size: 26px; font-weight: 700;
    }
    .hero-name {font-size: 24px; font-weight: 700; overflow-wrap: anywhere;}
    .hero-sub {opacity: .85; font-size: 14px; overflow-wrap: anywhere;}
    button[kind="primary"], button[kind="primaryFormSubmit"] {
        background: #4f46e5; border-color: #4f46e5; color: #fff;
    }
    button[kind="primary"]:hover, button[kind="primaryFormSubmit"]:hover {
        background: #4338ca; border-color: #4338ca; color: #fff;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def auth_headers():
    return {"Authorization": f"Bearer {st.session_state.token}"}


def error_detail(response, default):
    try:
        return response.json().get("detail", default)
    except ValueError:
        return default


def logout():
    st.session_state.clear()

@st.dialog("Edit Details")
def edit_details_dialog():
    with st.form("edit_details_form", border=False):
        name = st.text_input("Name", value=st.session_state.user_name or "")
        standard = st.number_input(
            "Standard",
            min_value=1,
            max_value=12,
            value=int(st.session_state.user_standard or 1),
        )
        submitted = st.form_submit_button("Save", type="primary", use_container_width=True)

    if not submitted:
        return

    name = name.strip()
    if not name:
        st.error("Name is required")
    else:
        current = {
            "name": st.session_state.user_name,
            "standard": st.session_state.user_standard,
        }
        edited = {"name": name, "standard": standard}
        changes = {k: v for k, v in edited.items() if v != current[k]}

        if not changes:
            st.info("Nothing to update.")
            return

        response = requests.patch(
            f"{API_URL}/students/update/{st.session_state.student_id}",
            json=changes,
            headers=auth_headers(),
        )
        if response.status_code == 200:
            # Drop the cached profile so it is re-read from the database
            for key in ("user_name", "user_standard"):
                del st.session_state[key]
            st.session_state.flash = "Details updated"
            st.rerun()
        else:
            st.error(error_detail(response, "Failed to update details"))

@st.dialog("Add Subject")
def add_subject_dialog():
    response = requests.get(f"{API_URL}/subjects", headers=auth_headers())

    if response.status_code != 200:
        st.error("Failed to fetch available subjects.")
        return

    # IDs of subjects already assigned to the student
    existing_subject_ids = {s["subject_id"] for s in st.session_state.subjects_df}

    # Name -> ID, skipping already assigned subjects
    subject_options = {
        s["name"]: s["id"]
        for s in response.json()
        if s["id"] not in existing_subject_ids
    }

    if not subject_options:
        st.info("No additional subjects available.")
        return

    with st.form("add_subject_form", border=False):
        selected_subject = st.selectbox("Select Subject", options=list(subject_options))
        submitted = st.form_submit_button("Add Subject", type="primary", use_container_width=True)

        if submitted:
            subject_id = subject_options[selected_subject]
            response = requests.post(
                f"{API_URL}/subjects",
                json={"student_id": st.session_state.student_id, "subject_id": subject_id},
                headers=auth_headers(),
            )
            if response.status_code == 200:
                st.session_state.subjects_df.append({
                    "mapping_id": response.json().get("mapping_id"),
                    "subject_id": subject_id,
                    "subject_name": selected_subject,
                })
                st.session_state.flash = f"{selected_subject} added"
                st.rerun()
            else:
                st.error(error_detail(response, "Failed to add subject"))
@st.dialog("Delete Student")
def delete_student_dialog(student):
    st.text(f"Delete {student['student_name']} ({student['student_email']})?")
    st.caption("This cannot be undone.")

    if st.button("Yes, delete", type="primary", use_container_width=True):
        # Change this path to match your backend
        response = requests.delete(
            f"{API_URL}/students/{student['student_id']}", headers=auth_headers()
        )
        if response.status_code in (200, 204):
            st.session_state.flash = f"{student['student_name']} deleted"
            st.rerun()
        else:
            st.error(error_detail(response, "Failed to delete student"))

def show_details():
    if any(k not in st.session_state for k in ("user_name", "user_email", "user_standard")):
        response = requests.get(
            f"{API_URL}/students/{st.session_state.student_id}", headers=auth_headers()
        )

        if response.status_code != 200:
            st.error(error_detail(response, "Failed to fetch student details"))
            st.button("Log out", on_click=logout)
            return

        data = response.json()
        st.session_state.user_name = data.get("student_name")
        st.session_state.user_email = data.get("student_email")
        st.session_state.user_standard = data.get("student_standard")
        st.session_state.subjects_df = data.get("subjects", [])

    if "flash" in st.session_state:
        st.toast(st.session_state.pop("flash"), icon="✅")

    title_col, edit_col, logout_col = st.columns([5, 0.7, 1.3], vertical_alignment="center")
    title_col.subheader("🎓 Student Dashboard")
    if edit_col.button(
        "", icon=":material/visibility:", help="Edit details", use_container_width=True
    ):
        edit_details_dialog()
    logout_col.button(
        "Log out", icon=":material/logout:", on_click=logout, use_container_width=True
    )

    name = str(st.session_state.user_name or "Student")
    st.markdown(
        f"""
        <div class="hero">
            <div class="avatar">{html.escape(name[:1].upper())}</div>
            <div>
                <div class="hero-name">{html.escape(name)}</div>
                <div class="hero-sub">{html.escape(str(st.session_state.user_email))}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    subjects = st.session_state.subjects_df

    col1, col2 = st.columns(2)
    col1.metric("Standard", st.session_state.user_standard, border=True)
    col2.metric("Enrolled subjects", len(subjects), border=True)

    head_col, add_col = st.columns([3, 1], vertical_alignment="bottom")
    head_col.subheader("My Subjects")
    if add_col.button("Add Subject", icon=":material/add:", type="primary", use_container_width=True):
        add_subject_dialog()

    if not subjects:
        st.info("You haven't enrolled in any subjects yet.", icon="📚")
        return

    for subject in subjects:
        with st.container(border=True):
            name_col, delete_col = st.columns([5, 1], vertical_alignment="center")
            name_col.markdown(f"📘 &nbsp; **{subject['subject_name']}**")

            if delete_col.button(
                "",
                icon=":material/delete:",
                key=f"delete_{subject['mapping_id']}",
                help=f"Remove {subject['subject_name']}",
                use_container_width=True,
            ):
                response = requests.delete(
                    f"{API_URL}/subjects/{subject['mapping_id']}", headers=auth_headers()
                )

                if response.status_code == 200:
                    st.session_state.subjects_df = [
                        s for s in subjects if s["mapping_id"] != subject["mapping_id"]
                    ]
                    st.session_state.flash = f"{subject['subject_name']} removed"
                    st.rerun()
                else:
                    st.error(error_detail(response, "Failed to remove subject"))

@st.dialog("Add Subject")
def create_subject_dialog(subjects):
    with st.form("create_subject_form", border=False):
        name = st.text_input("Subject name")
        submitted = st.form_submit_button("Add Subject", type="primary", use_container_width=True)

    if not submitted:
        return

    name = name.strip()
    if not name:
        st.error("Subject name is required")
    elif any(s["name"].lower() == name.lower() for s in subjects):
        st.error("This subject already exists")
    else:
        response = requests.post(
            f"{API_URL}/add-subjects",
            json={"name": name},
            headers=auth_headers(),
        )
        if response.status_code in (200, 201):
            st.session_state.flash = f"{name} added"
            st.rerun()
        else:
            st.error(error_detail(response, "Failed to add subject"))

def show_admin_dashboard():
    title_col, logout_col = st.columns([4, 1], vertical_alignment="center")
    title_col.subheader("🛠️ Admin Dashboard")
    logout_col.button(
        "Log out", icon=":material/logout:", on_click=logout, use_container_width=True
    )

    if "flash" in st.session_state:
        st.toast(st.session_state.pop("flash"), icon="✅")

    # Change this path to match your backend
    response = requests.get(f"{API_URL}/students", headers=auth_headers())
    if response.status_code != 200:
        st.error(error_detail(response, "Failed to fetch students"))
        return

    # Accepts a plain list or {"data": [...]}
    students = response.json()
    if isinstance(students, dict):
        students = students.get("data", [])

    subjects_response = requests.get(f"{API_URL}/subjects", headers=auth_headers())
    subjects_loaded = subjects_response.status_code == 200
    subjects = subjects_response.json() if subjects_loaded else []
    total_subjects = len(subjects) if subjects_loaded else "N/A"

    col1, col2 = st.columns(2)
    col1.metric("Total students", len(students), border=True)
    col2.metric("Total subjects", total_subjects, border=True)

    students_tab, subjects_tab = st.tabs(["Students", "Subjects"])

    with students_tab:
        show_students_tab(students)

    with subjects_tab:
        show_subjects_tab(subjects, subjects_loaded)


def show_subjects_tab(subjects, subjects_loaded):
    head_col, add_col = st.columns([3, 1], vertical_alignment="bottom")
    head_col.subheader("Subjects")
    if add_col.button(
        "Add Subject",
        icon=":material/add:",
        type="primary",
        use_container_width=True,
        disabled=not subjects_loaded,
    ):
        create_subject_dialog(subjects)

    if not subjects_loaded:
        st.error("Failed to fetch subjects.")
    elif not subjects:
        st.info("No subjects yet.")

    for subject in subjects:
        with st.container(border=True):
            st.markdown(f"📘 &nbsp; **{subject['name']}**")


def show_students_tab(students):
    if not students:
        st.info("No students found.")
        return

    widths = [2, 3, 1.2, 3, 0.8]
    for column, title in zip(st.columns(widths), ["Name", "Email", "Standard", "Subjects", ""]):
        column.caption(title)

    for student in students:
        with st.container(border=True):
            name_col, email_col, standard_col, subjects_col, delete_col = st.columns(
                widths, vertical_alignment="center"
            )
            name_col.markdown(f"**{student['student_name']}**")
            email_col.write(student["student_email"])
            standard_col.write(str(student["student_standard"]))
            subjects_col.write(
                ", ".join(s["subject_name"] for s in student["subjects"]) or "None"
            )
            if delete_col.button(
                "",
                icon=":material/delete:",
                key=f"delete_student_{student['student_id']}",
                help=f"Delete {student['student_name']}",
            ):
                delete_student_dialog(student)


def show_auth():
    st.markdown(
        """
        <div class="hero">
            <div class="avatar">🎓</div>
            <div>
                <div class="hero-name">Student Management System</div>
                <div class="hero-sub">Sign in to view your profile and subjects</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    login_tab, register_tab = st.tabs(["Login", "Register"])

    with login_tab:
        # A form lets the user press Enter to log in
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", type="primary", use_container_width=True)

        if submitted:
            response = requests.post(
                f"{API_URL}/auth/login", json={"email": email, "password": password}
            )
            if response.status_code == 200:
                st.session_state.token = response.json().get("access_token")
                st.session_state.student_id = response.json().get("student_id")
                st.session_state.admin = response.json().get("user_role") == "admin"
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error(error_detail(response, "Login failed"))

    with register_tab:
        with st.form("register_form"):
            name = st.text_input("Student Name *")
            email = st.text_input("Email *", key="reg_email")
            col1, col2 = st.columns(2)
            password = col1.text_input("Password *", type="password", key="reg_password")
            confirm_password = col2.text_input(
                "Confirm Password *", type="password", key="confirm_password"
            )
            standard = st.number_input("Standard *", min_value=1, max_value=12)
            submitted = st.form_submit_button("Register", type="primary", use_container_width=True)

        if submitted:
            if not all([name, email, password, confirm_password]):
                st.error("Please fill the required fields")
            elif len(password) < 8:
                st.error("Password must be at least 8 characters long")
            elif password != confirm_password:
                st.error("Passwords do not match")
            elif email.count("@") != 1 or "." not in email.split("@")[1]:
                st.error("Invalid email format")
            else:
                response = requests.post(f"{API_URL}/auth/register", json={
                    "name": name,
                    "email": email,
                    "password": password,
                    "standard": standard,
                })
                if response.status_code == 200:
                    st.success("Registration successful! You can log in now.")
                else:
                    st.error(error_detail(response, "Registration failed"))


if st.session_state.get("logged_in"):
    if (st.session_state.get("admin")):
        show_admin_dashboard()
    else:
        show_details()
else:
    show_auth()