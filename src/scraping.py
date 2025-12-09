# %%
!pip install beautifulsoup4

# %%
import os
import json
import time
import random
import zipfile
import requests
import pandas as pd
from bs4 import BeautifulSoup

# %% [markdown]
# # Class Explanation: `NewsScraper`
# 
# ## Overview
# The `NewsScraper` class is designed for scraping news articles from three different Urdu news websites: Geo, Jang, and Express. The class has methods that cater to each site's unique structure and requirements. Below, we will go through the class and its methods, detailing what each function does, the input it takes, and the output it returns.
# 
# ## Class Definition
# 
# ```python
# class NewsScraper:
#     def __init__(self, id_=0):
#         self.id = id_
# ```
# 
# 
# ## Method 1: `get_express_articles`
# 
# ### Description
# Scrapes news articles from the Express website across categories like saqafat (entertainment), business, sports, science-technology, and world. The method navigates through multiple pages for each category to gather a more extensive dataset.
# 
# ### Input
# - **`max_pages`**: The number of pages to scrape for each category (default is 7).
# 
# ### Process
# - Iterates over each category and page.
# - Requests each category page and finds article cards within `<ul class='tedit-shortnews listing-page'>`.
# - Extracts the article's headline, link, and content by navigating through `<div class='horiz-news3-caption'>` and `<span class='story-text'>`.
# 
# ### Output
# - **Returns**: A tuple of:
#   - A Pandas DataFrame containing columns: `id`, `title`, and `link`).
#   - A dictionary `express_contents` where the key is the article ID and the value is the article content.
# 
# ### Data Structure
# - Article cards are identified by `<li>` tags.
# - Content is structured within `<span class='story-text'>` and `<p>` tags.
# 
# 

# %%
import requests
from bs4 import BeautifulSoup
import pandas as pd
import re

