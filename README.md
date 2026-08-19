Project Architecture & Technical Documentation
 Task 1: Multi-Source Data Merging & Deduplication
 Built ⁠merge_data.py⁠ using Pandas to extract candidate profiles across Naukri, Gig Workers, and CBNexus datasets.
 Standardized schema across sources: converted names to Title Case, lowercased emails, and stripped country codes (⁠+91⁠) from phone numbers.
 Implemented primary identity keying (Email > Phone > Full Name) to remove 16 duplicate records, merging 105 total records into 89 unique candidate rows inside SQLite (⁠consultbae.db⁠).
 Task 2: Real-time Ingestion Webhook
 Created a RESTful HTTP POST endpoint (⁠/webhook/candidate⁠) using Flask.
 Applied inline data cleaning on incoming JSON payloads to maintain schema integrity before appending records to ⁠consultbae.db⁠.
 Task 3: Audio Collection & Metadata Engine
 Built a Streamlit web portal (⁠app.py⁠) allowing candidates to upload audio files.
 Formatted auto-extraction for Duration (seconds), Sample Rate (kHz), Bitrate (kbps), and Loudness (dBFS) into SQLite, alongside a browser-native audio player.
Data Quality Issues Identified & Resolved
 Inconsistent Phone Formats: Sources contained varied formats like ⁠+91 98765...⁠, ⁠098765...⁠, and standard 10-digit numbers. Standardized via regex stripping.
 Casing Discrepancies: Email addresses and names had mixed uppercase/lowercase entries. Unified emails to lowercase and names to Title Case.
 Missing Attributes Across Sources: Gig Worker data lacked phone numbers and experience years, while CBNexus lacked emails. Handled using ⁠NULL⁠ placeholders to preserve SQL schema integrity without losing records.
