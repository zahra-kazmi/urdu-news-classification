# %% [markdown]
# **Initial Inspection of the Combined Dataframe**

# %%
# Basic Info
import pandas as pd
combined_df = pd.read_csv(r'D:\Fall Semester 2024\CS 438\Model 1\scraping_with_EDA\scraping.ipynb\combined_articles.csv')

print("Shape of the DataFrame:", combined_df.shape)
print("Columns in the DataFrame:", combined_df.columns)

# Preview the first few rows
print(combined_df.head())

# Check for missing values
print("Missing Values:\n", combined_df.isnull().sum())

# Check data types
print(combined_df.info())


# %%
combined_df.describe()

# %% [markdown]
# **Handling Duplicates:**
# Duplicates can arise during scraping, particularly for content or link.

# %%

print("Shape of DataFrame after removing duplicate 'id' values:", combined_df.shape)



# %% [markdown]
# **Distribution of gold_label**

# %%
# Normalize labels to lowercase for consistency
combined_df['gold_label'] = combined_df['gold_label'].str.lower()

# Label distribution
print("Label Distribution:\n", combined_df['gold_label'].value_counts())

# Visualize label distribution
import seaborn as sns
import matplotlib.pyplot as plt

sns.countplot(data=combined_df, x='gold_label')
plt.title('Distribution of Gold Labels')
plt.xlabel('Gold Label')
plt.ylabel('Count')
plt.show()


# %% [markdown]
# **Length Analysis of content**:
# Analyzing and visualizing the length of articles in content

# %%
# Add a column for content length
combined_df['content'] = combined_df['content'].fillna('')
combined_df['content_length'] = combined_df['content'].apply(len)


# Plot distribution of content length
sns.histplot(combined_df['content_length'], bins=30, kde=True, color='blue')
plt.title('Content Length Distribution')
plt.xlabel('Content Length')
plt.ylabel('Frequency')
plt.show()


# %% [markdown]
# **Cleaning the content Text:** Preprocessing the content column to prepare it for further analysis
# 
# Removing punctuation and numbers.
# 
# Removing stopwords.
# 
# Tokenizing text.

# %%
# import re

# # Example stopword list (you can extend this list)
# from typing import FrozenSet

# # Urdu Language Stop words list
# STOP_WORDS: FrozenSet[str] = frozenset("""

#  آ آئی آئیں آئے آتا آتی آتے آس آمدید آنا آنسہ آنی آنے آپ آگے آہ آہا آیا اب ابھی ابے
#  ارے اس اسکا اسکی اسکے اسی اسے اف افوہ البتہ الف ان اندر انکا انکی انکے انہوں انہی انہیں اوئے اور اوپر
#  اوہو اپ اپنا اپنوں اپنی اپنے اپنےآپ اکثر اگر اگرچہ اہاہا ایسا ایسی ایسے ایک بائیں بار بارے بالکل باوجود باہر
#  بج بجے بخیر بشرطیکہ بعد بعض بغیر بلکہ بن بنا بناؤ بند بڑی بھر بھریں بھی بہت بہتر تاکہ تاہم تب تجھ
#  تجھی تجھے ترا تری تلک تم تمام تمہارا تمہاروں تمہاری تمہارے تمہیں تو تک تھا تھی تھیں تھے تیرا تیری تیرے
#  جا جاؤ جائیں جائے جاتا جاتی جاتے جانی جانے جب جبکہ جدھر جس جسے جن جناب جنہوں جنہیں جو جہاں جی جیسا
#  جیسوں جیسی جیسے حالانکہ حالاں حصہ حضرت خاطر خالی خواہ خوب خود دائیں درمیان دریں دو دوران دوسرا دوسروں دوسری دوں
#  دکھائیں دی دیئے دیا دیتا دیتی دیتے دیر دینا دینی دینے دیکھو دیں دیے دے ذریعے رکھا رکھتا رکھتی رکھتے رکھنا رکھنی
#  رکھنے رکھو رکھی رکھے رہ رہا رہتا رہتی رہتے رہنا رہنی رہنے رہو رہی رہیں رہے ساتھ سامنے ساڑھے سب سبھی
#  سراسر سمیت سوا سوائے سکا سکتا سکتے سہ سہی سی سے شاید شکریہ صاحب صاحبہ صرف ضرور طرح طرف طور علاوہ عین
#  فقط فلاں فی قبل قطا لئے لائی لائے لاتا لاتی لاتے لانا لانی لانے لایا لو لوجی لوگوں لگ لگا لگتا
#  لگتی لگی لگیں لگے لہذا لی لیا لیتا لیتی لیتے لیکن لیں لیے لے ماسوا مت مجھ مجھی مجھے محترم محترمہ محض
#  مرا مرحبا مری مرے مزید مس مسز مسٹر مطابق مل مکرمی مگر مگھر مہربانی میرا میروں میری میرے میں نا نزدیک
#  نما نہ نہیں نیز نیچے نے و وار واسطے واقعی والا والوں والی والے واہ وجہ ورنہ وغیرہ ولے وگرنہ وہ وہاں
#  وہی وہیں ویسا ویسے ویں پاس پایا پر پس پلیز پون پونی پونے پھر پہ پہلا پہلی پہلے پیر پیچھے چاہئے
#  چاہتے چاہیئے چاہے چلا چلو چلیں چلے چناچہ چند چونکہ چکی چکیں چکے ڈالنا ڈالنی ڈالنے ڈالے کئے کا کاش کب کبھی
#  کدھر کر کرتا کرتی کرتے کرم کرنا کرنے کرو کریں کرے کس کسی کسے کم کن کنہیں کو کوئی کون کونسا
#  کونسے کچھ کہ کہا کہاں کہہ کہی کہیں کہے کی کیا کیسا کیسے کیونکر کیونکہ کیوں کیے کے گئی گئے گا گنا
#  گو گویا گی گیا ہائیں ہائے ہاں ہر ہرچند ہرگز ہم ہمارا ہماری ہمارے ہمی ہمیں ہو ہوئی ہوئیں ہوئے ہوا
#  ہوبہو ہوتا ہوتی ہوتیں ہوتے ہونا ہونگے ہونی ہونے ہوں ہی ہیلو ہیں ہے یا یات یعنی یک یہ یہاں یہی یہیں

