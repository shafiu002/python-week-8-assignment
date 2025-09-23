#Question 1
import pandas as pd
import requests
import io

# Step 1: Download only the metadata.csv file from the CORD-19 dataset
url = :
"https://www.kaggle.com/allen-institute-for-ai/CORD-19-research-challenge"
response = requests.get(url)

# Check if the download was successful
if response.status_code == 200:
    # Step 2: Load it into a pandas DataFrame
    metadata_df = pd.read_csv(io.StringIO(response.text))

    # Step 3: Examine the first few rows and data structure
    print("First 5 rows of the dataset:")
    print(metadata_df.head())

    print("\nDataFrame Info:")
    print(metadata_df.info())
else:
    print("Failed to download metadata.csv. Status code:", response.status_code)

#Question 2
import pandas as pd

# Load the metadata.csv file
df = pd.read_csv("metadata.csv")

# 1. Check the DataFrame dimensions (rows, columns)
print("DataFrame Dimensions:")
print(f"Rows: {df.shape[0]}, Columns: {df.shape[1]}\n")

# 2. Identify data types of each column
print("Column Data Types:")
print(df.dtypes, "\n")

# 3. Check for missing values in important columns
important_columns = ['title', 'abstract', 'authors', 'publish_time', 'journal']
print("Missing Values in Important Columns:")
print(df[important_columns].isnull().sum(), "\n")

# 4. Generate basic statistics for numerical columns
print("Basic Statistics for Numerical Columns:")
print(df.describe())

#Question 3

import pandas as pd

# Load the dataset
df = pd.read_csv("metadata.csv")

# 1. Identify columns with many missing values
missing_counts = df.isnull().sum()
missing_percentage = (missing_counts / len(df)) * 100
missing_summary = pd.DataFrame({
    'Missing Count': missing_counts,
    'Missing %': missing_percentage
}).sort_values(by='Missing %', ascending=False)

print("Columns with Most Missing Values:")
print(missing_summary.head(10))  # Show top 10 columns with missing data

# 2. Decide how to handle missing values
# Strategy:
# - Drop columns with >90% missing values
# - Fill missing values in key columns if possible
# - Drop rows with missing values in critical fields

# Drop columns with >90% missing
threshold = 90
columns_to_drop = missing_summary[missing_summary['Missing %'] > threshold].index
df_cleaned = df.drop(columns=columns_to_drop)

# Fill missing 'journal' with 'Unknown'
df_cleaned['journal'] = df_cleaned['journal'].fillna('Unknown')

# Drop rows missing 'title' or 'abstract' (critical for research)
df_cleaned = df_cleaned.dropna(subset=['title', 'abstract'])

# 3. Final cleaned dataset
print("\nCleaned DataFrame Dimensions:")
print(f"Rows: {df_cleaned.shape[0]}, Columns: {df_cleaned.shape[1]}")

#Question 4
import pandas as pd

# Load the cleaned metadata
df = pd.read_csv("metadata.csv")

# 1. Convert date columns to datetime format
df['publish_time'] = pd.to_datetime(df['publish_time'], errors='coerce')

# 2. Extract year from publication date
df['publish_year'] = df['publish_time'].dt.year

# 3. Create new column: abstract word count
df['abstract_word_count'] = df['abstract'].fillna('').apply(lambda x: len(x.split()))

# Optional: Preview the new columns
print(df[['publish_time', 'publish_year', 'abstract_word_count']].head())

#Question 5
# Count papers per year
year_counts = df['publish_year'].value_counts().sort_index()
print("Papers by Publication Year:")
print(year_counts)

# Top 10 journals by paper count
top_journals = df['journal'].value_counts().head(10)
print("\nTop Journals Publishing COVID-19 Research:")
print(top_journals)

from collections import Counter
import re

# Combine all titles into one string
titles = df['title'].dropna().str.lower().str.cat(sep=' ')

# Remove punctuation and split into words
words = re.findall(r'\b\w+\b', titles)

# Remove common stopwords
stopwords = set([
    'the', 'and', 'of', 'in', 'to', 'a', 'for', 'on', 'with', 'by', 'an', 
    'at', 'from', 'is', 'are', 'as', 'that', 'this', 'we', 'our', 'be', 'can'
])
filtered_words = [word for word in words if word not in stopwords]

# Count word frequencies
word_freq = Counter(filtered_words)
top_words = word_freq.most_common(20)

print("\nMost Frequent Words in Titles:")
for word, freq in top_words:
    print(f"{word}: {freq}")

#Question 6
import matplotlib.pyplot as plt
import seaborn as sns

# Count publications per year
year_counts = df['publish_year'].value_counts().sort_index()

