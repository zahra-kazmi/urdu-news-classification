# Urdu News Classification

This project classifies Urdu news articles into five categories:
- Entertainment
- Business
- Sports
- Science & Technology
- International

## Repository Structure
```
urdu-news-classification/
├── data/
│ └── combined_articles_sample.csv
├── notebooks/
│ ├── scraping.ipynb
│ ├── DataCleaningAndEDA.ipynb
│ ├── NaiveBayesClassifier.ipynb
│ ├── NeuralNetworkClassifier.ipynb
│ └── RandomForestClassifier.ipynb
├── src/
│ ├── scraping.py
│ ├── DataCleaningAndEDA.py
│ ├── NaiveBayesClassifier.py
│ ├── NeuralNetworkClassifier.py
│ └── RandomForestClassifier.py
├── requirements.txt
└── README.md
```
## Project Summary

- Scraped ~1800 Urdu news articles from major Pakistani news sites.
- Cleaned and preprocessed text (stopwords, digits, punctuation, diacritics).
- Built 3 machine learning models:
  - **Naive Bayes** (99% accuracy)
  - **Neural Network (PyTorch)** (~98% accuracy)
  - **Random Forest** (~93%)
- Compared model performance and documented results.

## Install Dependencies

Create a virtual environment:

**Windows:**
python -m venv venv
venv\Scripts\activate


**macOS/Linux:**
python3 -m venv venv
source venv/bin/activate

Install dependencies:
pip install -r requirements.txt

## How to Run

Open any notebook in the `/notebooks` folder and run step-by-step.
Scripts inside `/src` can be run directly from terminal:
python src/naive_bayes.py


## Notes

- Only sample data is included (full dataset excluded due to size).
- FastText embeddings are not included; download link is in the report.
- This project was completed as part of a Machine Learning course (2024).
