import os

def initialize_media_directory():
    """Create media directory in the root directory if it doesn't exist"""
    media_dir = os.path.join(os.path.dirname(__file__), "media")
    if not os.path.exists(media_dir):
        os.makedirs(media_dir)
        # print(f"Created media directory at: {media_dir}")
    return media_dir

# Function to create audio directory
def initialize_audio_directory():
    """Create audio directory in the root directory if it doesn't exist"""
    audio_dir = os.path.join(os.path.dirname(__file__), "audio")
    if not os.path.exists(audio_dir):
        os.makedirs(audio_dir)
    return audio_dir