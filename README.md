# Text-to-Video Generator

A web application that generates videos from text using OpenAI's DALL-E for image generation and text-to-speech for narration. Videos are automatically saved locally.

## Features

✨ **AI-Powered Generation**
- DALL-E 3 for image generation
- Text-to-Speech for narration
- Automatic video composition

📹 **Video Management**
- Generate multiple videos
- Download videos locally
- View all generated videos
- Delete videos

🎨 **User-Friendly Interface**
- Clean, modern web UI
- Real-time generation status
- Video list with management options

## Requirements

- Python 3.8+
- OpenAI API Key
- FFmpeg (for video processing)

## Setup Instructions

### 1. Clone/Extract Project

```bash
cd text-to-video
```

### 2. Install FFmpeg

**Windows (using Chocolatey):**
```bash
choco install ffmpeg
```

**Windows (Manual):**
- Download from: https://ffmpeg.org/download.html
- Add to PATH

**Mac:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt-get install ffmpeg
```

### 3. Create Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API Key

**Option 1: Using .env file (Recommended)**

Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=your_api_key_here
```

**Option 2: Set environment variable**

Windows:
```bash
set OPENAI_API_KEY=your_api_key_here
```

Mac/Linux:
```bash
export OPENAI_API_KEY=your_api_key_here
```

### 6. Run Application

```bash
cd app
python main.py
```

The application will start at `http://localhost:5000`

## Usage

1. **Open Web Interface**: Navigate to `http://localhost:5000`

2. **Create a Video**:
   - **Image Prompt**: Describe the image (e.g., "Sunset over mountains with golden sky")
   - **Description/Narration**: Enter text to be narrated (e.g., "This is a beautiful sunset over the mountains")
   - **Video Name** (Optional): Custom name for your video

3. **Generate**: Click "Generate Video" and wait for processing (2-5 minutes)

4. **Download**: Download or manage your videos

## Project Structure

```
text-to-video/
├── app/
│   ├── main.py              # Flask backend
│   └── video_generator.py   # Video generation logic
├── templates/
│   └── index.html           # Web UI
├── static/
│   ├── style.css            # Styling
│   └── script.js            # Frontend logic
├── videos/                  # Output videos directory
├── requirements.txt         # Python dependencies
├── .env.example            # Environment template
└── README.md               # This file
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Main web interface |
| POST | `/generate` | Generate a new video |
| GET | `/videos` | List all videos |
| GET | `/download/<filename>` | Download a video |
| DELETE | `/delete/<filename>` | Delete a video |

## Pricing

**OpenAI API Costs:**
- DALL-E 3: $0.080 per image (1024x1024)
- TTS: $0.015 per 1000 characters

**Example**: 
- 1 image + 300 char narration ≈ $0.09 per video

## Troubleshooting

**Issue: "FFmpeg not found"**
- Make sure FFmpeg is installed and added to PATH
- Restart terminal/IDE after installation

**Issue: "API key not configured"**
- Check `.env` file is in the correct location
- Verify API key is set correctly
- Restart the application

**Issue: "DALL-E rate limit"**
- OpenAI has rate limits
- Wait a few seconds before generating again

**Issue: "moviepy library issues"**
```bash
pip install --upgrade moviepy imageio imageio-ffmpeg
```

## Tips

- Use detailed, specific prompts for better image results
- Keep narration under 2 minutes for optimal video length
- Test with a short narration first
- Generated videos are saved in the `videos/` folder

## Limitations

- Video length is limited by audio length
- Image generation can take 10-20 seconds
- TTS voice cannot be customized (uses default)
- Maximum video duration: limited by API

## Security Notes

- Keep your API key secret
- Don't share `.env` file
- Input is validated server-side
- File paths are sanitized

## Future Enhancements

- Multiple narration voices (male/female, accents)
- Video transitions and effects
- Background music options
- Batch video generation
- Advanced editing features
- Video preview before download

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review OpenAI documentation
3. Check FFmpeg installation

## License

MIT License - Feel free to modify and use

## Credits

- OpenAI DALL-E 3 for image generation
- OpenAI TTS for text-to-speech
- MoviePy for video composition
- Flask for web framework
