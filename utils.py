import os
import logging
import tempfile
import shutil
from datetime import datetime
from urllib.parse import urlparse
import re
from typing import Optional, Dict, Any

# Configure logging
def setup_logging(log_level: str = 'INFO', log_file: str = 'app.log'):
    """Setup application logging with UTF-8 encoding support"""
    # Create formatters
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # Create handlers with UTF-8 encoding
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setFormatter(formatter)
    
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # Clear existing handlers to avoid duplicates
    root_logger.handlers.clear()
    
    # Add handlers
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    
    return logging.getLogger(__name__)

class VideoProcessor:
    """Utility class for video processing operations"""
    
    SUPPORTED_DOMAINS = [
        'youtube.com', 'youtu.be', 'facebook.com', 'fb.watch',
        'tiktok.com', 'douyin.com', 'instagram.com', 'twitter.com',
        'vimeo.com', 'dailymotion.com', 'twitch.tv', 'reddit.com'
    ]
    
    @staticmethod
    def is_supported_url(url: str) -> bool:
        """Check if the URL is from a supported platform"""
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            
            # Remove www. prefix if present
            if domain.startswith('www.'):
                domain = domain[4:]
            
            return any(supported in domain for supported in VideoProcessor.SUPPORTED_DOMAINS)
        except Exception:
            return False
    
    @staticmethod
    def extract_platform_name(url: str) -> str:
        """Extract platform name from URL"""
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            
            if 'youtube' in domain or 'youtu.be' in domain:
                return 'YouTube'
            elif 'facebook' in domain or 'fb.watch' in domain:
                return 'Facebook'
            elif 'tiktok' in domain:
                return 'TikTok'
            elif 'douyin' in domain:
                return 'Douyin'
            elif 'instagram' in domain:
                return 'Instagram'
            elif 'twitter' in domain:
                return 'Twitter'
            elif 'vimeo' in domain:
                return 'Vimeo'
            elif 'dailymotion' in domain:
                return 'Dailymotion'
            elif 'twitch' in domain:
                return 'Twitch'
            elif 'reddit' in domain:
                return 'Reddit'
            else:
                return 'Unknown Platform'
        except Exception:
            return 'Unknown Platform'
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Sanitize filename for safe file operations"""
        # Remove or replace invalid characters
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        # Remove multiple consecutive underscores
        filename = re.sub(r'_+', '_', filename)
        # Trim and limit length
        filename = filename.strip('_')[:100]
        return filename or 'untitled'
    
    @staticmethod
    def get_video_duration_estimate(file_size: int) -> str:
        """Estimate processing time based on file size"""
        # Rough estimate: 1MB = ~1 second of processing
        size_mb = file_size / (1024 * 1024)
        
        if size_mb < 10:
            return "1-2 minutes"
        elif size_mb < 50:
            return "2-5 minutes"
        elif size_mb < 100:
            return "5-10 minutes"
        else:
            return "10+ minutes"

class LanguageUtils:
    """Utility class for language operations"""
    
    # Language code mappings
    LANGUAGE_NAMES = {
        'en': 'English', 'es': 'Spanish', 'fr': 'French', 'de': 'German',
        'it': 'Italian', 'pt': 'Portuguese', 'ru': 'Russian', 'ja': 'Japanese',
        'ko': 'Korean', 'zh': 'Chinese', 'ar': 'Arabic', 'hi': 'Hindi',
        'th': 'Thai', 'vi': 'Vietnamese', 'nl': 'Dutch', 'sv': 'Swedish',
        'da': 'Danish', 'no': 'Norwegian', 'fi': 'Finnish', 'pl': 'Polish',
        'tr': 'Turkish', 'he': 'Hebrew', 'cs': 'Czech', 'hu': 'Hungarian',
        'ro': 'Romanian', 'bg': 'Bulgarian', 'hr': 'Croatian', 'sk': 'Slovak',
        'sl': 'Slovenian', 'et': 'Estonian', 'lv': 'Latvian', 'lt': 'Lithuanian',
        'uk': 'Ukrainian', 'be': 'Belarusian', 'mk': 'Macedonian', 'sq': 'Albanian',
        'sr': 'Serbian', 'bs': 'Bosnian', 'mt': 'Maltese', 'is': 'Icelandic',
        'ga': 'Irish', 'cy': 'Welsh', 'eu': 'Basque', 'ca': 'Catalan',
        'gl': 'Galician', 'af': 'Afrikaans', 'sw': 'Swahili', 'zu': 'Zulu',
        'xh': 'Xhosa', 'yo': 'Yoruba', 'ig': 'Igbo', 'ha': 'Hausa',
        'am': 'Amharic', 'or': 'Odia', 'bn': 'Bengali', 'gu': 'Gujarati',
        'kn': 'Kannada', 'ml': 'Malayalam', 'mr': 'Marathi', 'ne': 'Nepali',
        'pa': 'Punjabi', 'si': 'Sinhala', 'ta': 'Tamil', 'te': 'Telugu',
        'ur': 'Urdu', 'my': 'Myanmar', 'km': 'Khmer', 'lo': 'Lao',
        'ka': 'Georgian', 'hy': 'Armenian', 'az': 'Azerbaijani', 'kk': 'Kazakh',
        'ky': 'Kyrgyz', 'tg': 'Tajik', 'tk': 'Turkmen', 'uz': 'Uzbek',
        'mn': 'Mongolian', 'bo': 'Tibetan', 'dz': 'Dzongkha', 'id': 'Indonesian',
        'ms': 'Malay', 'tl': 'Filipino', 'haw': 'Hawaiian', 'mi': 'Maori',
        'sm': 'Samoan', 'to': 'Tongan', 'fj': 'Fijian'
    }
    
    @staticmethod
    def get_language_name(code: str) -> str:
        """Get language name from code"""
        return LanguageUtils.LANGUAGE_NAMES.get(code.lower(), code.upper())
    
    @staticmethod
    def is_supported_language(code: str) -> bool:
        """Check if language code is supported"""
        return code.lower() in LanguageUtils.LANGUAGE_NAMES
    
    @staticmethod
    def get_all_languages() -> Dict[str, str]:
        """Get all supported languages"""
        return LanguageUtils.LANGUAGE_NAMES.copy()

class FileManager:
    """Utility class for file management operations"""
    
    @staticmethod
    def create_temp_directory() -> str:
        """Create a temporary directory for processing"""
        temp_dir = tempfile.mkdtemp(prefix='video_subtitle_')
        return temp_dir
    
    @staticmethod
    def cleanup_temp_directory(temp_dir: str) -> bool:
        """Clean up temporary directory"""
        try:
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            return True
        except Exception as e:
            logging.error(f"Failed to cleanup temp directory {temp_dir}: {e}")
            return False
    
    @staticmethod
    def ensure_directory_exists(directory: str) -> bool:
        """Ensure directory exists, create if not"""
        try:
            os.makedirs(directory, exist_ok=True)
            return True
        except Exception as e:
            logging.error(f"Failed to create directory {directory}: {e}")
            return False
    
    @staticmethod
    def get_file_size(file_path: str) -> int:
        """Get file size in bytes"""
        try:
            return os.path.getsize(file_path)
        except Exception:
            return 0
    
    @staticmethod
    def is_file_accessible(file_path: str) -> bool:
        """Check if file is accessible"""
        try:
            return os.path.isfile(file_path) and os.access(file_path, os.R_OK)
        except Exception:
            return False

class ErrorHandler:
    """Utility class for error handling"""
    
    ERROR_MESSAGES = {
        'invalid_url': 'Invalid or unsupported video URL',
        'download_failed': 'Failed to download video',
        'audio_extraction_failed': 'Failed to extract audio from video',
        'transcription_failed': 'Failed to transcribe audio',
        'translation_failed': 'Failed to translate subtitles',
        'file_not_found': 'Required file not found',
        'permission_denied': 'Permission denied accessing file',
        'network_error': 'Network connection error',
        'timeout_error': 'Operation timed out',
        'insufficient_storage': 'Insufficient storage space',
        'unsupported_format': 'Unsupported video format',
        'rate_limit_exceeded': 'Rate limit exceeded, please try again later'
    }
    
    @staticmethod
    def get_user_friendly_error(error_type: str, details: str = '') -> str:
        """Get user-friendly error message"""
        base_message = ErrorHandler.ERROR_MESSAGES.get(error_type, 'An unexpected error occurred')
        if details:
            return f"{base_message}: {details}"
        return base_message
    
    @staticmethod
    def log_error(error: Exception, context: str = '') -> str:
        """Log error and return error ID for tracking"""
        error_id = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        logging.error(f"Error ID {error_id} - {context}: {str(error)}", exc_info=True)
        return error_id

class ConfigManager:
    """Utility class for configuration management"""
    
    DEFAULT_CONFIG = {
        'whisper_model': 'base',
        'max_file_size': 500 * 1024 * 1024,  # 500MB
        'audio_sample_rate': 16000,
        'audio_channels': 1,
        'max_concurrent_tasks': 3,
        'task_timeout': 3600,  # 1 hour
        'temp_dir': 'temp_processing',
        'log_level': 'INFO'
    }
    
    @staticmethod
    def get_config(key: str, default=None):
        """Get configuration value"""
        env_key = key.upper()
        env_value = os.getenv(env_key)
        
        if env_value is not None:
            # Try to convert to appropriate type
            if key in ['max_file_size', 'audio_sample_rate', 'audio_channels', 
                      'max_concurrent_tasks', 'task_timeout']:
                try:
                    return int(env_value)
                except ValueError:
                    pass
            return env_value
        
        return ConfigManager.DEFAULT_CONFIG.get(key, default)
    
    @staticmethod
    def validate_config() -> Dict[str, Any]:
        """Validate configuration and return status"""
        issues = []
        
        # Check required directories
        temp_dir = ConfigManager.get_config('temp_dir')
        if not FileManager.ensure_directory_exists(temp_dir):
            issues.append(f"Cannot create temp directory: {temp_dir}")
        
        # Check Whisper model
        whisper_model = ConfigManager.get_config('whisper_model')
        valid_models = ['tiny', 'base', 'small', 'medium', 'large']
        if whisper_model not in valid_models:
            issues.append(f"Invalid Whisper model: {whisper_model}")
        
        # Check file size limits
        max_size = ConfigManager.get_config('max_file_size')
        if max_size < 1024 * 1024:  # Less than 1MB
            issues.append("Max file size too small")
        
        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'config': {
                'whisper_model': whisper_model,
                'max_file_size': max_size,
                'temp_dir': temp_dir
            }
        }

# Initialize logging
logger = setup_logging(
    ConfigManager.get_config('log_level', 'INFO'),
    ConfigManager.get_config('log_file', 'app.log')
)