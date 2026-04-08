import os
import sys
from flask import Flask, render_template, request, jsonify, send_file
from pathlib import Path
from dotenv import load_dotenv
from video_generator import TextToVideoGenerator

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max

# Initialize video generator
video_gen = TextToVideoGenerator(output_dir='../videos')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate_video():
    try:
        data = request.json
        text_prompt = data.get('text_prompt', '').strip()
        description = data.get('description', '').strip()
        video_name = data.get('video_name', '').strip()
        
        # Validation
        if not text_prompt:
            return jsonify({'success': False, 'message': 'Text prompt is required'}), 400
        
        if not description:
            return jsonify({'success': False, 'message': 'Description is required'}), 400
        
        # Check API key
        if not os.getenv('OPENAI_API_KEY'):
            return jsonify({'success': False, 'message': 'OpenAI API key not configured'}), 500
        
        # Generate video
        result = video_gen.create_video(text_prompt, description, video_name)
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500

@app.route('/download/<filename>')
def download_video(filename):
    try:
        file_path = Path('../videos') / filename
        
        if not file_path.exists():
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(file_path, as_attachment=True, download_name=filename)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/videos')
def list_videos():
    try:
        videos_dir = Path('../videos')
        videos = []
        
        for video_file in videos_dir.glob('*.mp4'):
            videos.append({
                'name': video_file.name,
                'size': video_file.stat().st_size,
                'created': video_file.stat().st_ctime
            })
        
        return jsonify({'videos': sorted(videos, key=lambda x: x['created'], reverse=True)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/delete/<filename>', methods=['DELETE'])
def delete_video(filename):
    try:
        file_path = Path('../videos') / filename
        
        if not file_path.exists():
            return jsonify({'error': 'File not found'}), 404
        
        # Security check - ensure file is in videos directory
        if not str(file_path.resolve()).startswith(str(Path('../videos').resolve())):
            return jsonify({'error': 'Invalid file path'}), 403
        
        file_path.unlink()
        return jsonify({'success': True, 'message': f'{filename} deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Server error'}), 500

if __name__ == '__main__':
    # Verify output directory exists
    Path('../videos').mkdir(exist_ok=True)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
