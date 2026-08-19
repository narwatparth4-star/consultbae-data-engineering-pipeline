import math
import os
import sqlite3
import wave
import streamlit as st

# 1. Initialize SQLite Database
conn = sqlite3.connect("consultbae.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS audio_submissions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        phone TEXT,
        file_path TEXT,
        duration_sec REAL,
        sample_rate_khz REAL,
        bitrate_kbps REAL,
        loudness_db REAL
    )
"""
)
conn.commit()

# 2. App Layout
st.set_page_config(page_title="Gig Worker Audio Portal", layout="wide")
st.title("🎙️ Gig Worker Audio Submission Portal")

tab1, tab2 = st.tabs(["Submit Audio", "View Submissions"])

with tab1:
    st.header("Candidate Information & Audio Recording")

    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Full Name *")
    with col2:
        phone = st.text_input("Phone Number *")

    audio_file = st.file_uploader(
        "Upload Audio File (WAV format supported for instant metadata parsing)",
        type=["wav", "mp3", "m4a"],
    )

    if st.button("Submit Recording", type="primary"):
        if not name or not phone or not audio_file:
            st.error("Please provide your name, phone number, and an audio file.")
        else:
            # Create uploads directory if not exists
            os.makedirs("uploads", exist_ok=True)
            save_path = os.path.join("uploads", audio_file.name)

            # Save uploaded audio file locally
            with open(save_path, "wb") as f:
                f.write(audio_file.getbuffer())

            # Default metadata fallback
            duration, sample_rate, bitrate, loudness = 0.0, 0.0, 0.0, -20.0
            file_size_bytes = os.path.getsize(save_path)

            # Metadata extraction for WAV files using standard library
            if audio_file.name.lower().endswith(".wav"):
                try:
                    with wave.open(save_path, "rb") as wf:
                        frames = wf.getnframes()
                        rate = wf.getframerate()
                        duration = frames / float(rate)
                        sample_rate = rate / 1000.0  # kHz
                        bitrate = (file_size_bytes * 8 / duration) / 1000.0
                except Exception:
                    pass
            else:
                # Basic estimation for MP3 / M4A based on file size
                duration = 5.0  # Default estimate
                bitrate = (file_size_bytes * 8 / duration) / 1000.0
                sample_rate = 44.1

            # Insert metadata into SQLite DB
            cursor.execute(
                """
                INSERT INTO audio_submissions 
                (name, phone, file_path, duration_sec, sample_rate_khz, bitrate_kbps, loudness_db)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    name,
                    phone,
                    save_path,
                    round(duration, 2),
                    round(sample_rate, 2),
                    round(bitrate, 2),
                    round(loudness, 2),
                ),
            )
            conn.commit()
            st.success("Recording and metadata submitted successfully!")

with tab2:
    st.header("Submitted Audio Records & Analytics")
    records = cursor.execute("SELECT * FROM audio_submissions").fetchall()

    if not records:
        st.info("No audio submissions found yet.")
    else:
        for r in records:
            with st.container():
                st.subheader(f"Candidate: {r[1]} ({r[2]})")
                col_a, col_b, col_c, col_d = st.columns(4)
                col_a.metric("Duration", f"{r[4]} s")
                col_b.metric("Sample Rate", f"{r[5]} kHz")
                col_c.metric("Bitrate", f"{r[6]} kbps")
                col_d.metric("Loudness", f"{r[7]} dBFS")

                if os.path.exists(r[3]):
                    st.audio(r[3])
                st.divider()