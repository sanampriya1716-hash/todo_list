
import streamlit as st
import requests
from datetime import date

# FastAPI URL
API_URL = "https://todo-list-1-k3qh.onrender.com"

# Page Configuration
st.set_page_config(
    page_title="Smart To-Do List",
    page_icon="📝",
    layout="wide"
)

# Main Heading
st.title("📝 Smart To-Do List")
st.write("Manage your daily tasks easily!")

st.divider()


# Function to get all tasks
def get_tasks():

    try:
        response = requests.get(
            f"{API_URL}/tasks/",
            timeout=5
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as e:
        st.error(f"API Error: {e}")
        return None


# Sidebar Navigation
st.sidebar.title("Navigation")

menu = st.sidebar.selectbox(
    "Choose Option",
    ["Dashboard", "Add Task", "View Tasks"]
)


# Fetch tasks
tasks = get_tasks()


# ---------------- DASHBOARD ----------------

if menu == "Dashboard":

    st.header("📊 Dashboard")

    if tasks is not None:

        total = len(tasks)

        completed = sum(
            1 for task in tasks if task["completed"] == 1
        )

        pending = total - completed

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Tasks", total)
        col2.metric("Pending Tasks", pending)
        col3.metric("Completed Tasks", completed)

        st.divider()

        st.subheader("Welcome to Smart To-Do List")

        st.info("Manage your daily tasks here!")


# ---------------- ADD TASK ----------------

elif menu == "Add Task":

    st.header("➕ Add New Task")

    with st.form("task_form"):

        title = st.text_input("Task Title")

        description = st.text_area(
            "Task Description"
        )

        due_date = st.date_input(
            "Due Date",
            value=date.today()
        )

        priority = st.selectbox(
            "Select Priority",
            ["High", "Medium", "Low"]
        )

        submit = st.form_submit_button("Add Task")

        if submit:

            if not title.strip():

                st.error("Please enter task title.")

            else:

                data = {
                    "title": title,
                    "description": description,
                    "due_date": str(due_date),
                    "priority": priority
                }

                try:

                    response = requests.post(
                        f"{API_URL}/tasks/",
                        json=data,
                        timeout=5
                    )

                    response.raise_for_status()

                    st.success("Task Added Successfully!")

                    st.rerun()

                except requests.RequestException as e:

                    st.error(f"Error: {e}")


# ---------------- VIEW TASKS ----------------

elif menu == "View Tasks":

    st.header("📋 My Tasks")

    if tasks is not None:

        if len(tasks) == 0:

            st.info("No tasks available. Add your first task!")

        for task in tasks:

            with st.container(border=True):

                st.subheader(task["title"])

                st.write(
                    "Description:",
                    task["description"]
                )

                st.write(
                    "Due Date:",
                    task["due_date"]
                )

                st.write(
                    "Priority:",
                    task["priority"]
                )

                status = (
                    "Completed"
                    if task["completed"] == 1
                    else "Pending"
                )

                st.write("Status:", status)

                col1, col2 = st.columns(2)

                # Update Task
                with col1:

                    if st.button(
                        "Mark Completed / Pending",
                        key=f"update_{task['id']}"
                    ):

                        update_data = {
                            "title": task["title"],
                            "description": task["description"],
                            "due_date": task["due_date"],
                            "priority": task["priority"],
                            "completed": not bool(task["completed"])
                        }

                        try:

                            response = requests.put(
                                f"{API_URL}/tasks/{task['id']}",
                                json=update_data,
                                timeout=5
                            )

                            response.raise_for_status()

                            st.success("Task Updated!")

                            st.rerun()

                        except requests.RequestException as e:

                            st.error(f"Update Error: {e}")

                # Delete Task
                with col2:

                    if st.button(
                        "Delete Task",
                        key=f"delete_{task['id']}"
                    ):

                        try:

                            response = requests.delete(
                                f"{API_URL}/tasks/{task['id']}",
                                timeout=5
                            )

                            response.raise_for_status()

                            st.success("Task Deleted!")

                            st.rerun()

                        except requests.RequestException as e:

                            st.error(f"Delete Error: {e}")
