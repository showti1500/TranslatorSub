import os
import tempfile
import uuid
import time
from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
import yt_dlp
import whisper
import ffmpeg
from googletrans import Translator
import srt
from datetime import timedelta
import json
import threading
from werkzeug.utils import secure_filename
from langdetect import detect
import logging
from dotenv import load_dotenv
from utils import (
    VideoProcessor, LanguageUtils, FileManager, ErrorHandler, 
    ConfigManager, setup_logging
)

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure application
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['MAX_CONTENT_LENGTH'] = ConfigManager.get_config('max_file_size')

# Setup logging
logger = setup_logging(
    ConfigManager.get_config('log_level'),
    ConfigManager.get_config('log_file', 'app.log')
)

# Global variables
processing_status = {}
whistle_model = None
translator = Translator()

# Validate configuration on startup
config_status = ConfigManager.validate_config()
if not config_status['valid']:
    logger.warning(f"Configuration issues: {config_status['issues']}")
else:
    logger.info("Configuration validated successfully")

# Supported platforms
SUPPORTED_PLATFORMS = [
    'youtube.com', 'youtu.be', 'facebook.com', 'fb.watch',
    'tiktok.com', 'douyin.com', 'instagram.com', 'twitter.com',
    'vimeo.com', 'dailymotion.com'
]

def load_whisper_model():
    """Load optimized Whisper model for fastest speech recognition"""
    global whistle_model
    if whistle_model is None:
        # Use tiny model for maximum speed - 39x faster than large models
        model_name = 'tiny'  # Override config for speed optimization
        logger.info(f"Loading optimized Whisper model: {model_name} (fastest processing)...")
        try:
            import torch
            device = "cuda" if torch.cuda.is_available() else "cpu"
            whistle_model = whisper.load_model(model_name, device=device)
            logger.info(f"Whisper model '{model_name}' loaded on {device} for maximum speed")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            # Fallback to CPU
            logger.info("Falling back to CPU processing...")
            whistle_model = whisper.load_model("tiny")
    return whistle_model