class NewsScraper:
    def __init__(self, id_=0):
        self.id = id_

    # Function to scrape content from individual article pages
    def scrape_content(self, article_url):
        try:
            # Send a GET request to the article page
            response = requests.get(article_url)
            response.encoding = 'utf-8'

            # Parse the page content
            soup = BeautifulSoup(response.text, 'html.parser')

            # Find all <p> tags and extract their text
            paragraphs = soup.find_all('p')
            content = "\n".join([p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)])  # Join all paragraphs into one string

            # Remove all English content (i.e., text that contains only English characters)
            content = self.remove_english_text(content)

            return content
        except Exception as e:
            print(f"Error scraping content from {article_url}: {e}")
            return ""  # Return empty content in case of an error

    # Function to remove English content from the text
    def remove_english_text(self, text):
        # Remove text that contains only English characters (ignoring other scripts like Urdu)
        # This regex will remove anything with a Latin alphabet, numbers, and common punctuations
        cleaned_text = re.sub(r'[A-Za-z0-9,.\-!"?;:(){}\[\]<>%&@#$^_+=*|\\/`~]', '', text)
        # Optionally, remove leading/trailing whitespace
        return cleaned_text.strip()

    # Method to scrape news from different categories
    def get_dunya_articles(self):
        # Initialize the dictionary to store the data
        dunya_df = {
            "id": [],
            "title": [],
            "link": [],
            "content": [],
            "gold_label": [],
        }

        counter = self.id  # Start the counter from the provided id value

        # Define the categories and URLs directly within the function
        categories = [
            ("Entertainment", "https://urdu.dunyanews.tv/index.php/ur/Entertainment"),
            ("Business", "https://urdu.dunyanews.tv/index.php/ur/Business"),
            ("Sports", "https://urdu.dunyanews.tv/index.php/ur/Sports"),
            ("World", "https://urdu.dunyanews.tv/index.php/ur/World")
        ]

        # Loop through the categories and scrape data
        for gold_label, base_url in categories:
            page_num = 1  # Start with page 1
            max_pages = 10  # Limit to 10 pages for each category PAGE NUM DEFIMNED HERE

            print(f"Scraping category: {gold_label}")

            # Loop through pages for the current category
            while page_num <= max_pages:
                print(f"Scraping page {page_num} of {gold_label}...")

                # Construct the URL for the current page
                url = f"{base_url}?page={page_num}"

                # Send a GET request to the page
                response = requests.get(url)
                response.encoding = 'utf-8'  # Ensure proper encoding

                # Parse the page content
                soup = BeautifulSoup(response.text, 'html.parser')

                # Find all <a> tags containing links and titles
                articles_found = False
                for a_tag in soup.find_all('a', href=True):
                    relative_link = a_tag['href']
                    title = a_tag.get_text(strip=True)

                    # Store link and title if they meet your criteria (category-specific)
                    if f'/ur/{gold_label}/' in relative_link and title:
                        # Prepend base URL to href
                        full_url = "https://urdu.dunyanews.tv" + relative_link
                        dunya_df["link"].append(full_url)
                        dunya_df["title"].append(title)

                        # Append the appropriate gold_label for the current category
                        dunya_df["gold_label"].append(gold_label)

                        # Scrape content from the article page
                        content = self.scrape_content(full_url)

                        # Append id and content to respective lists
                        dunya_df["id"].append(counter)
                        dunya_df["content"].append(content)
                        counter += 1
                        articles_found = True

                # If no articles were found, break out of the loop (end of pagination)
                if not articles_found:
                    print(f"No articles found on page {page_num} of {gold_label}, stopping...")
                    break

                # Go to the next page
                print(f"Finished scraping page {page_num} of {gold_label}. Moving to the next page.")
                page_num += 1

        # Return the DataFrame created from the dictionary
        return pd.DataFrame(dunya_df)

    def get_express_articles(self, max_pages=10):#PAGE NUM DEFINED HERE
        express_df = {
            "id": [],
            "title": [],
            "link": [],
            "content": [],
            "gold_label": [],
        }
        base_url = 'https://www.express.pk'
        categories = ['saqafat', 'business', 'sports', 'science', 'world']   # saqafat is entertainment category

        # Iterating over the specified number of pages
        for category in categories:
            for page in range(1, max_pages + 1):
                print(f"Scraping page {page} of category '{category}'...")
                url = f"{base_url}/{category}/archives?page={page}"
                response = requests.get(url)
                response.raise_for_status()
                soup = BeautifulSoup(response.text, "html.parser")

                # Finding article cards
                cards = soup.find('ul', class_='tedit-shortnews listing-page').find_all('li')  # Adjust class as per actual site structure
                print(f"\t--> Found {len(cards)} articles on page {page} of '{category}'.")

                success_count = 0

                for card in cards:
                    try:
                        div = card.find('div',class_='horiz-news3-caption')

                        # Article Title
                        headline = div.find('a').get_text(strip=True).replace('\xa0', ' ')

                        # Article link
                        link = div.find('a')['href']

                        # Requesting the content from each article's link
                        article_response = requests.get(link)
                        article_response.raise_for_status()
                        content_soup = BeautifulSoup(article_response.text, "html.parser")


                        # Content arranged in paras inside <span> tags
                        paras = content_soup.find('span',class_='story-text').find_all('p')

                        combined_text = " ".join(
                        p.get_text(strip=True).replace('\xa0', ' ').replace('\u200b', '')
                        for p in paras if p.get_text(strip=True)
                        )

                        # Storing data
                        express_df['id'].append(self.id)
                        express_df['title'].append(headline)
                        express_df['link'].append(link)
                        express_df['gold_label'].append(category.replace('saqafat','entertainment').replace('science','science-technology'))
                        express_df['content'].append(combined_text)

                        # Increment ID and success count
                        self.id += 1
                        success_count += 1

                    except Exception as e:
                        print(f"\t--> Failed to scrape an article on page {page} of '{category}': {e}")

                print(f"\t--> Successfully scraped {success_count} articles from page {page} of '{category}'.")
            print('')

        return pd.DataFrame(express_df)


    def get_jang_articles(self, max_pages=1):
        jang_df = {
            "id": [],
            "title": [],
            "link": [],
            "content": [],
            "gold_label": [],
        }
        base_url = 'https://jang.com.pk/category/latest-news/'
        categories = ['entertainment', 'business', 'sports', 'world']

        # Iterating over the specified number of pages

        for category in categories:
            for page in range(1, max_pages + 1):
                print(f"Scraping page {page} of category '{category}'...")
                url = f"{base_url}/{category}/"
                response = requests.get(url)
                response.raise_for_status()
                soup = BeautifulSoup(response.text, "html.parser")

                # Finding article cards
                ul = soup.find('ul', class_='scrollPaginationNew__')
                all_cards = ul.find_all('li')
                filtered_cards = [card for card in all_cards if 'ad_latest_stories' not in card.get('class', [])]
                cards = filtered_cards

                print(f"\t--> Found {len(cards)} articles on page {page} of '{category}'.")

                success_count = 0

                for card in cards:
                    try:
                        div = card.find('div',class_='main-heading')

                        # Article Title
                        headline = div.find('a').get_text(strip=True).replace('\xa0', ' ')

                        # Article link
                        link = div.find('a')['href']

                        # Requesting the content from each article's link
                        article_response = requests.get(link)
                        article_response.raise_for_status()
                        content_soup = BeautifulSoup(article_response.text, "html.parser")

                        paras = content_soup.find('div',class_='detail_view_content').find_all('p')

                        combined_text = " ".join(
                        p.get_text(strip=True).replace('\xa0', ' ').replace('\u200b', '')
                        for p in paras if p.get_text(strip=True)
                        )

                        # Storing data
                        jang_df['id'].append(self.id)
                        jang_df['title'].append(headline)
                        jang_df['link'].append(link)
                        jang_df['gold_label'].append(category)
                        jang_df['content'].append(combined_text)

                        # Increment ID and success count
                        self.id += 1
                        success_count += 1

                    except Exception as e:
                        print(f"\t--> Failed to scrape an article on page {page} of '{category}': {e}")

                print(f"\t--> Successfully scraped {success_count} articles from page {page} of '{category}'.")
            print('')

        return pd.DataFrame(jang_df)
    
    def get_geo_articles(self):
        geo_df = {
            "id": [],
            "title": [],
            "link": [],
            "content": [],
            "gold_label": [],
        }
        base_url = 'https://urdu.geo.tv/'
        categories = ['entertainment', 'business', 'sports', 'science-technology', 'world']   # saqafat is entertainment category

        # Iterating over the specified number of pages
        for category in categories:
            print(f"Scraping of category '{category}'...")
            url = f"{base_url}/category/{category}/" #archives?page={page}"
            response = requests.get(url)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")

            # Finding article cards
            cards = soup.find_all("div", class_="col-xs-6 col-sm-6 col-lg-6 col-md-6 singleBlock") #.find_all('li')  # Adjust class as per actual site structure
            print(f"\t--> Found {len(cards)} articles of '{category}'.")
            
            success_count = 0

            for card in cards:
                try:
                    anchor_tag = card.find('a', class_='open-section')
                    if not anchor_tag:
                        continue  # Skip if no anchor tag is found

                    # Article Title
                    headline = anchor_tag["title"].strip() #find('h2').get_text(strip=True).replace('\xa0', ' ')
                    # title_tag = anchor_tag.find('h2')
                    # if title_tag:
                    #     headline = title_tag.get_text(strip=True).replace('\xa0', ' ')
                    # else:
                    #     print("\t--> Skipping article: No <h2> tag found.")
                    #     continue
                    # Article link (ensure it's a complete URL)
                    link = anchor_tag['href'].strip()
                    if not link.startswith('http'):
                        link = base_url + link

                    # Requesting the content from each article's link
                    article_response = requests.get(link)
                    article_response.raise_for_status()
                    content_soup = BeautifulSoup(article_response.text, "html.parser")

                    # Content arranged in paragraphs inside <div> with class 'content-area'
                    paras = content_soup.find('div', class_='content-area').find_all('p')
                    combined_text = " ".join(
                        p.get_text(strip=True).replace('\xa0', ' ').replace('\u200b', '')
                        for p in paras if p.get_text(strip=True)
                    )

                    # Storing data
                    geo_df['id'].append(self.id)
                    geo_df['title'].append(headline)
                    geo_df['link'].append(link)
                    geo_df['gold_label'].append(category)
                    geo_df['content'].append(combined_text)

                    # Increment ID and success count
                    self.id += 1
                    success_count += 1

                except Exception as e:
                    print(f"\t--> Failed to scrape an article of '{category}': {e}")

            print(f"\t--> Successfully scraped {success_count} articles of '{category}'.")
        print('')

        return pd.DataFrame(geo_df)
    





# %%
# Example usage
scraper = NewsScraper()
express_df = scraper.get_express_articles()
dunya_df = scraper.get_dunya_articles()
jang_df = scraper.get_jang_articles()
geo_df = scraper.get_geo_articles()

# %%
# CONBINE THE DFS AND DOWNLAOD AS CSV
# from google.colab import files
import pandas as pd

# Combine both DataFrames
combined_df = pd.concat([express_df, dunya_df, jang_df], ignore_index=True)

# Save the combined DataFrame to a CSV file with UTF-8 encoding
combined_df.to_csv('combined_articles.csv', index=False, encoding='utf-8-sig')

# Download the CSV file to your local machine
# files.download('combined_articles.csv')

# Print a message confirming the download
print("Data has been saved to 'combined_articles.csv'.")



