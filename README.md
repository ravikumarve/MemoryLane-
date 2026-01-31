# Offline Memory Retrieval System

A simple Python application that searches through transcribed audio memories and either plays the original audio or generates personality-based responses using local AI.

## Features

- 🔍 **Semantic Search**: Find relevant memories using AI-powered similarity matching
- 🔊 **Audio Playback**: Plays original audio files for strong matches
- 🤖 **Local AI Responses**: Generates text responses using Ollama (Phi-3) when no strong match exists
- 💾 **Fully Offline**: No internet required after initial setup
- ⚡ **Fast**: Caches embeddings for quick subsequent searches

## Requirements

- Python 3.8 or higher
- Old laptop with at least 4GB RAM (8GB recommended)
- Ollama installed locally

## Installation

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

**Note**: The first time you run the app, it will download the `all-MiniLM-L6-v2` model (~80MB) for semantic search. This happens automatically and only once.

### Step 2: Install Ollama

Download and install Ollama from: https://ollama.ai

After installing, download the Phi-3 model:

```bash
ollama pull phi3
```

### Step 3: Install Audio Player (Linux only)

On Linux, install one of these audio players:

```bash
# Option 1: mpg123 (recommended)
sudo apt-get install mpg123

# Option 2: ffmpeg
sudo apt-get install ffmpeg

# Option 3: sox
sudo apt-get install sox
```

On macOS and Windows, audio playback works out of the box.

## Folder Structure

Create a folder for your memories with this structure:

```
memories/
├── conversation_2024_01_15.txt
├── conversation_2024_01_15.mp3
├── story_about_childhood.txt
├── story_about_childhood.wav
├── family_dinner.txt
└── family_dinner.m4a
```

**Rules**:
- Each transcript must be a `.txt` file
- Corresponding audio files should have the same name with extension: `.mp3`, `.wav`, `.m4a`, or `.ogg`
- Audio files are optional but recommended for the full experience

## Usage

### Step 1: Start Ollama (in a separate terminal)

```bash
ollama serve
```

Keep this running in the background.

### Step 2: Run the Memory App

```bash
python memory_app.py
```

### Step 3: Query Your Memories

```
Enter path to memories folder (or press Enter for 'memories'): 
[Press Enter to use default 'memories' folder]

💭 Your question: What did we talk about at the family dinner?
```

## How It Works

1. **Loads your transcripts**: Reads all `.txt` files from the memories folder
2. **Creates embeddings**: Converts transcripts into numerical vectors (cached for speed)
3. **Semantic search**: When you ask a question, finds the most relevant memories
4. **Decision point**:
   - **High similarity** (≥0.3) + audio exists → Plays original audio
   - **Low similarity** or no audio → Generates text response using Ollama

## Customization

### Adjust Similarity Threshold

Edit `memory_app.py` and change this line (around line 225):

```python
SIMILARITY_THRESHOLD = 0.3  # Higher = stricter matching (0-1 scale)
```

- `0.5` = Very strict (only very close matches play audio)
- `0.3` = Balanced (default)
- `0.2` = Relaxed (more matches play audio)

### Change AI Model

To use a different Ollama model, edit line 123 in `memory_app.py`:

```python
'model': 'phi3',  # Try: 'llama2', 'mistral', 'gemma', etc.
```

Then download the model: `ollama pull <model_name>`

## Troubleshooting

### "Cannot connect to Ollama"
- Make sure `ollama serve` is running in another terminal
- Check that Ollama is installed: `ollama --version`

### "No audio player found"
- Install mpg123 (Linux): `sudo apt-get install mpg123`
- Or check the audio file path is correct

### Embeddings are slow
- This happens only the first time
- Subsequent runs use cached embeddings (instant)

### Out of memory errors
- Try with fewer/shorter transcript files
- Reduce context in line 113: change `[:500]` to `[:200]`

## Performance Tips

For an old laptop:
- Keep transcript files under 1000 words each
- Use Phi-3 (smallest good model for Ollama)
- Close other applications while running
- The embedding cache file speeds up subsequent runs significantly

## Example Transcript Format

```
conversation_2024_01_15.txt:

We had dinner at the old Italian restaurant downtown. Uncle Joe told 
his famous story about the time he accidentally locked himself in 
the walk-in freezer. Everyone was laughing so hard. Mom made her 
special tiramisu for dessert, and it was absolutely delicious.
```

## Privacy Note

This system is 100% offline and private:
- All processing happens on your laptop
- No data is sent to the internet
- Embeddings and responses are generated locally

## License

Free to use and modify as needed.