def download_video(url, output_path):
    """Download video using SSYouTube-like server-side extraction methods"""
    
    # Multiple user agents to rotate (mimicking different browsers/devices)
    user_agents = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/115.0',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
        'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
    ]
    
    # Advanced extraction strategies (SSYouTube-like approach)
    strategies = [
        {
            'name': 'Mobile Quality MP4 (360p)',
            'format': 'best[height<=360][ext=mp4]/worst[ext=mp4]',
            'mobile_mode': True
        },
        {
            'name': 'Audio-only M4A',
            'format': 'bestaudio[ext=m4a]/bestaudio',
            'audio_only': True
        },
        {
            'name': 'Lowest Quality Any Format',
            'format': 'worst',
            'any_format': True
        },
        {
            'name': 'Generic Extractor Bypass',
            'format': 'best',
            'force_generic': True,
            'bypass_geo': True
        },
        {
            'name': 'Fragment-based Download',
            'format': 'best[protocol^=http]',
            'fragment_mode': True
        }
    ]
    
    # Base configuration optimized for 2025 YouTube restrictions
    def get_base_opts(user_agent, strategy):
        opts = {
            'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
            'writesubtitles': False,
            'writeautomaticsub': False,
            'ignoreerrors': True,
            'no_warnings': True,
            'prefer_insecure': True,
            'extract_flat': False,
            
            # Dynamic headers based on user agent
            'http_headers': {
                'User-Agent': user_agent,
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br, zstd',
                'Cache-Control': 'no-cache',
                'Pragma': 'no-cache',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-User': '?1',
                'Sec-Ch-Ua': '"Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"',
                'Sec-Ch-Ua-Mobile': '?0' if 'iPhone' not in user_agent else '?1',
                'Sec-Ch-Ua-Platform': '"Windows"' if 'Windows' in user_agent else '"macOS"' if 'Mac' in user_agent else '"Linux"'
            },
            
            # Aggressive retry and timeout settings
            'extractor_retries': 15,
            'fragment_retries': 15, 
            'retries': 15,
            'socket_timeout': 180,
            'sleep_interval': 2,
            'max_sleep_interval': 10,
            'sleep_interval_requests': 1,
            
            # 2025 YouTube bypass techniques
            'age_limit': 99,
            'skip_unavailable_fragments': True,
            'abort_on_unavailable_fragment': False,
            'keep_fragments': False,
            'concurrent_fragment_downloads': 1,
            'hls_prefer_native': True,
            'hls_use_mpegts': True,
            'youtube_include_dash_manifest': False,
            'mark_watched': False,
            'no_check_certificate': True
        }
        
        # Strategy-specific optimizations
        if strategy.get('mobile_mode'):
            opts['http_headers']['User-Agent'] = user_agents[4]  # iPhone user agent
            opts['http_headers']['Sec-Ch-Ua-Mobile'] = '?1'
            
        if strategy.get('force_generic'):
            opts['force_generic_extractor'] = True
            opts['default_search'] = 'auto'
            
        if strategy.get('fragment_mode'):
            opts['concurrent_fragment_downloads'] = 3
            opts['fragment_retries'] = 20
            
        return opts
    
    last_error = None
    
    # Try each user agent with each strategy (SSYouTube approach)
    for ua_index, user_agent in enumerate(user_agents):
        for i, strategy in enumerate(strategies):
            try:
                ydl_opts = get_base_opts(user_agent, strategy)
                ydl_opts['format'] = strategy['format']
                
                ua_info = f"UA {ua_index+1}/{len(user_agents)} ({'Mobile' if 'iPhone' in user_agent else 'Desktop'})"
                logger.info(f"Attempting download with strategy {i+1}/{len(strategies)}: {strategy['name']} | {ua_info}")
                logger.info(f"Format: {strategy['format']}")
                
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    # First try to extract info without downloading
                    try:
                        info = ydl.extract_info(url, download=False)
                        if not info:
                            logger.warning(f"No info extracted for strategy {i+1}")
                            continue
                        
                        # Check if video is available
                        if info.get('availability') == 'private':
                            logger.warning(f"Video is private, skipping strategy {i+1}")
                            continue
                            
                        # Now try to download
                        info = ydl.extract_info(url, download=True)
                        
                    except Exception as extract_error:
                        logger.warning(f"Extraction failed for strategy {i+1}: {str(extract_error)}")
                        continue
                    
                    if not info:
                        logger.warning(f"No download info for strategy {i+1}")
                        continue
                    
                    # Get the actual downloaded filename
                    video_file = ydl.prepare_filename(info)
                    
                    # Check if file exists, if not try to find it with different extension
                    if not os.path.exists(video_file):
                        # Try to find the actual downloaded file
                        base_name = os.path.splitext(video_file)[0]
                        possible_extensions = ['.mp4', '.webm', '.mkv', '.avi', '.mov', '.flv', '.m4a', '.mp3', '.wav', '.3gp']
                        
                        for ext in possible_extensions:
                            potential_file = base_name + ext
                            if os.path.exists(potential_file):
                                video_file = potential_file
                                logger.info(f"Found file with extension {ext}: {video_file}")
                                break
                        else:
                            # If still not found, search for any recent files in directory
                            try:
                                files_in_dir = [f for f in os.listdir(output_path) if os.path.isfile(os.path.join(output_path, f))]
                                if files_in_dir:
                                    # Get the most recently created file
                                    latest_file = max([os.path.join(output_path, f) for f in files_in_dir], key=os.path.getctime)
                                    if os.path.getctime(latest_file) > (time.time() - 300):  # Created within last 5 minutes
                                        video_file = latest_file
                                        logger.info(f"Found recent file: {video_file}")
                                    else:
                                        logger.warning(f"No recent files found in directory")
                                        continue
                                else:
                                    logger.warning(f"No files found in directory")
                                    continue
                            except Exception as file_error:
                                logger.warning(f"Error checking directory: {str(file_error)}")
                                continue
                    
                    logger.info(f"Successfully downloaded with strategy '{strategy['name']}' | {ua_info}: {video_file}")
                    return video_file, info
                    
            except Exception as e:
                last_error = e
                ua_info = f"UA {ua_index+1}/{len(user_agents)} ({'Mobile' if 'iPhone' in user_agent else 'Desktop'})"
                logger.warning(f"Strategy {i+1} ('{strategy['name']}') | {ua_info} failed: {str(e)}")
                
                # Add delay between attempts to avoid rate limiting
                time.sleep(2)
                continue
    
    # If all strategies and user agents fail
    error_msg = f"All download strategies failed with latest yt-dlp (2025.7.21). Last error: {str(last_error)}"
    logger.error(error_msg)
    raise Exception(error_msg)

