import os
import sys
import traceback
from flask import Flask, render_template, request, jsonify, send_file
from pathlib import Path
from dotenv import load_dotenv
import requests
import subprocess
from datetime import datetime
from video_generator import TextToVideoGenerator

# Add parent directory to path
try:
    sys.path.insert(0, str(Path(__file__).parent.parent))
except:
    pass

# Load environment variables
try:
    load_dotenv()
except:
    print("Warning: Could not load .env file")

# Create Flask app with correct paths
try:
    app = Flask(
        __name__,
        template_folder=str(Path(__file__).parent.parent / 'templates'),
        static_folder=str(Path(__file__).parent.parent / 'static'),
        static_url_path='/static'
    )
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
except Exception as e:
    print(f"Error creating Flask app: {e}")
    traceback.print_exc()

# Initialize OpenAI (removed global client, now handled in TextToVideoGenerator)

# Ensure videos directory exists
try:
    videos_dir = Path(__file__).parent.parent / 'videos'
    videos_dir.mkdir(exist_ok=True)
except Exception as e:
    print(f"Warning: Could not create videos directory: {e}")

@app.route('/')
def index():
    try:
        return """
<!DOCTYPE html>
<html>
<head>
    <title>Text-to-Video Generator</title>
</head>
<body>
    <h1>🎬 Text-to-Video Generator</h1>
    <p>Server is working!</p>
    <form id="videoForm">
        <textarea id="textPrompt" placeholder="Image prompt" required></textarea><br>
        <textarea id="description" placeholder="Narration text" required></textarea><br>
        <input type="text" id="videoName" placeholder="Video name"><br>
        <button type="submit">Generate Video</button>
    </form>
    <div id="result"></div>
    <script>
        document.getElementById('videoForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const result = document.getElementById('result');
            result.innerHTML = 'Processing...';
            
            try {
                const response = await fetch('/generate', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        text_prompt: document.getElementById('textPrompt').value,
                        description: document.getElementById('description').value,
                        video_name: document.getElementById('videoName').value
                    })
                });
                const data = await response.json();
                result.innerHTML = data.success ? 
                    `<p>Success: ${data.message}</p><a href="/download/${data.video_name}">Download</a>` : 
                    `<p>Error: ${data.message}</p>`;
            } catch (error) {
                result.innerHTML = `<p>Error: ${error.message}</p>`;
            }
        });
    </script>
</body>
</html>
        """
    except Exception as e:
        return f"Error: {str(e)}", 500

@app.route('/test')
def test():
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key or api_key == 'your-api-key-here':
        return "❌ OpenAI API key not configured", 500
    
    try:
        from openai import OpenAI
        # Try to initialize without any extra parameters
        client = OpenAI(api_key=api_key)
        # Test the client with a simple request
        models = client.models.list()
        return f"✅ OpenAI API key configured correctly! Found {len(models.data)} models."
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        return f"❌ OpenAI API key error: {str(e)}\n\nDetails:\n{error_details}", 500

@app.route('/generate', methods=['POST'])
def generate_video():
    try:
        # Check if OpenAI API key is configured
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key or api_key == 'your-api-key-here':
            return jsonify({'success': False, 'message': 'OpenAI API key not configured. Please set OPENAI_API_KEY in .env file'}), 500
        
        data = request.json
        text_prompt = data.get('text_prompt', '').strip()
        description = data.get('description', '').strip()
        video_name = data.get('video_name', '').strip()
        
        if not text_prompt or not description:
            return jsonify({'success': False, 'message': 'Text prompt and description required'}), 400
        
        # Use absolute path for videos directory
        videos_dir = Path(__file__).parent.parent / 'videos'
        
        # Initialize video generator
        generator = TextToVideoGenerator(str(videos_dir))
        
        # Create video
        result = generator.create_video(text_prompt, description, video_name)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/videos')
def list_videos():
    try:
        videos_dir = Path(__file__).parent.parent / 'videos'
        videos = [
            {'name': v.name, 'size': v.stat().st_size}
            for v in sorted(videos_dir.glob('*.mp4'), key=lambda x: x.stat().st_mtime, reverse=True)
        ]
        return jsonify({'videos': videos})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download_video(filename):
    try:
        file_path = Path(__file__).parent.parent / 'videos' / filename
        if not file_path.exists():
            return jsonify({'error': 'Not found'}), 404
        return send_file(file_path, as_attachment=True)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/delete/<filename>', methods=['DELETE'])
def delete_video(filename):
    try:
        file_path = Path(__file__).parent.parent / 'videos' / filename
        if file_path.exists():
            file_path.unlink()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