# Plot
plt.figure(figsize=(10, 6))
sns.lineplot(x=year_counts.index, y=year_counts.values, marker='o')
plt.title("Number of Publications Over Time")
plt.xlabel("Year")
plt.ylabel("Number of Papers")
plt.grid(True)
plt.tight_layout()
plt.show()

# Top 10 journals
top_journals = df['journal'].value_counts().head(10)

# Plot
plt.figure(figsize=(10, 6))
sns.barplot(x=top_journals.values, y=top_journals.index, palette="viridis")
plt.title("Top Publishing Journals")
plt.xlabel("Number of Papers")
plt.ylabel("Journal")
plt.tight_layout()
plt.show()

from wordcloud import WordCloud

# Combine all titles
titles = df['title'].dropna().str.lower().str.cat(sep=' ')

# Generate word cloud
wordcloud = WordCloud(width=800, height=400, background_color='white', max_words=100).generate(titles)

# Plot
plt.figure(figsize=(12, 6))
plt.imshow(wordcloud, interpolation='bilinear')
plt.axis('off')
plt.title("Word Cloud of Paper Titles")
plt.tight_layout()
plt.show()

# Count papers by source
source_counts = df['source_x'].value_counts()

# Plot
plt.figure(figsize=(10, 6))
sns.barplot(x=source_counts.values, y=source_counts.index, palette="mako")
plt.title("Distribution of Paper Counts by Source")
plt.xlabel("Number of Papers")
plt.ylabel("Source")
plt.tight_layout()
plt.show()

#Question 7
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud

# Load data
df = pd.read_csv("metadata.csv")
df['publish_time'] = pd.to_datetime(df['publish_time'], errors='coerce')
df['publish_year'] = df['publish_time'].dt.year
df['abstract_word_count'] = df['abstract'].fillna('').apply(lambda x: len(x.split()))

# --- Layout ---
st.title("CORD-19 Research Explorer")
st.markdown("""
Explore the COVID-19 Open Research Dataset (CORD-19) metadata. 
Use the filters below to interact with publication trends, journal activity, and title analysis.
""")

# --- Widgets ---
year_range = st.slider("Select publication year range", int(df['publish_year'].min()), int(df['publish_year'].max()), (2020, 2022))
selected_journal = st.selectbox("Choose a journal", options=df['journal'].dropna().unique())

# --- Filtered Data ---
filtered_df = df[(df['publish_year'] >= year_range[0]) & (df['publish_year'] <= year_range[1])]
journal_df = df[df['journal'] == selected_journal]

# --- Visualizations ---
st.subheader("📈 Publications Over Time")
year_counts = filtered_df['publish_year'].value_counts().sort_index()
fig1, ax1 = plt.subplots()
sns.lineplot(x=year_counts.index, y=year_counts.values, marker='o', ax=ax1)
ax1.set_xlabel("Year")
ax1.set_ylabel("Number of Papers")
st.pyplot(fig1)

st.subheader("📊 Top Journals")
top_journals = filtered_df['journal'].value_counts().head(10)
fig2, ax2 = plt.subplots()
sns.barplot(x=top_journals.values, y=top_journals.index, ax=ax2)
ax2.set_xlabel("Number of Papers")
ax2.set_ylabel("Journal")
st.pyplot(fig2)

st.subheader("☁️ Word Cloud of Titles")
titles = filtered_df['title'].dropna().str.lower().str.cat(sep=' ')
wordcloud = WordCloud(width=800, height=400, background_color='white').generate(titles)
fig3, ax3 = plt.subplots()
ax3.imshow(wordcloud, interpolation='bilinear')
ax3.axis('off')
st.pyplot(fig3)

st.subheader("📦 Paper Counts by Source")
source_counts = filtered_df['source_x'].value_counts()
fig4, ax4 = plt.subplots()
sns.barplot(x=source_counts.values, y=source_counts.index, ax=ax4)
ax4.set_xlabel("Number of Papers")
ax4.set_ylabel("Source")
st.pyplot(fig4)

# --- Sample Data ---
st.subheader("🔍 Sample of Filtered Data")
st.dataframe(filtered_df[['title', 'journal', 'publish_time', 'abstract_word_count']].head(10))



import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud

# Load the dataset
df = pd.read_csv("metadata.csv")
df['publish_time'] = pd.to_datetime(df['publish_time'], errors='coerce')
df['publish_year'] = df['publish_time'].dt.year

# App title and description
st.title("CORD-19 Data Explorer")
st.write("Simple exploration of COVID-19 research papers")

# Interactive year range slider
year_range = st.slider("Select year range", 2019, 2022, (2020, 2021))

# Filter data based on selected year range
filtered_df = df[df['publish_year'].between(year_range[0], year_range[1])]

