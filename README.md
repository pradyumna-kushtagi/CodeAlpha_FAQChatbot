# FAQ Chatbot

A customer support chatbot that answers questions by matching them to the most similar FAQ. It uses NLP preprocessing and TF-IDF with cosine similarity, and has a colorful chat interface built with Streamlit.

Built as part of the CodeAlpha Artificial Intelligence internship (Task 2: Chatbot for FAQs).

## Features

- Matches a user question to the closest FAQ using cosine similarity
- Text preprocessing with NLTK: tokenization, stop word removal, and stemming
- Confidence score and matched FAQ shown with each answer
- Fallback reply when no FAQ is close enough
- Basic greeting and thanks handling
- Clickable popular questions in the sidebar
- Chat interface with a clear chat button

## Tech Stack

- Python
- NLTK (text preprocessing)
- scikit-learn (TF-IDF vectorizer and cosine similarity)
- Streamlit (chat interface)
- uv (package and environment management)

## Project Structure

```
CodeAlpha_FAQChatbot/
    app.py              Streamlit chat interface
    chatbot.py          Matching engine (preprocessing, TF-IDF, cosine similarity)
    faqs.json           FAQ questions and answers
    pyproject.toml      Project dependencies
    uv.lock             Locked dependency versions
```

## Setup

Requires Python and [uv](https://docs.astral.sh/uv/).

```powershell
git clone https://github.com/pradyumna-kushtagi/CodeAlpha_FAQChatbot.git
cd CodeAlpha_FAQChatbot
uv sync
uv run streamlit run app.py
```

The app opens at http://localhost:8501. The NLTK stop word list is downloaded automatically on the first run, so internet access is needed once.

To test the matching engine in the terminal without the interface:

```powershell
uv run python chatbot.py
```

## How It Works

1. Each FAQ question and answer is cleaned (lowercased, tokenized, stop words removed, stemmed) and converted to a TF-IDF vector. The question is repeated so it carries more weight than the answer.
2. The user question goes through the same cleaning and is converted to a vector.
3. Cosine similarity is computed between the user vector and every FAQ vector.
4. The FAQ with the highest score is returned. If the score is below the threshold, a fallback message is shown instead.

## Customizing the FAQs

Edit `faqs.json` and add entries in this format:

```json
{
  "question": "Your question here",
  "answer": "Your answer here"
}
```

Restart the app to load the changes. The default FAQs cover an online store: orders, shipping, returns, and payments.

## Notes

- The match threshold is set in `chatbot.py` (`THRESHOLD = 0.2`). Raise it for stricter matching or lower it to answer more loosely worded questions.
- The sample support email and phone number in the FAQs are placeholders.