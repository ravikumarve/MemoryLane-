#!/usr/bin/env python3
"""
Offline Memory Retrieval System
A simple app that searches transcribed memories and plays audio or generates responses
"""

import os
import json
import pickle
from pathlib import Path
from typing import List, Tuple, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
import requests
import subprocess
import sys

class MemoryRetriever:
    def __init__(self, memories_folder: str, cache_file: str = "embeddings_cache.pkl"):
        self.memories_folder = Path(memories_folder)
        self.cache_file = Path(cache_file)
        self.model = SentenceTransformer('all-MiniLM-L6-v2')  # Small, fast, offline model
        self.memories = []
        self.embeddings = None
        
        # Load or create embeddings
        self._load_memories()
    
    def _load_memories(self):
        """Load transcripts and create/load embeddings"""
        print("Loading memories...")
        
        # Find all transcript files
        transcript_files = list(self.memories_folder.glob("*.txt"))
        
        if not transcript_files:
            print(f"No .txt files found in {self.memories_folder}")
            return
        
        # Check if we have cached embeddings
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'rb') as f:
                    cache = pickle.load(f)
                    if cache['files'] == [str(f) for f in transcript_files]:
                        print("Loading cached embeddings...")
                        self.memories = cache['memories']
                        self.embeddings = cache['embeddings']
                        print(f"Loaded {len(self.memories)} memories from cache")
                        return
            except Exception as e:
                print(f"Cache load failed: {e}, rebuilding...")
        
        # Load transcripts and create embeddings
        for txt_file in transcript_files:
            with open(txt_file, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            # Find corresponding audio file
            audio_file = None
            for ext in ['.mp3', '.wav', '.m4a', '.ogg']:
                potential_audio = txt_file.with_suffix(ext)
                if potential_audio.exists():
                    audio_file = potential_audio
                    break
            
            self.memories.append({
                'transcript': content,
                'audio_file': str(audio_file) if audio_file else None,
                'filename': txt_file.name
            })
        
        if not self.memories:
            print("No memories loaded!")
            return
        
        # Create embeddings
        print("Creating embeddings (this may take a moment)...")
        texts = [m['transcript'] for m in self.memories]
        self.embeddings = self.model.encode(texts, show_progress_bar=True)
        
        # Cache the results
        with open(self.cache_file, 'wb') as f:
            pickle.dump({
                'files': [str(f) for f in transcript_files],
                'memories': self.memories,
                'embeddings': self.embeddings
            }, f)
        
        print(f"Loaded {len(self.memories)} memories")
    
    def search(self, query: str, top_k: int = 3) -> List[Tuple[dict, float]]:
        """Search for most relevant memories using semantic similarity"""
        if not self.memories:
            return []
        
        # Encode query
        query_embedding = self.model.encode([query])[0]
        
        # Calculate cosine similarity
        similarities = np.dot(self.embeddings, query_embedding) / (
            np.linalg.norm(self.embeddings, axis=1) * np.linalg.norm(query_embedding)
        )
        
        # Get top results
        top_indices = np.argsort(similarities)[-top_k:][::-1]
        results = [(self.memories[i], similarities[i]) for i in top_indices]
        
        return results
    
    def play_audio(self, audio_path: str):
        """Play audio file using system player"""
        if not audio_path or not os.path.exists(audio_path):
            print("Audio file not found")
            return
        
        print(f"\n🔊 Playing: {Path(audio_path).name}")
        
        # Try different audio players based on OS
        players = []
        if sys.platform == "darwin":  # macOS
            players = [["afplay", audio_path]]
        elif sys.platform == "win32":  # Windows
            players = [["start", "", audio_path]]
        else:  # Linux
            players = [
                ["mpg123", audio_path],
                ["ffplay", "-nodisp", "-autoexit", audio_path],
                ["play", audio_path],
                ["aplay", audio_path]
            ]
        
        for player_cmd in players:
            try:
                subprocess.run(player_cmd, check=True, 
                             stdout=subprocess.DEVNULL, 
                             stderr=subprocess.DEVNULL)
                return
            except (subprocess.CalledProcessError, FileNotFoundError):
                continue
        
        print("⚠️  No audio player found. Install mpg123, ffmpeg, or sox")
        print(f"   Audio file: {audio_path}")
    
    def generate_response(self, query: str, context_memories: List[dict]) -> str:
        """Generate response using Ollama with context from memories"""
        # Prepare context from memories
        context = "\n\n".join([
            f"Memory {i+1}:\n{m['transcript'][:500]}"  # Limit context size
            for i, m in enumerate(context_memories[:3])
        ])
        
        # Create prompt
        prompt = f"""You are responding as the person whose memories are provided below. Answer the question in their voice and personality based on these memories.

Memories:
{context}

Question: {query}

Answer naturally as if you are the person from the memories:"""
        
        # Call Ollama API
        try:
            response = requests.post(
                'http://localhost:11434/api/generate',
                json={
                    'model': 'phi3',
                    'prompt': prompt,
                    'stream': False
                },
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json()['response']
            else:
                return f"Error: Ollama returned status {response.status_code}"
        
        except requests.exceptions.ConnectionError:
            return "⚠️  Cannot connect to Ollama. Make sure it's running: ollama serve"
        except Exception as e:
            return f"Error generating response: {e}"


def main():
    print("=" * 60)
    print("  Offline Memory Retrieval System")
    print("=" * 60)
    
    # Get memories folder
    memories_folder = input("\nEnter path to memories folder (or press Enter for 'memories'): ").strip()
    if not memories_folder:
        memories_folder = "memories"
    
    if not os.path.exists(memories_folder):
        print(f"\n⚠️  Folder not found: {memories_folder}")
        print("Creating example folder structure...")
        os.makedirs(memories_folder, exist_ok=True)
        
        # Create example file
        example_path = Path(memories_folder) / "example_memory.txt"
        with open(example_path, 'w') as f:
            f.write("This is an example memory transcript. Replace this with your actual transcribed audio files.")
        
        print(f"Created: {example_path}")
        print("\nAdd your .txt transcript files and corresponding audio files to this folder,")
        print("then run the program again.")
        return
    
    # Initialize retriever
    retriever = MemoryRetriever(memories_folder)
    
    if not retriever.memories:
        print("\nNo memories found! Add .txt files to the memories folder.")
        return
    
    print("\n" + "=" * 60)
    print("Ready! Type your questions (or 'quit' to exit)")
    print("=" * 60)
    
    # Set similarity threshold
    SIMILARITY_THRESHOLD = 0.3  # Adjust this (0-1) based on your needs
    
    while True:
        print("\n" + "-" * 60)
        query = input("\n💭 Your question: ").strip()
        
        if query.lower() in ['quit', 'exit', 'q']:
            print("\nGoodbye!")
            break
        
        if not query:
            continue
        
        # Search for relevant memories
        results = retriever.search(query, top_k=3)
        
        if not results:
            print("No memories found.")
            continue
        
        best_match, best_score = results[0]
        
        print(f"\n📊 Best match score: {best_score:.3f}")
        print(f"   From: {best_match['filename']}")
        
        # If strong match, play audio
        if best_score >= SIMILARITY_THRESHOLD and best_match['audio_file']:
            print(f"\n✓ Strong match found!")
            print(f"\nTranscript preview:")
            print("-" * 60)
            print(best_match['transcript'][:300] + "..." if len(best_match['transcript']) > 300 else best_match['transcript'])
            print("-" * 60)
            
            response = input("\n▶️  Play audio? (y/n): ").strip().lower()
            if response == 'y':
                retriever.play_audio(best_match['audio_file'])
        
        # If weak match or no audio, generate text response
        else:
            if best_score < SIMILARITY_THRESHOLD:
                print(f"\n⚠️  No strong match (threshold: {SIMILARITY_THRESHOLD:.3f})")
            else:
                print("\n⚠️  No audio file found for best match")
            
            print("\n🤖 Generating response based on personality in transcripts...")
            
            context_memories = [r[0] for r in results]
            response = retriever.generate_response(query, context_memories)
            
            print("\n" + "=" * 60)
            print(response)
            print("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nGoodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