def check_ffmpeg_availability():
    """Check if FFmpeg is available in the system"""
    try:
        import subprocess
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, text=True, timeout=10)
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        return False

def extract_audio(video_path, audio_path):
    """Extract audio from video file"""
    # Check FFmpeg availability first
    if not check_ffmpeg_availability():
        error_msg = (
            "FFmpeg is not installed or not found in system PATH. "
            "Please install FFmpeg from https://ffmpeg.org/download.html "
            "and add it to your system PATH, then restart the application."
        )
        logger.error(error_msg)
        raise Exception(error_msg)
    
    try:
        (
            ffmpeg
            .input(video_path)
            .output(audio_path, acodec='pcm_s16le', ac=1, ar='16000')
            .overwrite_output()
            .run(capture_stdout=True, capture_stderr=True)
        )
        return True
    except ffmpeg.Error as e:
        error_msg = f"FFmpeg audio extraction failed: {e.stderr.decode() if e.stderr else str(e)}"
        logger.error(error_msg)
        raise Exception(error_msg)
    except Exception as e:
        error_msg = f"Audio extraction failed: {str(e)}"
        logger.error(error_msg)
        raise Exception(error_msg)

def transcribe_audio(audio_path, language=None):
    """Ultra-fast transcribe audio to text using optimized Whisper settings"""
    model = load_whisper_model()
    
    # Optimized options for maximum speed
    options = {
        'task': 'transcribe',
        'fp16': True,  # Enable for GPU acceleration
        'verbose': False,
        'temperature': 0.0,  # Deterministic output
        'compression_ratio_threshold': 2.4,
        'logprob_threshold': -1.0,
        'no_speech_threshold': 0.6,
        'condition_on_previous_text': False,  # Faster processing
        'initial_prompt': None,
        'word_timestamps': False,  # Disable for speed
        'beam_size': 1,  # Fastest beam search
        'best_of': 1,  # Single pass for speed
        'patience': 1.0,  # Reduce patience for speed
    }
    
    if language:
        options['language'] = language
    
    try:
        # Ultra-fast transcription with optimized tiny model
        start_time = time.time()
        result = model.transcribe(audio_path, **options)
        transcription_time = time.time() - start_time
        logger.info(f"Transcription completed in {transcription_time:.2f} seconds (ultra-fast mode)")
        return result
    except Exception as e:
        # Simple fallback with CPU and basic options for compatibility
        logger.warning(f"Fast transcription failed, using compatibility mode: {str(e)}")
        try:
            fallback_options = {
                'task': 'transcribe',
                'fp16': False,  # CPU compatibility
                'verbose': False,
                'condition_on_previous_text': False,
                'word_timestamps': False,
                'beam_size': 1,
                'best_of': 1,
            }
            if language:
                fallback_options['language'] = language
            
            result = model.transcribe(audio_path, **fallback_options)
            logger.info("Transcription completed using compatibility mode")
            return result
        except Exception as fallback_error:
            logger.error(f"All transcription methods failed: {str(fallback_error)}")
            raise fallback_error

def embed_subtitles_to_video(video_path, subtitle_path, output_path):
    """Embed subtitles directly into video file (hard-attached) with Unicode support"""
    try:
        import subprocess
        logger.info(f"Embedding subtitles into video: {video_path}")
        
        # Properly escape Windows file paths for FFmpeg
        # Convert backslashes to forward slashes and escape special characters
        escaped_subtitle_path = subtitle_path.replace('\\', '/').replace(':', '\\:')
        
        # Use ffmpeg to burn subtitles into video with Unicode font support
        cmd = [
            'ffmpeg',
            '-i', video_path,
            '-vf', f"subtitles='{escaped_subtitle_path}':force_style='FontSize=18,PrimaryColour=&Hffffff,OutlineColour=&H000000,Outline=2,FontName=Arial Unicode MS'",
            '-c:a', 'copy',  # Copy audio without re-encoding
            '-c:v', 'libx264',  # Ensure video codec compatibility
            '-preset', 'fast',  # Balance speed and quality
            '-y',  # Overwrite output file
            output_path
        ]
        
        logger.info(f"FFmpeg command: {' '.join(cmd)}")
        
        # Run ffmpeg command with UTF-8 environment
        env = os.environ.copy()
        env['PYTHONIOENCODING'] = 'utf-8'
        
        result = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True, 
            check=True,
            env=env,
            encoding='utf-8'
        )
        
        if os.path.exists(output_path):
            file_size = FileManager.get_file_size(output_path)
            logger.info(f"Successfully embedded subtitles. Output file size: {file_size} bytes")
            return True
        else:
            logger.error("Output video file was not created")
            return False
            
    except subprocess.CalledProcessError as e:
        logger.error(f"FFmpeg subtitle embedding failed: {e.stderr}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error during subtitle embedding: {str(e)}")
        return False

