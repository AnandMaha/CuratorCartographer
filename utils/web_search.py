from duckduckgo_search import DDGS
import re
import nltk
from nltk.tag import pos_tag
from nltk.tokenize import word_tokenize

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('taggers/averaged_perceptron_tagger')
except LookupError:
    nltk.download('averaged_perceptron_tagger')

class WebSearcher:
    def __init__(self):
        self.ddgs = DDGS()
    
    def search(self, query, max_results=3):
        """Search the web for information"""
        try:
            results = []
            for result in self.ddgs.text(query, max_results=max_results):
                results.append(result)
            return results
        except Exception as e:
            print(f"Search error: {e}")
            return []
    
    def extract_key_concepts(self, text, existing_nodes):
        """Extract potential new concepts from text using NLTK"""
        try:
            # Tokenize and tag parts of speech
            tokens = word_tokenize(text)
            tagged = pos_tag(tokens)
            
            # Extract proper nouns and nouns
            concepts = []
            for word, pos in tagged:
                if pos in ['NNP', 'NN', 'NNS'] and len(word) > 3:
                    # Clean the word
                    clean_word = re.sub(r'[^a-zA-Z]', '', word).lower()
                    if len(clean_word) > 3 and clean_word not in existing_nodes:
                        concepts.append(clean_word)
            
            return list(set(concepts))[:8]  # Return top 8 unique concepts
        except Exception as e:
            print(f"Concept extraction error: {e}")
            return []