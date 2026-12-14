import json
from pathlib import Path

import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from nltk.tokenize import RegexpTokenizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

FAQ_PATH = Path(__file__).parent / "faqs.json"
THRESHOLD = 0.2

FALLBACK = (
    "I am sorry, I could not find an answer to that. Try rephrasing your question, "
    "or contact support at support@example.com or 1800-000-000."
)

SMALL_TALK = [
    (
        {"hi", "hello", "hey", "hii"},
        "Hello! I am the support assistant. Ask me about orders, shipping, returns, or payments.",
    ),
    (
        {"thanks", "thank", "thankyou"},
        "You are welcome! Let me know if there is anything else I can help with.",
    ),
    ({"bye", "goodbye"}, "Goodbye! Have a great day."),
]


def load_stop_words() -> set:
    try:
        return set(stopwords.words("english"))
    except LookupError:
        nltk.download("stopwords", quiet=True)
        return set(stopwords.words("english"))


class FAQChatbot:
    def __init__(self, faq_path: Path = FAQ_PATH, threshold: float = THRESHOLD):
        self.threshold = threshold
        self.tokenizer = RegexpTokenizer(r"[a-z0-9]+")
        self.stemmer = PorterStemmer()
        self.stop_words = load_stop_words()

        self.faqs = json.loads(Path(faq_path).read_text(encoding="utf-8"))

        # The question is repeated so it carries more weight than the answer text.
        documents = [
            self.preprocess(f"{faq['question']} {faq['question']} {faq['answer']}")
            for faq in self.faqs
        ]
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform(documents)

    def preprocess(self, text: str) -> str:
        tokens = self.tokenizer.tokenize(text.lower())
        tokens = [self.stemmer.stem(t) for t in tokens if t not in self.stop_words]
        return " ".join(tokens)

    def small_talk(self, text: str):
        words = set(self.tokenizer.tokenize(text.lower()))
        if len(words) > 3:
            return None
        for keywords, reply in SMALL_TALK:
            if words & keywords:
                return reply
        return None

    def get_answer(self, user_input: str) -> dict:
        reply = self.small_talk(user_input)
        if reply:
            return {"answer": reply, "score": 1.0, "matched_question": None}

        cleaned = self.preprocess(user_input)
        if not cleaned:
            return {"answer": FALLBACK, "score": 0.0, "matched_question": None}

        query_vector = self.vectorizer.transform([cleaned])
        scores = cosine_similarity(query_vector, self.matrix)[0]
        best = int(scores.argmax())
        score = float(scores[best])

        if score < self.threshold:
            return {"answer": FALLBACK, "score": score, "matched_question": None}
        return {
            "answer": self.faqs[best]["answer"],
            "score": score,
            "matched_question": self.faqs[best]["question"],
        }


if __name__ == "__main__":
    bot = FAQChatbot()
    print("FAQ chatbot ready. Type 'exit' to quit.")
    while True:
        question = input("You: ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        result = bot.get_answer(question)
        print(f"Bot: {result['answer']}  (match score: {result['score']:.2f})")