def create_srt_from_whisper(whisper_result):
    """Convert Whisper result to SRT format"""
    subtitles = []
    
    for i, segment in enumerate(whisper_result['segments']):
        start_time = timedelta(seconds=segment['start'])
        end_time = timedelta(seconds=segment['end'])
        text = segment['text'].strip()
        
        subtitle = srt.Subtitle(
            index=i + 1,
            start=start_time,
            end=end_time,
            content=text
        )
        subtitles.append(subtitle)
    
    return srt.compose(subtitles)

def translate_subtitles(srt_content, target_language):
    """Translate SRT subtitles to target language with Unicode support"""
    subtitles = list(srt.parse(srt_content))
    translated_subtitles = []
    
    logger.info(f"Translating {len(subtitles)} subtitle segments to {target_language}")
    
    for subtitle in subtitles:
        try:
            # Ensure proper Unicode handling for source text
            source_text = subtitle.content.strip()
            if not source_text:
                translated_subtitles.append(subtitle)
                continue
            
            # Translate with explicit encoding handling
            translation_result = translator.translate(
                source_text, 
                dest=target_language
            )
            
            # Ensure translated text is properly encoded
            translated_text = translation_result.text
            if translated_text:
                # Clean up any encoding issues
                translated_text = translated_text.encode('utf-8').decode('utf-8')
            else:
                translated_text = source_text  # Fallback to original
            
            translated_subtitle = srt.Subtitle(
                index=subtitle.index,
                start=subtitle.start,
                end=subtitle.end,
                content=translated_text
            )
            translated_subtitles.append(translated_subtitle)
            
        except Exception as e:
            logger.error(f"Translation error for subtitle {subtitle.index}: {e}")
            translated_subtitles.append(subtitle)  # Keep original if translation fails
    
    # Compose with explicit Unicode handling
    result = srt.compose(translated_subtitles)
    logger.info(f"Translation completed. Result length: {len(result)} characters")
    
    return result

