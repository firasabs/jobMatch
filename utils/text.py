"""
Text processing utilities for job matching and scoring.
"""
import re
import string
from typing import List, Set
from collections import Counter

import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Download required NLTK data (run once)
def _ensure_nltk_data():
    """Download required NLTK data if not already present."""
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt', quiet=True)
    
    try:
        nltk.data.find('corpora/stopwords')
    except LookupError:
        nltk.download('stopwords', quiet=True)

_ensure_nltk_data()

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize


def clean_text(text: str, lowercase: bool = True) -> str:
    """Clean and normalize text.
    
    Args:
        text: Input text
        lowercase: Convert to lowercase
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove URLs
    text = re.sub(r'http\S+|www\S+', '', text)
    
    # Remove email addresses
    text = re.sub(r'\S+@\S+', '', text)
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s\-\.,!?]', '', text)
    
    if lowercase:
        text = text.lower()
    
    return text.strip()


def tokenize(text: str, remove_stopwords: bool = True) -> List[str]:
    """Tokenize text into words.
    
    Args:
        text: Input text
        remove_stopwords: Remove common stopwords
        
    Returns:
        List of tokens
    """
    if not text:
        return []
    
    # Tokenize
    tokens = word_tokenize(text.lower())
    
    # Remove punctuation
    tokens = [t for t in tokens if t not in string.punctuation]
    
    # Remove stopwords if requested
    if remove_stopwords:
        stop_words = set(stopwords.words('english'))
        tokens = [t for t in tokens if t not in stop_words]
    
    return tokens


def extract_keywords(text: str, min_length: int = 3) -> Set[str]:
    """Extract meaningful keywords from text.
    
    Args:
        text: Input text
        min_length: Minimum word length to consider
        
    Returns:
        Set of keywords
    """
    tokens = tokenize(text, remove_stopwords=True)
    keywords = {t for t in tokens if len(t) >= min_length}
    return keywords


def find_keywords_in_text(text: str, keywords: List[str], case_sensitive: bool = False) -> List[str]:
    """Find which keywords from a list appear in text.
    
    Args:
        text: Text to search in
        keywords: List of keywords to look for
        case_sensitive: Whether matching should be case-sensitive
        
    Returns:
        List of keywords found in text
    """
    if not text:
        return []
    
    if not case_sensitive:
        text = text.lower()
        keywords = [k.lower() for k in keywords]
    
    # Use word boundaries to avoid partial matches
    found = []
    for keyword in keywords:
        # Create pattern that matches whole words or phrases
        pattern = r'\b' + re.escape(keyword) + r'\b'
        if re.search(pattern, text, re.IGNORECASE if not case_sensitive else 0):
            found.append(keyword)
    
    return found


def extract_years_experience(text: str) -> List[int]:
    """Extract years of experience requirements from text.
    
    Args:
        text: Job description text
        
    Returns:
        List of years mentioned (e.g., "5+ years" returns [5])
    """
    if not text:
        return []
    
    years = []
    
    # Pattern 1: "X+ years" or "X - Y years"
    pattern1 = r'(\d+)\s*[\-\+]?\s*years?'
    matches1 = re.finditer(pattern1, text, re.IGNORECASE)
    for match in matches1:
        years.append(int(match.group(1)))
    
    # Pattern 2: "X to Y years"
    pattern2 = r'(\d+)\s+to\s+(\d+)\s+years?'
    matches2 = re.finditer(pattern2, text, re.IGNORECASE)
    for match in matches2:
        years.extend([int(match.group(1)), int(match.group(2))])
    
    return years


class TFIDFMatcher:
    """TF-IDF based text similarity matcher."""
    
    def __init__(self, max_features: int = 1000):
        """Initialize TF-IDF matcher.
        
        Args:
            max_features: Maximum number of features for TF-IDF
        """
        self.vectorizer = TfidfVectorizer(
            max_features=max_features,
            stop_words='english',
            lowercase=True,
            ngram_range=(1, 2)  # Unigrams and bigrams
        )
        self.profile_vector = None
        
    def fit_profile(self, profile_text: str):
        """Fit the vectorizer on the user's profile.
        
        Args:
            profile_text: User's profile/resume text
        """
        self.profile_vector = self.vectorizer.fit_transform([profile_text])
    
    def compute_similarity(self, job_description: str) -> float:
        """Compute cosine similarity between profile and job description.
        
        Args:
            job_description: Job description text
            
        Returns:
            Similarity score between 0 and 1
        """
        if self.profile_vector is None:
            raise ValueError("Must call fit_profile() first")
        
        if not job_description:
            return 0.0
        
        try:
            job_vector = self.vectorizer.transform([job_description])
            similarity = cosine_similarity(self.profile_vector, job_vector)[0][0]
            return float(similarity)
        except Exception:
            return 0.0
    
    def batch_compute_similarity(self, job_descriptions: List[str]) -> List[float]:
        """Compute similarities for multiple job descriptions.
        
        Args:
            job_descriptions: List of job description texts
            
        Returns:
            List of similarity scores
        """
        if self.profile_vector is None:
            raise ValueError("Must call fit_profile() first")
        
        if not job_descriptions:
            return []
        
        try:
            job_vectors = self.vectorizer.transform(job_descriptions)
            similarities = cosine_similarity(self.profile_vector, job_vectors)[0]
            return similarities.tolist()
        except Exception:
            return [0.0] * len(job_descriptions)


def compute_keyword_coverage(text: str, keywords: List[str]) -> dict:
    """Compute detailed keyword coverage statistics.
    
    Args:
        text: Text to analyze
        keywords: Keywords to look for
        
    Returns:
        Dictionary with coverage statistics
    """
    found = find_keywords_in_text(text, keywords)
    
    return {
        'total': len(keywords),
        'found': len(found),
        'coverage': len(found) / len(keywords) if keywords else 0.0,
        'matched_keywords': found,
        'missing_keywords': [k for k in keywords if k.lower() not in [f.lower() for f in found]]
    }


def highlight_keywords(text: str, keywords: List[str], max_length: int = 200) -> List[str]:
    """Extract text snippets around keywords for preview.
    
    Args:
        text: Full text
        keywords: Keywords to highlight around
        max_length: Maximum length of each snippet
        
    Returns:
        List of text snippets containing keywords
    """
    if not text or not keywords:
        return []
    
    snippets = []
    text_lower = text.lower()
    
    for keyword in keywords:
        keyword_lower = keyword.lower()
        pattern = r'\b' + re.escape(keyword_lower) + r'\b'
        
        for match in re.finditer(pattern, text_lower):
            start = max(0, match.start() - max_length // 2)
            end = min(len(text), match.end() + max_length // 2)
            
            snippet = text[start:end]
            if start > 0:
                snippet = '...' + snippet
            if end < len(text):
                snippet = snippet + '...'
            
            snippets.append(snippet.strip())
    
    return snippets[:5]  # Limit to 5 snippets
