import sqlite3
import pandas as pd


def clean_phone(phone_val):
    if pd.isna(phone_val):
        return ""
    digits = "".join(filter(str.isdigit, str(phone_val)))
    if len(digits) == 12 and digits.startswith("91"):
        return digits[2:]
    return digits


# 1. Load files (using exact names from your folder)
df1 = pd.read_csv("source1_naukri_applicants.csv")
df2 = pd.read_csv("source2_gig_workers.csv")
df3 = pd.read_csv("source3_cbnexus_contacts.csv")

# 2. Standardize Source 1
df1_clean = pd.DataFrame(
    {
        "full_name": df1["Full Name"].astype(str).str.strip().str.title(),
        "email": df1["Email"].astype(str).str.strip().str.lower(),
        "phone": df1["Phone"].apply(clean_phone),
        "city": df1["City"].astype(str).str.strip().str.title(),
        "experience_years": df1["Experience (Years)"],
        "skills": df1["Skills"],
        "source": "naukri",
    }
)

# 3. Standardize Source 2
df2_clean = pd.DataFrame(
    {
        "full_name": df2["worker_name"].astype(str).str.strip().str.title(),
        "email": df2["email_id"].astype(str).str.strip().str.lower(),
        "phone": "",
        "city": df2["location"].astype(str).str.strip().str.title(),
        "experience_years": None,
        "skills": df2["skill_tags"],
        "source": "gig_workers",
    }
)

# 4. Standardize Source 3
df3_clean = pd.DataFrame(
    {
        "full_name": df3["Name"].astype(str).str.strip().str.title(),
        "email": "",
        "phone": df3["Phone Number"].apply(clean_phone),
        "city": df3["City"].astype(str).str.strip().str.title(),
        "experience_years": None,
        "skills": "",
        "source": "cbnexus",
    }
)

# 5. Merge and Deduplicate
combined_df = pd.concat([df1_clean, df2_clean, df3_clean], ignore_index=True)


def get_match_key(row):
    if row["email"]:
        return f"email:{row['email']}"
    if row["phone"]:
        return f"phone:{row['phone']}"
    return f"name:{row['full_name'].lower()}"


combined_df["match_key"] = combined_df.apply(get_match_key, axis=1)
final_candidates = combined_df.drop_duplicates(
    subset=["match_key"], keep="first"
).drop(columns=["match_key"])

# 6. Save to SQLite database
conn = sqlite3.connect("consultbae.db")
final_candidates.to_sql("candidates", conn, if_exists="replace", index_label="id")
conn.close()

print(
    f"Task 1 Success: Merged {len(combined_df)} records into {len(final_candidates)} unique candidates in consultbae.db!"
)