def process_video_async(task_id, video_url, target_language, source_language=None):
    """Process video asynchronously with improved error handling"""
    temp_dir = None
    try:
        # Validate URL
        if not VideoProcessor.is_supported_url(video_url):
            raise Exception(ErrorHandler.get_user_friendly_error('invalid_url'))
        
        platform = VideoProcessor.extract_platform_name(video_url)
        logger.info(f"Processing video from {platform}: {video_url}")
        
        processing_status[task_id] = {
            'status': 'downloading', 
            'progress': 5,
            'platform': platform
        }
        
        # Create temporary directory
        temp_dir = FileManager.create_temp_directory()
        logger.info(f"Created temp directory: {temp_dir}")
        
        processing_status[task_id].update({'progress': 10})
        
        # Download video
        try:
            video_file, video_info = download_video(video_url, temp_dir)
            video_title = VideoProcessor.sanitize_filename(video_info.get('title', 'Unknown'))
            logger.info(f"Downloaded video: {video_title}")
        except Exception as e:
            raise Exception(ErrorHandler.get_user_friendly_error('download_failed', str(e)))
        
        processing_status[task_id].update({
            'status': 'extracting_audio', 
            'progress': 30,
            'video_title': video_title
        })
        
        # Extract audio
        audio_file = os.path.join(temp_dir, 'audio.wav')
        try:
            extract_audio(video_file, audio_file)
            
            # Check if audio file was created and is accessible
            if not FileManager.is_file_accessible(audio_file):
                raise Exception("Audio file not accessible after extraction")
            
            audio_size = FileManager.get_file_size(audio_file)
            logger.info(f"Extracted audio: {audio_size} bytes")
        except Exception as e:
            # If it's an FFmpeg-related error, pass it through directly
            if "FFmpeg" in str(e):
                raise Exception(str(e))
            else:
                raise Exception(ErrorHandler.get_user_friendly_error('audio_extraction_failed', str(e)))
        
        processing_status[task_id].update({'status': 'transcribing', 'progress': 50})
        
        # Transcribe audio
        try:
            whisper_result = transcribe_audio(audio_file, source_language)
            detected_lang = whisper_result.get('language', 'unknown')
            detected_lang_name = LanguageUtils.get_language_name(detected_lang)
            logger.info(f"Transcribed audio, detected language: {detected_lang_name}")
        except Exception as e:
            raise Exception(ErrorHandler.get_user_friendly_error('transcription_failed', str(e)))
        
        processing_status[task_id].update({
            'status': 'generating_subtitles', 
            'progress': 70,
            'detected_language': detected_lang_name
        })
        
        # Create SRT subtitles
        try:
            original_srt = create_srt_from_whisper(whisper_result)
            if not original_srt.strip():
                raise Exception("No speech detected in audio")
        except Exception as e:
            raise Exception(f"Subtitle generation failed: {str(e)}")
        
        processing_status[task_id].update({'status': 'translating', 'progress': 85})
        
        # Translate subtitles
        try:
            if target_language.lower() == detected_lang.lower():
                # Same language, no translation needed
                translated_srt = original_srt
                logger.info("Source and target languages are the same, skipping translation")
            else:
                translated_srt = translate_subtitles(original_srt, target_language)
                target_lang_name = LanguageUtils.get_language_name(target_language)
                logger.info(f"Translated subtitles to {target_lang_name}")
        except Exception as e:
            raise Exception(ErrorHandler.get_user_friendly_error('translation_failed', str(e)))
        
        # Save files
        try:
            original_srt_path = os.path.join(temp_dir, f'{video_title}_original.srt')
            translated_srt_path = os.path.join(temp_dir, f'{video_title}_translated.srt')
            
            with open(original_srt_path, 'w', encoding='utf-8') as f:
                f.write(original_srt)
            
            with open(translated_srt_path, 'w', encoding='utf-8') as f:
                f.write(translated_srt)
            
            logger.info(f"Saved subtitle files: {original_srt_path}, {translated_srt_path}")
        except Exception as e:
            raise Exception(f"Failed to save subtitle files: {str(e)}")
        
        processing_status[task_id].update({'status': 'embedding_subtitles', 'progress': 95})
        
        # Create video with embedded subtitles
        video_with_subs_path = None
        try:
            video_with_subs_path = os.path.join(temp_dir, f'{video_title}_with_subtitles.mp4')
            success = embed_subtitles_to_video(video_file, translated_srt_path, video_with_subs_path)
            
            if success:
                logger.info(f"Successfully created video with embedded subtitles: {video_with_subs_path}")
            else:
                logger.warning("Failed to embed subtitles, video will be available without embedded subtitles")
                video_with_subs_path = None
        except Exception as e:
            logger.warning(f"Subtitle embedding failed: {str(e)}. Video will be available without embedded subtitles")
            video_with_subs_path = None
        
        processing_status[task_id] = {
            'status': 'completed',
            'progress': 100,
            'original_srt_path': original_srt_path,
            'translated_srt_path': translated_srt_path,
            'video_with_subs_path': video_with_subs_path,
            'original_video_path': video_file,
            'video_title': video_title,
            'detected_language': detected_lang_name,
            'target_language': LanguageUtils.get_language_name(target_language),
            'platform': platform,
            'temp_dir': temp_dir
        }
        
        logger.info(f"Successfully processed video: {video_title}")
        
    except Exception as e:
        error_id = ErrorHandler.log_error(e, f"Task {task_id}")
        error_message = str(e) if str(e) else "An unexpected error occurred"
        
        processing_status[task_id] = {
            'status': 'error',
            'error': error_message,
            'error_id': error_id
        }
        
        # Cleanup on error
        if temp_dir:
            FileManager.cleanup_temp_directory(temp_dir)
        
        logger.error(f"Task {task_id} failed with error ID {error_id}: {error_message}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/process', methods=['POST'])
def process_video():
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'Invalid JSON data'}), 400
        
        video_url = data.get('video_url', '').strip()
        target_language = data.get('target_language', '').strip()
        source_language = data.get('source_language', '').strip() or None
        
        # Validation
        if not video_url:
            return jsonify({'error': 'Video URL is required'}), 400
        
        if not target_language:
            return jsonify({'error': 'Target language is required'}), 400
        
        # Validate URL format
        if not VideoProcessor.is_supported_url(video_url):
            return jsonify({
                'error': 'Unsupported video URL. Please use URLs from YouTube, Facebook, TikTok, Instagram, Twitter, Vimeo, or other supported platforms.'
            }), 400
        
        # Validate target language
        if not LanguageUtils.is_supported_language(target_language):
            return jsonify({'error': f'Unsupported target language: {target_language}'}), 400
        
        # Validate source language if provided
        if source_language and not LanguageUtils.is_supported_language(source_language):
            return jsonify({'error': f'Unsupported source language: {source_language}'}), 400
        
        # Generate task ID
        task_id = str(uuid.uuid4())
        
        # Log the request
        platform = VideoProcessor.extract_platform_name(video_url)
        target_lang_name = LanguageUtils.get_language_name(target_language)
        logger.info(f"New processing request - Task: {task_id}, Platform: {platform}, Target: {target_lang_name}")
        
        # Start processing in background
        thread = threading.Thread(
            target=process_video_async,
            args=(task_id, video_url, target_language, source_language),
            daemon=True
        )
        thread.start()
        
        return jsonify({
            'task_id': task_id,
            'platform': platform,
            'target_language': target_lang_name
        })
        
    except Exception as e:
        error_id = ErrorHandler.log_error(e, "API process endpoint")
        return jsonify({
            'error': 'Internal server error',
            'error_id': error_id
        }), 500

