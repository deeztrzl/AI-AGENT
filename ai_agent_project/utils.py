import re
from typing import List

def clean_text(text: str) -> str:
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text


def sentence_split(text: str) -> List[str]:
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    sentences = [s.strip() for s in sentences if s.strip()]
    
    merged_sentences = []
    for i, sentence in enumerate(sentences):
        if i == 0 or len(sentence) > 10:
            merged_sentences.append(sentence)
        else:
            if merged_sentences:
                merged_sentences[-1] += " " + sentence
            else:
                merged_sentences.append(sentence)
    
    return merged_sentences


def word_split(text: str) -> List[str]:
    text = text.lower()
    
    words = re.findall(r'\b[a-z0-9]+\b', text)
    
    stopwords = {
        'yang', 'di', 'ke', 'dari', 'dan', 'atau', 'untuk', 'dengan',
        'oleh', 'adalah', 'ini', 'itu', 'ada', 'satu', 'dua', 'tiga',
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to',
        'for', 'of', 'was', 'were', 'is', 'be', 'have', 'has', 'do',
        'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might'
    }
    
    words = [w for w in words if w not in stopwords and len(w) > 2]
    
    return words


def extract_file_path(text: str) -> str:
    patterns = [
        r'[A-Za-z]:\\(?:[^\\/:*?"<>|\n]+\\)*[^\\/:*?"<>|\n]+\.[a-zA-Z]{2,4}',
        r'/(?:[^/\n]+/)*[^\s/\n]+\.[a-zA-Z]{2,4}',
        r'(?:^|\s)([A-Za-z0-9][A-Za-z0-9\-_.]*\.[a-zA-Z]{2,4})(?:\s|$)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            if pattern == patterns[2]:
                path = match.group(1).strip()
            else:
                path = match.group(0).strip()
            
            path = path.strip('.,;:"\'')
            
            if path and '.' in path and len(path) < 260:
                return path
    
    return ""


def format_output(title: str, content: str, width: int = 60) -> str:
    line = "═" * width
    output = f"\n{line}\n"
    output += f"  {title}\n"
    output += f"{line}\n"
    output += f"{content}\n"
    output += f"{line}\n"
    
    return output
