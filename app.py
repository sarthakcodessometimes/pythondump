import streamlit as st
import pandas as pd
import sqlite3

# ---------------------------
# Page Config
# ---------------------------
st.set_page_config(page_title="Music Streaming Dashboard", layout="wide")

st.title("🎵 Music Streaming Analysis Dashboard")

# ---------------------------
# Database Connection
# ---------------------------
connection = sqlite3.connect("lastfm.db")

# ---------------------------
# Get All Users
# ---------------------------
users_query = "SELECT DISTINCT user_id FROM listening_history"
users_df = pd.read_sql(users_query, connection)

user_list = users_df["user_id"].tolist()

# ---------------------------
# Sidebar - User Selection
# ---------------------------
selected_user = st.sidebar.selectbox("Select User ID", user_list)

# ---------------------------
# Fetch Favorite Tracks
# ---------------------------
query = """
SELECT track_name, artist_name, playcount, url
FROM listening_history
WHERE user_id = ?
ORDER BY playcount DESC
LIMIT 10
"""

df = pd.read_sql(query, connection, params=(selected_user,))

# ---------------------------
# Display Data
# ---------------------------
st.subheader(f"🔥 Top 10 Favorite Tracks of User {selected_user}")

if not df.empty:
    st.data_editor(
        df,
        column_config={
            "url": st.column_config.LinkColumn("Last.fm Link")
        },
        hide_index=True,
    )
else:
    st.warning("No data found for this user.")

connection.close()