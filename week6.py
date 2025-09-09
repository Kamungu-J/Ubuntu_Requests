import os
import requests
from urllib.parse import urlparse
import hashlib
import re

# Directory to save images
SAVE_DIR = "Fetched_Images"

# Create the directory if it doesn't exist (Ubuntu principle: sharing, organizing)
os.makedirs(SAVE_DIR, exist_ok=True)

def sanitize_filename(filename):
    """
    Replace invalid characters in filenames with underscores.
    This ensures the file can be safely saved on any OS.
    """
    return re.sub(r'[^a-zA-Z0-9_\-\.]', '_', filename)

def get_filename_from_url(url, content):
    """
    Extract filename from the URL.
    If the URL does not provide a filename, generate a unique one using the image content hash.
    This avoids name collisions and helps organize images.
    """
    path = urlparse(url).path
    filename = os.path.basename(path)
    
    if not filename or '.' not in filename:
        # Generate filename from content hash if URL doesn't provide one
        filename = hashlib.md5(content).hexdigest() + ".jpg"
    
    # Sanitize filename for safety
    filename = sanitize_filename(filename)
    return filename

def image_already_exists(content):
    """
    Check if an image with the same content hash already exists.
    This prevents downloading duplicate images (Ubuntu principle: respect resources).
    """
    new_hash = hashlib.md5(content).hexdigest()
    for existing_file in os.listdir(SAVE_DIR):
        try:
            with open(os.path.join(SAVE_DIR, existing_file), "rb") as f:
                if hashlib.md5(f.read()).hexdigest() == new_hash:
                    return True
        except:
            continue
    return False

def download_image(url):
    """
    Download an image from the provided URL.
    Performs safety checks and handles errors gracefully.
    """
    try:
        # Add a User-Agent header to identify our program politely to servers
        headers = {"User-Agent": "UbuntuImageFetcher/1.0 (+https://example.com)"}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  # Check for HTTP errors

        # Ensure the response is actually an image
        content_type = response.headers.get("Content-Type", "")
        if "image" not in content_type:
            print(f"Skipped: URL does not point to an image - {url}")
            return

        # Optional precaution: skip very large files (>10MB)
        content_length = response.headers.get("Content-Length")
        if content_length and int(content_length) > 10 * 1024 * 1024:
            print(f"Skipped: Image too large - {url}")
            return

        # Prevent duplicates
        if image_already_exists(response.content):
            print(f"Skipped: Duplicate image detected - {url}")
            return

        # Determine a safe filename for saving
        filename = get_filename_from_url(url, response.content)
        filepath = os.path.join(SAVE_DIR, filename)

        # Save the image in binary mode
        with open(filepath, "wb") as f:
            f.write(response.content)
        
        print(f"Downloaded and saved: {filename}")

    except requests.exceptions.RequestException as e:
        # Gracefully handle network or HTTP errors
        print(f"Failed to fetch {url}. Reason: {e}")

def main():
    """
    Main function: prompt the user for one or multiple image URLs and download them.
    Ubuntu principles:
    - Community: connecting to shared resources on the internet.
    - Respect: handling errors gracefully.
    - Sharing: saving images in an organized folder for later appreciation.
    """
    urls_input = input("Enter image URL(s), separated by commas if multiple: ")
    urls = [url.strip() for url in urls_input.split(",")]

    for url in urls:
        download_image(url)

if __name__ == "__main__":
    main()
