#!/usr/bin/env python3
"""
Test script for Video Subtitle Translator
This script tests basic functionality and dependencies
"""

import sys
import os
import tempfile
import requests
import time
from urllib.parse import urlparse

def test_imports():
    """Test if all required packages can be imported"""
    print("Testing imports...")
    
    try:
        import flask
        print("✓ Flask imported successfully")
    except ImportError as e:
        print(f"✗ Flask import failed: {e}")
        return False
    
    try:
        import yt_dlp
        print("✓ yt-dlp imported successfully")
    except ImportError as e:
        print(f"✗ yt-dlp import failed: {e}")
        return False
    
    try:
        import whisper
        print("✓ Whisper imported successfully")
    except ImportError as e:
        print(f"✗ Whisper import failed: {e}")
        return False
    
    try:
        import ffmpeg
        print("✓ FFmpeg-python imported successfully")
    except ImportError as e:
        print(f"✗ FFmpeg-python import failed: {e}")
        return False
    
    try:
        from googletrans import Translator
        print("✓ Google Translate imported successfully")
    except ImportError as e:
        print(f"✗ Google Translate import failed: {e}")
        return False
    
    try:
        import srt
        print("✓ SRT imported successfully")
    except ImportError as e:
        print(f"✗ SRT import failed: {e}")
        return False
    
    return True

def test_ffmpeg():
    """Test if FFmpeg is available in system PATH"""
    print("\nTesting FFmpeg availability...")
    
    try:
        import subprocess
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print("✓ FFmpeg is available in system PATH")
            return True
        else:
            print("✗ FFmpeg command failed")
            return False
    except subprocess.TimeoutExpired:
        print("✗ FFmpeg command timed out")
        return False
    except FileNotFoundError:
        print("✗ FFmpeg not found in system PATH")
        print("  Please install FFmpeg and add it to your PATH")
        print("  Download from: https://ffmpeg.org/download.html")
        return False
    except Exception as e:
        print(f"✗ FFmpeg test failed: {e}")
        return False

def test_whisper_model():
    """Test if Whisper model can be loaded"""
    print("\nTesting Whisper model loading...")
    
    try:
        import whisper
        print("Loading Whisper base model (this may take a moment)...")
        model = whisper.load_model("base")
        print("✓ Whisper base model loaded successfully")
        return True
    except Exception as e:
        print(f"✗ Whisper model loading failed: {e}")
        return False

def test_google_translate():
    """Test Google Translate functionality"""
    print("\nTesting Google Translate...")
    
    try:
        from googletrans import Translator
        translator = Translator()
        
        # Test translation
        result = translator.translate("Hello world", dest='es')
        if result.text:
            print(f"✓ Google Translate working: 'Hello world' -> '{result.text}'")
            return True
        else:
            print("✗ Google Translate returned empty result")
            return False
    except Exception as e:
        print(f"✗ Google Translate test failed: {e}")
        print("  This might be due to network issues or rate limiting")
        return False

def test_utils():
    """Test utility functions"""
    print("\nTesting utility functions...")
    
    try:
        from utils import VideoProcessor, LanguageUtils, FileManager
        
        # Test URL validation
        test_urls = [
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "https://youtu.be/dQw4w9WgXcQ",
            "https://www.facebook.com/video",
            "https://www.tiktok.com/@user/video/123",
            "https://invalid-site.com/video"
        ]
        
        for url in test_urls[:4]:  # Test first 4 (valid URLs)
            if VideoProcessor.is_supported_url(url):
                platform = VideoProcessor.extract_platform_name(url)
                print(f"✓ URL validation working: {url} -> {platform}")
            else:
                print(f"✗ URL validation failed for: {url}")
                return False
        
        # Test invalid URL
        if not VideoProcessor.is_supported_url(test_urls[4]):
            print("✓ Invalid URL correctly rejected")
        else:
            print("✗ Invalid URL incorrectly accepted")
            return False
        
        # Test language utilities
        if LanguageUtils.is_supported_language('en'):
            lang_name = LanguageUtils.get_language_name('en')
            print(f"✓ Language utilities working: 'en' -> '{lang_name}'")
        else:
            print("✗ Language utilities failed")
            return False
        
        # Test file manager
        temp_dir = FileManager.create_temp_directory()
        if os.path.exists(temp_dir):
            print(f"✓ Temp directory created: {temp_dir}")
            if FileManager.cleanup_temp_directory(temp_dir):
                print("✓ Temp directory cleaned up")
            else:
                print("✗ Temp directory cleanup failed")
                return False
        else:
            print("✗ Temp directory creation failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Utility functions test failed: {e}")
        return False

def test_flask_app():
    """Test if Flask app can start"""
    print("\nTesting Flask app startup...")
    
    try:
        # Import app without running it
        import app
        print("✓ Flask app imported successfully")
        
        # Test if app has required routes
        required_routes = ['/', '/api/process', '/api/status/<task_id>', 
                          '/api/languages', '/api/download/<task_id>/<file_type>']
        
        app_routes = [str(rule) for rule in app.app.url_map.iter_rules()]
        
        for route in required_routes:
            # Simple check if route pattern exists
            route_exists = any(route.replace('<task_id>', '').replace('<file_type>', '') in app_route 
                             for app_route in app_routes)
            if route_exists:
                print(f"✓ Route exists: {route}")
            else:
                print(f"✗ Route missing: {route}")
                return False
        
        return True
        
    except Exception as e:
        print(f"✗ Flask app test failed: {e}")
        return False

def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("Video Subtitle Translator - System Test")
    print("=" * 60)
    
    tests = [
        ("Package Imports", test_imports),
        ("FFmpeg Availability", test_ffmpeg),
        ("Whisper Model", test_whisper_model),
        ("Google Translate", test_google_translate),
        ("Utility Functions", test_utils),
        ("Flask Application", test_flask_app)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"✗ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        icon = "✓" if result else "✗"
        print(f"{icon} {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your system is ready to run the Video Subtitle Translator.")
        print("\nTo start the application, run:")
        print("  python app.py")
        print("\nOr use the startup script:")
        print("  start.bat")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please fix the issues before running the application.")
        print("\nCommon solutions:")
        print("- Install missing packages: pip install -r requirements.txt")
        print("- Install FFmpeg and add to PATH")
        print("- Check internet connection for translation services")
    
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)