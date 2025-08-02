# FFmpeg Installation Guide

## What is FFmpeg?
FFmpeg is a powerful multimedia framework that handles video, audio, and other multimedia files. Our application uses FFmpeg to extract audio from video files for subtitle generation.

## Windows Installation

### Method 1: Download Pre-built Binaries (Recommended)

1. **Download FFmpeg**
   - Go to https://ffmpeg.org/download.html
   - Click on "Windows" under "Get packages & executable files"
   - Choose "Windows builds by BtbN" (recommended)
   - Download the latest "ffmpeg-master-latest-win64-gpl.zip"

2. **Extract Files**
   - Extract the downloaded ZIP file to a folder like `C:\ffmpeg`
   - You should see folders like `bin`, `doc`, `presets`

3. **Add to System PATH**
   - Open "Environment Variables":
     - Press `Win + R`, type `sysdm.cpl`, press Enter
     - Click "Environment Variables" button
   - In "System Variables" section:
     - Find and select "Path"
     - Click "Edit"
     - Click "New"
     - Add: `C:\ffmpeg\bin` (or wherever you extracted FFmpeg)
     - Click "OK" on all dialogs

4. **Verify Installation**
   - Open a new Command Prompt or PowerShell
   - Type: `ffmpeg -version`
   - You should see FFmpeg version information

### Method 2: Using Package Managers

#### Using Chocolatey
```powershell
# Install Chocolatey first (if not installed)
Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))

# Install FFmpeg
choco install ffmpeg
```

#### Using Scoop
```powershell
# Install Scoop first (if not installed)
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
irm get.scoop.sh | iex

# Install FFmpeg
scoop install ffmpeg
```

#### Using winget
```powershell
winget install Gyan.FFmpeg
```

## Troubleshooting

### "ffmpeg is not recognized as a command"
**Solution:**
1. Verify FFmpeg is in your PATH:
   - Open Command Prompt
   - Type: `echo %PATH%`
   - Look for your FFmpeg bin directory

2. If not in PATH:
   - Re-add FFmpeg to PATH (see Method 1, step 3)
   - **Important:** Restart your terminal/command prompt
   - **Important:** Restart the subtitle application

### "Access Denied" or Permission Errors
**Solution:**
1. Run Command Prompt as Administrator
2. Try installing to a different directory (like `C:\tools\ffmpeg`)
3. Check antivirus software isn't blocking FFmpeg

### FFmpeg Runs But Application Still Fails
**Solution:**
1. Restart the subtitle application completely
2. Check the application logs for specific error messages
3. Try processing a different video file

## Verification Steps

1. **Test FFmpeg Command Line**
   ```cmd
   ffmpeg -version
   ```
   Should show version information.

2. **Test Audio Extraction**
   ```cmd
   ffmpeg -i input_video.mp4 -vn -acodec pcm_s16le -ac 1 -ar 16000 output_audio.wav
   ```
   Should create an audio file from a video.

3. **Test in Application**
   - Start the subtitle application
   - Try processing a short video
   - Check for FFmpeg-related errors

## Alternative Solutions

### If FFmpeg Installation Fails

1. **Use Online Video Converters**
   - Extract audio manually using online tools
   - Upload the audio file to speech-to-text services
   - Manually create subtitle files

2. **Use Different Tools**
   - VLC Media Player (can extract audio)
   - Audacity (audio editing software)
   - Online subtitle generators

3. **Docker Solution** (Advanced)
   ```dockerfile
   FROM python:3.9
   RUN apt-get update && apt-get install -y ffmpeg
   # ... rest of your application setup
   ```

## Common FFmpeg Commands

### Extract Audio from Video
```bash
# Extract as WAV (what our app uses)
ffmpeg -i video.mp4 -vn -acodec pcm_s16le -ac 1 -ar 16000 audio.wav

# Extract as MP3
ffmpeg -i video.mp4 -vn -acodec mp3 audio.mp3

# Extract specific time range
ffmpeg -i video.mp4 -ss 00:01:00 -t 00:02:00 -vn -acodec pcm_s16le audio.wav
```

### Check Video Information
```bash
ffmpeg -i video.mp4
```

### Convert Video Formats
```bash
ffmpeg -i input.avi output.mp4
```

## Performance Tips

1. **Use SSD Storage**: FFmpeg operations are I/O intensive
2. **Close Other Applications**: Free up CPU and memory
3. **Use Hardware Acceleration**: If available
   ```bash
   ffmpeg -hwaccel auto -i input.mp4 output.wav
   ```

## Security Notes

1. **Download from Official Sources**: Only use official FFmpeg builds
2. **Verify Checksums**: Check file integrity when possible
3. **Antivirus Scanning**: Scan downloaded files
4. **Regular Updates**: Keep FFmpeg updated for security patches

## Getting Help

- **FFmpeg Documentation**: https://ffmpeg.org/documentation.html
- **FFmpeg Wiki**: https://trac.ffmpeg.org/
- **Community Forums**: https://ffmpeg.org/contact.html

---

**After installing FFmpeg, restart your terminal and the subtitle application to ensure the changes take effect!**