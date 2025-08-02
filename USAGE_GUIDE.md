# Video Subtitle Translator - Usage Guide

## Quick Start

1. **Start the Application**
   ```bash
   # Option 1: Use the startup script (Windows)
   start.bat
   
   # Option 2: Manual start
   python app.py
   ```

2. **Open Your Browser**
   Navigate to: `http://localhost:5000`

3. **Process Your First Video**
   - Paste a video URL (YouTube, TikTok, Facebook, etc.)
   - Select target language
   - Click "Process Video"
   - Wait for completion
   - Download your subtitles!

## Supported Video Platforms

### ✅ Fully Supported
- **YouTube** (youtube.com, youtu.be)
- **Facebook** (facebook.com, fb.watch)
- **TikTok** (tiktok.com)
- **Instagram** (instagram.com)
- **Twitter** (twitter.com)
- **Vimeo** (vimeo.com)
- **Dailymotion** (dailymotion.com)

### 🔄 Platform-Specific Notes
- **Douyin**: Supported but may require VPN in some regions
- **Private Videos**: Must be publicly accessible
- **Live Streams**: Not supported (use recorded videos)

## Language Support

### Speech Recognition (Input)
The app can detect and transcribe speech in 50+ languages including:
- English, Spanish, French, German, Italian
- Japanese, Korean, Chinese (Mandarin)
- Arabic, Hindi, Portuguese, Russian
- And many more...

### Translation (Output)
Translate to 100+ languages including:
- All major world languages
- Regional dialects and variants
- Technical and specialized terminology

## Step-by-Step Tutorial

### Example 1: YouTube Video to Spanish Subtitles

1. **Get Video URL**
   ```
   https://www.youtube.com/watch?v=dQw4w9WgXcQ
   ```

2. **Enter Details**
   - Video URL: `https://www.youtube.com/watch?v=dQw4w9WgXcQ`
   - Source Language: `Auto-detect` (recommended)
   - Target Language: `Spanish`

3. **Monitor Progress**
   - Downloading video... (10%)
   - Extracting audio... (30%)
   - Transcribing speech... (50%)
   - Generating subtitles... (70%)
   - Translating... (85%)
   - Complete! (100%)

4. **Download Results**
   - Original subtitles (detected language)
   - Translated subtitles (Spanish)

### Example 2: TikTok Video to Multiple Languages

1. **Process Once**
   ```
   URL: https://www.tiktok.com/@user/video/123456789
   Target: French
   ```

2. **Process Again for Different Language**
   ```
   Same URL
   Target: German
   ```

3. **Result**: Multiple subtitle files for the same video

## Advanced Features

### Auto-Language Detection
- Leave "Source Language" as "Auto-detect"
- Whisper AI automatically identifies the spoken language
- Works with mixed-language content

### Subtitle Quality
- **Tiny Model**: Fastest, basic accuracy
- **Base Model**: Good balance (default)
- **Small Model**: Better accuracy
- **Medium/Large**: Best accuracy, slower

### File Formats
- **Output**: Standard SRT format
- **Compatible**: All major video players
- **Encoding**: UTF-8 for international characters

## Troubleshooting

### Common Issues

#### "Video download failed"
**Causes:**
- Video is private or restricted
- Platform blocking automated downloads
- Network connectivity issues

**Solutions:**
- Ensure video is publicly accessible
- Try a different video from the same platform
- Check your internet connection
- Wait and try again (rate limiting)

#### "No speech detected in audio"
**Causes:**
- Video contains only music/sound effects
- Very poor audio quality
- Non-speech content (instrumental music)

**Solutions:**
- Verify the video contains spoken words
- Try a video with clearer audio
- Check if the video has background music only

#### "Translation failed"
**Causes:**
- Network connectivity issues
- Google Translate rate limiting
- Invalid target language

**Solutions:**
- Check internet connection
- Wait a few minutes and retry
- Try a different target language

#### "FFmpeg not found"
**Causes:**
- FFmpeg not installed
- FFmpeg not in system PATH

**Solutions:**
- Download FFmpeg from https://ffmpeg.org
- Add FFmpeg to your system PATH
- Restart your terminal/command prompt

### Performance Tips

#### For Faster Processing
1. **Use GPU acceleration** (if available)
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

2. **Choose smaller Whisper model**
   - Edit `.env` file: `WHISPER_MODEL=tiny`
   - Faster but less accurate

3. **Close other applications**
   - Free up RAM and CPU
   - Especially important for longer videos

#### For Better Accuracy
1. **Use larger Whisper model**
   - Edit `.env` file: `WHISPER_MODEL=medium`
   - Slower but more accurate

2. **Specify source language**
   - If you know the video language
   - Helps Whisper focus on correct language model

3. **Use high-quality videos**
   - Clear audio without background noise
   - Single speaker preferred

## API Usage (Advanced)

For developers who want to integrate the subtitle translator:

### Start Processing
```bash
curl -X POST http://localhost:5000/api/process \
  -H "Content-Type: application/json" \
  -d '{
    "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "target_language": "es",
    "source_language": null
  }'
```

### Check Status
```bash
curl http://localhost:5000/api/status/TASK_ID
```

### Download Subtitles
```bash
# Original subtitles
curl http://localhost:5000/api/download/TASK_ID/original -o original.srt

# Translated subtitles
curl http://localhost:5000/api/download/TASK_ID/translated -o translated.srt
```

### Get Supported Languages
```bash
curl http://localhost:5000/api/languages
```

## Best Practices

### Video Selection
- ✅ Clear speech, minimal background noise
- ✅ Single speaker or well-separated speakers
- ✅ Standard speaking pace
- ❌ Heavy music overlay
- ❌ Multiple overlapping speakers
- ❌ Very fast or unclear speech

### Language Combinations
- ✅ Major language pairs (EN→ES, EN→FR, etc.)
- ✅ Common languages with good training data
- ⚠️ Rare language pairs may have lower quality
- ⚠️ Technical jargon may not translate well

### File Management
- Download subtitles immediately after processing
- Temporary files are cleaned up automatically
- Keep original and translated versions
- Use descriptive filenames for organization

## Limitations

### Technical Limitations
- **Video Length**: Longer videos take more time and resources
- **File Size**: Very large videos may fail due to storage limits
- **Concurrent Processing**: Limited by system resources

### Content Limitations
- **Music Videos**: Poor results for songs/music
- **Multiple Languages**: Mixed-language content may be challenging
- **Accents/Dialects**: Strong accents may reduce accuracy

### Platform Limitations
- **Rate Limiting**: Platforms may limit download frequency
- **Geographic Restrictions**: Some content may not be accessible
- **Private Content**: Cannot access private or restricted videos

## Support

If you encounter issues:

1. **Check the logs** in the terminal where you started the app
2. **Run the test script**: `python test_app.py`
3. **Verify dependencies** are properly installed
4. **Check FFmpeg** is available in your PATH
5. **Ensure stable internet** connection

## Updates and Maintenance

### Keeping Up to Date
- **yt-dlp**: Update regularly for platform compatibility
  ```bash
  pip install --upgrade yt-dlp
  ```

- **Dependencies**: Update other packages as needed
  ```bash
  pip install --upgrade -r requirements.txt
  ```

### Backup and Recovery
- **Configuration**: Keep a backup of your `.env` file
- **Custom Models**: If using custom Whisper models
- **Processed Files**: Download important subtitles immediately

---

**Happy subtitle translating! 🎬🌍**