# Visualization: Publications over time
st.subheader("📈 Publications Over Time")
year_counts = filtered_df['publish_year'].value_counts().sort_index()
fig1, ax1 = plt.subplots()
sns.lineplot(x=year_counts.index, y=year_counts.values, marker='o', ax=ax1)
ax1.set_xlabel("Year")
ax1.set_ylabel("Number of Papers")
st.pyplot(fig1)

# Visualization: Top Journals
st.subheader("📊 Top Journals")
top_journals = filtered_df['journal'].value_counts().head(10)
fig2, ax2 = plt.subplots()
sns.barplot(x=top_journals.values, y=top_journals.index, ax=ax2)
ax2.set_xlabel("Number of Papers")
ax2.set_ylabel("Journal")
st.pyplot(fig2)

# Visualization: Word Cloud of Titles
st.subheader("☁️ Word Cloud of Titles")
titles = filtered_df['title'].dropna().str.lower().str.cat(sep=' ')
wordcloud = WordCloud(width=800, height=400, background_color='white').generate(titles)
fig3, ax3 = plt.subplots()
ax3.imshow(wordcloud, interpolation='bilinear')
ax3.axis('off')
st.pyplot(fig3)

# Data preview
st.subheader("🔍 Sample of Filtered Data")
st.dataframe(filtered_df[['title', 'journal', 'publish_time']].head(10))

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud

# Load the metadata CSV file
df = pd.read_csv("metadata.csv")

# Convert publish_time to datetime format
df['publish_time'] = pd.to_datetime(df['publish_time'], errors='coerce')

# Extract publication year for time-based analysis
df['publish_year'] = df['publish_time'].dt.year

# Add a new feature: abstract word count
df['abstract_word_count'] = df['abstract'].fillna('').apply(lambda x: len(x.split()))

# Streamlit app layout
st.title("CORD-19 Data Explorer")
st.write("Simple exploration of COVID-19 research papers")

# Interactive year range slider
year_range = st.slider("Select year range", 2019, 2022, (2020, 2021))

# Filter dataset based on selected year range
filtered_df = df[df['publish_year'].between(year_range[0], year_range[1])]

# Plot: Number of publications over time
st.subheader("📈 Publications Over Time")
year_counts = filtered_df['publish_year'].value_counts().sort_index()
fig1, ax1 = plt.subplots()
sns.lineplot(x=year_counts.index, y=year_counts.values, marker='o', ax=ax1)
ax1.set_xlabel("Year")
ax1.set_ylabel("Number of Papers")
st.pyplot(fig1)

# Plot: Top publishing journals
st.subheader("📊 Top Journals")
top_journals = filtered_df['journal'].value_counts().head(10)
fig2, ax2 = plt.subplots()
sns.barplot(x=top_journals.values, y=top_journals.index, ax=ax2)
ax2.set_xlabel("Number of Papers")
ax2.set_ylabel("Journal")
st.pyplot(fig2)

# Plot: Word cloud of paper titles
st.subheader("☁️ Word Cloud of Titles")
titles = filtered_df['title'].dropna().str.lower().str.cat(sep=' ')
wordcloud = WordCloud(width=800, height=400, background_color='white').generate(titles)
fig3, ax3 = plt.subplots()
ax3.imshow(wordcloud, interpolation='bilinear')
ax3.axis('off')
st.pyplot(fig3)

# Plot: Distribution of paper counts by source
st.subheader("📦 Paper Counts by Source")
source_counts = filtered_df['source_x'].value_counts()
fig4, ax4 = plt.subplots()
sns.barplot(x=source_counts.values, y=source_counts.index, ax=ax4)
ax4.set_xlabel("Number of Papers")
ax4.set_ylabel("Source")
st.pyplot(fig4)

# Display a sample of the filtered data
st.subheader("🔍 Sample of Filtered Data")
st.dataframe(filtered_df[['title', 'journal', 'publish_time', 'abstract_word_count']].head(10))

# Brief Report of Findings
Publication Trends: The majority of papers were published in 2020 and 2021, 
reflecting 
the global research surge during the pandemic.

Top Journals: Journals like medRxiv, bioRxiv, and 
The Lancet were among the most prolific publishers.

Title Analysis: Common words in titles included “covid”, “coronavirus”, “pandemic”, 

and “infection”, highlighting the dataset’s thematic focus.

Source Distribution: Preprint servers dominated the dataset, indicating rapid 
dissemination of early-stage research.

# Reflections on Challenges and Learning
Challenges:

Handling missing values required thoughtful decisions—especially for critical fields
like abstracts and titles.

Some columns had inconsistent formats (e.g., dates), which needed conversion 

and validation.

Visualizing large datasets efficiently in Streamlit required filtering and 
performance tuning.

#Gained hands-on experience with data cleaning, feature engineering, and interactive visualization.

Learned how to build a user-friendly data app using Streamlit.

Developed insights into COVID-19 research patterns and metadata structure.