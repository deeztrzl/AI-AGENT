"""
Custom Tools Module
Berisi semua fungsi tools untuk file processing dan analisis
"""

import os
import re
from typing import List, Dict
from utils import clean_text, sentence_split, word_split

def read_file(file_path: str) -> str:
    file_path = os.path.normpath(file_path)
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File tidak ditemukan: {file_path}")
    
    file_ext = os.path.splitext(file_path)[1].lower()
    
    try:
        if file_ext == '.txt':
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        
        elif file_ext == '.pdf':
            try:
                import PyPDF2
                with open(file_path, 'rb') as f:
                    reader = PyPDF2.PdfReader(f)
                    text = ""
                    for page in reader.pages:
                        text += page.extract_text()
                    return text
            except ImportError:
                return "[*] PyPDF2 tidak terinstall. Install dengan: pip install PyPDF2\n\nFile type .pdf tidak bisa dibaca. Silakan gunakan file .txt"
        
        elif file_ext == '.docx':
            try:
                from docx import Document
                doc = Document(file_path)
                text = ""
                for para in doc.paragraphs:
                    text += para.text + "\n"
                return text
            except ImportError:
                return "[*] python-docx tidak terinstall. Install dengan: pip install python-docx\n\nFile type .docx tidak bisa dibaca. Silakan gunakan file .txt"
        
        else:
            raise ValueError(f"Format file tidak didukung: {file_ext}")
    
    except Exception as e:
        raise Exception(f"Error membaca file: {str(e)}")


def summarize_text(text: str, ratio: float = 0.15) -> str:
    text = clean_text(text)
    
    if not text or len(text) < 50:
        return text
    
    sentences = sentence_split(text)
    
    if len(sentences) < 2:
        return text
    
    words = word_split(text)
    word_freq = {}
    
    for word in words:
        word_freq[word] = word_freq.get(word, 0) + 1
    
    # Normalize word frequencies
    max_freq = max(word_freq.values()) if word_freq else 1
    for word in word_freq:
        word_freq[word] = word_freq[word] / max_freq
    
    # Score sentences
    sentence_scores = {}
    for i, sentence in enumerate(sentences):
        words_in_sentence = word_split(sentence)
        score = sum(word_freq.get(word, 0) for word in words_in_sentence)
        sentence_scores[i] = score
    
    # Get top sentences
    num_sentences = max(1, int(len(sentences) * ratio))
    top_sentence_indices = sorted(sentence_scores, key=sentence_scores.get, reverse=True)[:num_sentences]
    top_sentence_indices.sort()  # Maintain original order
    
    summary = " ".join([sentences[i] for i in top_sentence_indices])
    return summary


def extract_keywords(text: str, num_keywords: int = 10) -> List[str]:
    text = clean_text(text)
    
    if not text:
        return []
    
    words = word_split(text)
    
    if not words:
        return []
    
    # Calculate word frequency
    word_freq = {}
    for word in words:
        if len(word) > 3:  # Filter kata pendek
            word_freq[word] = word_freq.get(word, 0) + 1
    
    # Sort by frequency
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    
    # Get top keywords
    keywords = [word for word, freq in sorted_words[:num_keywords]]
    
    return keywords


def file_statistics(text: str) -> Dict:
    text = clean_text(text)
    
    words = word_split(text)
    word_count = len(words)
    
    # Paragraph count
    paragraphs = text.split('\n\n')
    paragraph_count = len([p for p in paragraphs if p.strip()])
    
    # Sentence statistics
    sentences = sentence_split(text)
    sentence_count = len(sentences)
    
    # Reading time (rata-rata 200 kata per menit)
    reading_time = max(1, word_count // 200)
    
    # Longest sentence
    longest_sentence = max(sentences, key=len) if sentences else "N/A"
    
    return {
        "word_count": word_count,
        "paragraph_count": paragraph_count,
        "sentence_count": sentence_count,
        "reading_time": reading_time,
        "longest_sentence": longest_sentence,
        "character_count": len(text)
    }


def search_in_file(keyword: str, text: str) -> List[str]:
    text = clean_text(text)
    keyword = clean_text(keyword).lower()
    
    if not keyword or not text:
        return []
    
    sentences = sentence_split(text)
    
    results = []
    for sentence in sentences:
        if keyword in sentence.lower():
            results.append(sentence)
    
    return results[:10]
