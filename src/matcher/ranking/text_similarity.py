"""Reusable TF-IDF text similarity model."""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
class TextSimilarityModel:
    """Manage a fitted TF-IDF model for repeated comparisons."""

    def __init__(self, settings: dict):
        self.vectorizer = TfidfVectorizer(
            sublinear_tf=settings["sublinear_tf"],
            lowercase=settings["lowercase"],
            ngram_range=tuple(settings["ngram_range"]),
        )
        self.is_fitted = False

    def fit(self, documents: list[str]) -> None:
        if self.is_fitted:
            raise RuntimeError("Model is already fitted.")

        if not documents:
            raise ValueError("Training corpus cannot be empty.")

        self.vectorizer.fit(documents)
        self.is_fitted = True

    def similarity(
        self,
        resume_text: str,
        job_text: str,
    ) -> float:
        if not self.is_fitted:
            raise RuntimeError("Model has not been fitted.")

        if not resume_text.strip() or not job_text.strip():
            return 0.0

        vectors = self.vectorizer.transform(
            [resume_text, job_text]
        )

        score = float(
            cosine_similarity(
                vectors[0:1],
                vectors[1:2],
            )[0, 0]
        )

        return max(0.0, min(1.0, score))