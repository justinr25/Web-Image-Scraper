import os
import uuid
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

def scrape_images(url, save_dir):
    """
    Downloads the HTML of a webpage, finds all images, and saves them to save_dir.
    Returns: A list of dictionaries containing info about each downloaded image.
    """

    # prevent 403 forbidden errors by sending a user-agent header
    headers = {'User-Agent': 'Mozilla/5.0'}

    # download webpage
    response = requests.get(url, headers=headers)
    response.raise_for_status()

    # parse the downlaoded html with BeautifulSoup
    soup = BeautifulSoup(response.text, 'html.parser')

    # find all image tags
    img_tags = soup.find_all('img')

    # create directory to save images
    os.makedirs(save_dir, exist_ok=True)
    downloaded_images = []


    # download each image
    for img_tag in img_tags:
        # check standard src and lazy-loaded data-src
        src = img_tag.get('src') or img_tag.get('data-src')
        
        # if those fail, try extracting the first URL from a srcset
        if not src and img_tag.get('srcset'):
            # srcset format: "img1.png 1x, img2.png 2x" -> split by comma, take first chunk, strip spaces, split by space, take url
            src = img_tag.get('srcset').split(',')[0].strip().split(' ')[0]
            
        src = src or ""

        # skip image if unable to find URL
        if not src:
            continue
            
        # convert relative URL to absolute URL
        img_url = urljoin(url, src)

        try:
            # download image data
            img_response = requests.get(img_url, headers=headers, timeout=10)

            # skip if too tiny
            if len(img_response.content) < 1000:
                continue

            # generate unique filename so images from different sites don't overwrite each other
            filename = f'{uuid.uuid4().hex[:12]}.jpg'
            filepath = os.path.join(save_dir, filename)

            # save data to file
            with open(filepath, 'wb') as f:
                f.write(img_response.content)

            # keep track of downloaded image
            downloaded_images.append({
                'filename': filename,
                'original_url': img_url,
                'alt_text': img_tag.get('alt', '')
            })

        except Exception:
            # if image fails to download, skip it and try the next
            continue

    return downloaded_images


if __name__ == '__main__':
    # prompt user for URL
    test_url = input('Enter the URL of the website you want to scrape: ')

    # define folder to save images to 
    test_folder = 'test_images'

    # scrape images
    print(f'Scraping images from {test_url}...')
    images = scrape_images(test_url, test_folder)

    # print results
    print(f'Found {len(images)} images.')
    for img in images:
        print(f'  - {img['filename']}: {img['original_url']}')


# future improvements:
# - dynamic extension handling
# - scraping single page applications (loads images after page loads)
# - asynchronous downloads