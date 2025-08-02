# Video Subtitle Translator

A powerful web application that can extract, generate, and translate subtitles from videos across multiple platforms including YouTube, Facebook, TikTok, Instagram, Twitter, Vimeo, and more.

## Features

🎥 **Multi-Platform Support**
- YouTube, Facebook, TikTok, Douyin, Instagram, Twitter, Vimeo
- Automatic video downloading from URLs
- Support for various video formats

🎵 **Audio Processing**
- Automatic audio extraction from video files
- High-quality audio processing with FFmpeg
- Optimized for speech recognition

🗣️ **Speech Recognition**
- Powered by OpenAI Whisper for accurate transcription
- Automatic language detection
- Support for 50+ languages
- High accuracy even with background noise

📝 **Subtitle Generation**
- Automatic SRT subtitle file generation
- Precise timing synchronization
- Professional subtitle formatting

🌍 **Translation**
- Google Translate integration
- Support for 100+ languages
- Maintains subtitle timing and formatting
- Batch translation for efficiency

🎨 **Modern Web Interface**
- Responsive design for all devices
- Real-time progress tracking
- Intuitive user experience
- Beautiful gradient UI with animations

## Installation

### Prerequisites

1. **Python 3.8+**
2. **FFmpeg** - Required for audio/video processing
   - Windows: Download from [https://ffmpeg.org/download.html](https://ffmpeg.org/download.html)
   - Add FFmpeg to your system PATH

### Setup

1. **Clone or download the project**
   ```bash
   git clone <repository-url>
   cd TranslatorSubstitute
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   # source venv/bin/activate  # On Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install PyTorch with CUDA support (optional, for faster processing)**
   ```bash
   # For CUDA 11.8
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Open your browser**
   Navigate to `http://localhost:5000`

## Usage

### Basic Usage

1. **Enter Video URL**
   - Paste any supported video URL
   - Supported platforms: YouTube, Facebook, TikTok, Instagram, Twitter, Vimeo, etc.

2. **Select Languages**
   - Source Language: Leave as "Auto-detect" for best results
   - Target Language: Choose your desired translation language

3. **Process Video**
   - Click "Process Video" button
   - Monitor real-time progress
   - Wait for completion (usually 2-5 minutes depending on video length)

4. **Download Results**
   - Download original subtitles (in detected language)
   - Download translated subtitles (in target language)

### Advanced Features

- **Language Detection**: Automatically detects the spoken language in videos
- **Batch Processing**: Process multiple videos by running multiple instances
- **High Accuracy**: Uses state-of-the-art AI models for transcription and translation
- **Format Support**: Generates standard SRT subtitle files compatible with all video players

## Supported Platforms

- ✅ YouTube (youtube.com, youtu.be)
- ✅ Facebook (facebook.com, fb.watch)
- ✅ TikTok (tiktok.com)
- ✅ Douyin (douyin.com)
- ✅ Instagram (instagram.com)
- ✅ Twitter (twitter.com)
- ✅ Vimeo (vimeo.com)
- ✅ Dailymotion (dailymotion.com)
- ✅ And many more supported by yt-dlp

## Supported Languages

### Speech Recognition (Whisper)
- English, Spanish, French, German, Italian, Portuguese, Russian
- Japanese, Korean, Chinese (Mandarin), Arabic, Hindi
- Thai, Vietnamese, Dutch, Swedish, Danish, Norwegian, Finnish
- And 30+ more languages

### Translation (Google Translate)
- 100+ languages supported
- Automatic language detection
- High-quality neural machine translation

## Technical Architecture

### Backend (Flask)
- **Video Download**: yt-dlp for multi-platform video downloading
- **Audio Processing**: FFmpeg for audio extraction and conversion
- **Speech Recognition**: OpenAI Whisper for transcription
- **Translation**: Google Translate API for subtitle translation
- **Async Processing**: Background task processing with progress tracking

### Frontend
- **Modern UI**: Bootstrap 5 with custom CSS
- **Real-time Updates**: AJAX polling for progress tracking
- **Responsive Design**: Works on desktop, tablet, and mobile
- **User Experience**: Intuitive workflow with clear feedback

## API Endpoints

- `POST /api/process` - Start video processing
- `GET /api/status/<task_id>` - Check processing status
- `GET /api/download/<task_id>/<file_type>` - Download subtitle files
- `GET /api/languages` - Get supported languages

## Configuration

### Environment Variables

Create a `.env` file for custom configuration:

```env
# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True

# Whisper Model (base, small, medium, large)
WHISPER_MODEL=base

# Translation Service
TRANSLATION_SERVICE=google

# File Storage
TEMP_DIR=/tmp/video_processing
```

### Performance Tuning

- **GPU Acceleration**: Install CUDA-enabled PyTorch for faster Whisper processing
- **Model Selection**: Use larger Whisper models (medium, large) for better accuracy
- **Memory Management**: Adjust batch sizes based on available RAM

## Troubleshooting

### Common Issues

1. **FFmpeg not found**
   - Install FFmpeg and add to system PATH
   - Restart terminal/command prompt after installation

2. **Video download fails**
   - Check if the video URL is accessible
   - Some platforms may have restrictions
   - Try with a different video

3. **Slow processing**
   - Install CUDA-enabled PyTorch for GPU acceleration
   - Use smaller Whisper model for faster processing
   - Ensure sufficient RAM (4GB+ recommended)

4. **Translation errors**
   - Check internet connection
   - Google Translate may have rate limits
   - Try again after a few minutes

### Performance Tips

- Use GPU acceleration when available
- Close other applications to free up memory
- Use shorter videos for testing
- Ensure stable internet connection

## Contributing

Contributions are welcome! Please feel free to submit issues, feature requests, or pull requests.

### Development Setup

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Acknowledgments

- **OpenAI Whisper** - For excellent speech recognition
- **yt-dlp** - For robust video downloading
- **FFmpeg** - For audio/video processing
- **Google Translate** - For translation services
- **Bootstrap** - For beautiful UI components

## Support

If you encounter any issues or have questions:

1. Check the troubleshooting section
2. Search existing issues
3. Create a new issue with detailed information
4. Include error messages and system information

---

**Enjoy creating multilingual subtitles for your videos! 🎬🌍**