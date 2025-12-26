#!/bin/bash
# REAL TTS Generator - Generates actual audio files

INPUT_JSON="$1"
OUTPUT_DIR="$2"

echo "🔊 Generating REAL audio with gTTS..." >&2

./venv/bin/python3 - "$INPUT_JSON" "$OUTPUT_DIR" <<'PYTHON'
import sys
import json
import os
from gtts import gTTS

input_file = sys.argv[1]
output_dir = sys.argv[2]

os.makedirs(output_dir, exist_ok=True)

# Load summaries
with open(input_file) as f:
    data = json.load(f)

audio_files = []

for i, summary in enumerate(data['summaries'][:3]):
    try:
        # Generate audio
        tts = gTTS(text=summary['summary'], lang='en', slow=False)
        audio_path = os.path.join(output_dir, f'summary_{i}.mp3')
        tts.save(audio_path)
        
        audio_files.append({
            'title': summary['title'],
            'audio_file': audio_path,
            'text': summary['summary'][:100]
        })
        
        print(f"✓ Generated audio: summary_{i}.mp3", file=sys.stderr)
    
    except Exception as e:
        print(f"✗ TTS failed: {e}", file=sys.stderr)

result = {
    'success': True,
    'audio_files': audio_files,
    'total': len(audio_files),
    'output_directory': output_dir
}

output_json = os.path.join(output_dir, 'audio_manifest.json')
with open(output_json, 'w') as f:
    json.dump(result, f, indent=2)

print(f"✓ Generated {len(audio_files)} audio files", file=sys.stderr)
PYTHON

exit $?