@app.route('/api/status/<task_id>')
def get_status(task_id):
    status = processing_status.get(task_id, {'status': 'not_found'})
    return jsonify(status)

@app.route('/api/download/<task_id>/<file_type>')
def download_file(task_id, file_type):
    """Download subtitle files or video with embedded subtitles"""
    status = processing_status.get(task_id)
    
    if not status or status['status'] != 'completed':
        return jsonify({'error': 'Task not completed'}), 404
    
    if file_type == 'original':
        file_path = status['original_srt_path']
        filename = f"{status['video_title']}_original.srt"
    elif file_type == 'translated':
        file_path = status['translated_srt_path']
        filename = f"{status['video_title']}_translated.srt"
    elif file_type == 'video_with_subs':
        if 'video_with_subs_path' not in status or not status['video_with_subs_path']:
            return jsonify({'error': 'Video with embedded subtitles not available'}), 404
        file_path = status['video_with_subs_path']
        filename = f"{status['video_title']}_with_subtitles.mp4"
    elif file_type == 'original_video':
        file_path = status['original_video_path']
        filename = f"{status['video_title']}_original.mp4"
    else:
        return jsonify({'error': 'Invalid file type. Use: original, translated, video_with_subs, or original_video'}), 400
    
    try:
        if not os.path.exists(file_path):
            return jsonify({'error': 'File not found'}), 404
        return send_file(file_path, as_attachment=True, download_name=filename)
    except Exception as e:
        logger.error(f"Download failed: {str(e)}")
        return jsonify({'error': 'Download failed'}), 500

@app.route('/api/languages')
def get_languages():
    """Get all supported languages"""
    try:
        languages = LanguageUtils.get_all_languages()
        return jsonify(languages)
    except Exception as e:
        error_id = ErrorHandler.log_error(e, "API languages endpoint")
        return jsonify({
            'error': 'Failed to load languages',
            'error_id': error_id
        }), 500

@app.route('/api/cleanup/<task_id>', methods=['POST'])
def cleanup_task(task_id):
    """Cleanup task resources after download"""
    try:
        status = processing_status.get(task_id)
        if not status:
            return jsonify({'error': 'Task not found'}), 404
        
        if status['status'] == 'completed' and 'temp_dir' in status:
            temp_dir = status['temp_dir']
            if FileManager.cleanup_temp_directory(temp_dir):
                # Remove task from memory
                del processing_status[task_id]
                logger.info(f"Cleaned up task {task_id}")
                return jsonify({'message': 'Task cleaned up successfully'})
            else:
                return jsonify({'error': 'Failed to cleanup task'}), 500
        
        return jsonify({'message': 'No cleanup needed'})
        
    except Exception as e:
        error_id = ErrorHandler.log_error(e, f"API cleanup endpoint - Task {task_id}")
        return jsonify({
            'error': 'Cleanup failed',
            'error_id': error_id
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)