# """.split())


# def remove_stopwords(text: str) -> str:
#     """
#     Remove STOP_WORDS from `text`.

#     Args:
#         text (str): Urdu text
#     Returns:
#         str: ``str`` object with stop words removed
#     """
#     return " ".join(word for word in text.split() if word not in STOP_WORDS)


# combined_df['cleaned_content'] = combined_df['content'].apply(remove_stopwords)

# print(combined_df[['content', 'cleaned_content']].head())
import re
import string

stopwords=[]
with open(r'D:\Fall Semester 2024\CS 438\Model 1\stopwords-ur.txt',encoding='utf-8') as f:
    lines = f.readlines()
    for line in lines:
      stopwords.append(line.strip('\n'))

# Urdu and English digits
urdu_digits = ['۶', '۴', '۵', '۸', '۲', '۰', '۷', '۹', '۳', '۱']
english_digits = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0']

# Urdu diacritics
urdu_diacritics = ['ِ', 'ٰ', 'ُ', 'ٍ', 'ً', 'َ']

# Step 2: Define the preprocessing function
def preprocess_text(text):
    # Step 2.1: Remove digits (both Urdu and English)
    for digit in urdu_digits + english_digits:
        text = text.replace(digit, '')

    # Step 2.2: Remove diacritics
    for diacritic in urdu_diacritics:
        text = text.replace(diacritic, '')

    # Step 2.3: Remove special characters (punctuation)
    text = re.sub(r'[؛۔٫٪+=@#!؟،۔)(}{]', '', text)

    # remove English words
    text = re.sub(r'\b[a-zA-Z]+\b', '', text)
    # remove punctuation
    text = text.translate(str.maketrans('', '', string.punctuation))

    # Step 2.6: Remove stopwords
    words = text.split()
    cleaned_words = [word for word in words if word not in stopwords and word != '']
    text = ' '.join(cleaned_words)

    return text

# Step 3: Apply the preprocessing function to the DataFrame
combined_df['cleaned_content'] = combined_df['content'].apply(preprocess_text)

# Step 4: Display the results
print(combined_df[['content', 'cleaned_content']].head())

# %% [markdown]
# **Explore Content Length and Outliers**
# 
# Content length analysis helps identify articles that may be too short or too long, potentially indicating outliers or issues in the scraping process.

# %%
# Check for outliers in content length
Q1 = combined_df['content_length'].quantile(0.25)
Q3 = combined_df['content_length'].quantile(0.75)
IQR = Q3 - Q1
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

# Filter out outliers in content length
combined_df = combined_df[(combined_df['content_length'] >= lower_bound) & (combined_df['content_length'] <= upper_bound)]

# Check the shape after removing outliers
print("Shape of DataFrame after removing outliers:", combined_df.shape)


# %% [markdown]
# **Word Frequency**
# 
# After cleaning the content, we can analyze the most frequent words in the dataset using a word cloud:

# %%
!pip install wordcloud
from wordcloud import WordCloud

# Generate a word cloud for the cleaned content
text = ' '.join(combined_df['cleaned_content'])
wordcloud = WordCloud(width=800, height=400, background_color='white').generate(text)

# Display the word cloud
plt.figure(figsize=(10, 5))
plt.imshow(wordcloud, interpolation='bilinear')
plt.axis('off')
plt.show()


# %% [markdown]
# **Relationships and Correlations**

# %%
sns.boxplot(data=combined_df, x='gold_label', y='content_length')
plt.title('Content Length by Gold Label')
plt.xlabel('Gold Label')
plt.ylabel('Content Length')
plt.show()


# %% [markdown]
# **Save Cleaned Dataset**

# %%
combined_df.to_csv('cleaned_combined_articles.csv', index=False, encoding='utf-8-sig')
print("Cleaned dataset saved as 'cleaned_combined_articles.csv'")



