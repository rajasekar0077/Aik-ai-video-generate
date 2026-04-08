import os
import subprocess
from datetime import datetime
from pathlib import Path
import requests
from openai import OpenAI

class TextToVideoGenerator:
    def __init__(self, output_dir='videos'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        # Initialize OpenAI client
        api_key = os.getenv('OPENAI_API_KEY')
        if api_key:
            self.client = OpenAI(api_key=api_key)
        else:
            self.client = None
    
    def generate_speech(self, text, filename):
        """Generate speech from text using OpenAI TTS"""
        if not self.client:
            raise Exception("OpenAI client not initialized. Check your API key.")
        
        try:
            speech_file_path = self.output_dir / f"{filename}_audio.mp3"
            
            response = self.client.audio.speech.create(
                model="tts-1",
                voice="alloy",
                input=text
            )
            
            response.stream_to_file(speech_file_path)
            return str(speech_file_path)
        except Exception as e:
            raise Exception(f"Error generating speech: {str(e)}")
    
    def generate_image(self, prompt, filename):
        """Generate image using DALL-E"""
        if not self.client:
            raise Exception("OpenAI client not initialized. Check your API key.")
        
        try:
            response = self.client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size="1024x1024",
                n=1,
                quality="standard"
            )
            
            image_url = response.data[0].url
            image_response = requests.get(image_url)
            
            if image_response.status_code == 200:
                image_path = self.output_dir / f"{filename}_image.png"
                with open(image_path, 'wb') as f:
                    f.write(image_response.content)
                return str(image_path)
            else:
                raise Exception("Failed to download image")
        except Exception as e:
            raise Exception(f"Error generating image: {str(e)}")
    
    def create_text_image(self, text, filename, duration=3):
        """Create text file info (no image generation needed)"""
        try:
            info_path = self.output_dir / f"{filename}_info.txt"
            with open(info_path, 'w') as f:
                f.write(f"Video: {filename}\n")
                f.write(f"Text: {text}\n")
                f.write(f"Duration: {duration}s\n")
            return str(info_path)
        except Exception as e:
            raise Exception(f"Error creating info: {str(e)}")
    
    def create_video(self, text_prompt, description, video_name=None):
        """Create video from text prompt"""
        try:
            if not video_name:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                video_name = f"video_{timestamp}"
            
            # Step 1: Generate speech
            print(f"Generating speech...")
            audio_path = self.generate_speech(description, video_name)
            
            # Step 2: Generate image
            print(f"Generating image from prompt...")
            image_path = self.generate_image(text_prompt, video_name)
            
            # Step 3: Try to create video with FFmpeg, fallback to basic files
            print(f"Creating video...")
            output_path = self.output_dir / f"{video_name}.mp4"
            
            # Check if FFmpeg is available
            ffmpeg_available = False
            try:
                subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True, timeout=5)
                ffmpeg_available = True
            except:
                print("FFmpeg not available, creating basic video files instead")
            
            if ffmpeg_available:
                # FFmpeg command to create video from image and audio
                cmd = [
                    'ffmpeg',
                    '-loop', '1',
                    '-i', image_path,
                    '-i', audio_path,
                    '-c:v', 'libx264',
                    '-c:a', 'aac',
                    '-shortest',
                    '-pix_fmt', 'yuv420p',
                    '-y',
                    str(output_path)
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
                
                if result.returncode != 0:
                    raise Exception(f"FFmpeg error: {result.stderr}")
                
                # Get duration of audio
                duration_cmd = [
                    'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                    '-of', 'default=noprint_wrappers=1:nokey=1:noprint_wrappers=1',
                    audio_path
                ]
                
                try:
                    duration_result = subprocess.run(duration_cmd, capture_output=True, text=True, timeout=10)
                    duration = float(duration_result.stdout.strip()) if duration_result.stdout else 0
                except:
                    duration = 0
                
                return {
                    'success': True,
                    'video_path': str(output_path),
                    'video_name': f"{video_name}.mp4",
                    'duration': duration,
                    'message': f"Video created successfully: {video_name}.mp4"
                }
            else:
                # Fallback: Create a zip file with image and audio
                import zipfile
                
                zip_path = self.output_dir / f"{video_name}.zip"
                with zipfile.ZipFile(zip_path, 'w') as zipf:
                    zipf.write(image_path, f"{video_name}_image.png")
                    zipf.write(audio_path, f"{video_name}_audio.mp3")
                
                return {
                    'success': True,
                    'video_path': str(zip_path),
                    'video_name': f"{video_name}.zip",
                    'duration': 0,
                    'message': f"Created media files (FFmpeg not available): {video_name}.zip. Install FFmpeg for full video creation."
                }
        except Exception as e:
            return {
                'success': False,
                'message': f"Error creating video: {str(e)}"
            }
