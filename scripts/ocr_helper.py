"""
OCR Helper Script
Processes dictionary page images and extracts text with proper BCS diacritics.
Can be used as a standalone script or imported as a module.
"""

import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
from pathlib import Path
import sys


def preprocess_image(img, debug=True):
    """
    Enhance image for better OCR results.
    
    Args:
        img: PIL Image object
        
    Returns:
        Enhanced PIL Image object
    """
    # Increase contrast
    enhancer = ImageEnhance.Contrast(img)
    img_enhanced = enhancer.enhance(2.0)

    if debug:
        img_enhanced.show()
    
    # Sharpen
    img_enhanced = img_enhanced.filter(ImageFilter.SHARPEN)

    if debug:
        img_enhanced.show()
    
    return img_enhanced


def extract_theme_from_text(text):
    """
    Extract the theme/topic from OCR text (first word/line).
    
    Args:
        text: OCR output text
        
    Returns:
        Theme string (lowercased, cleaned)
    """
    lines = text.strip().split('\n')
    if lines:
        # First non-empty line is typically the theme
        theme = lines[0].strip().lower()
        # Clean up for filename (remove special chars)
        theme = ''.join(c for c in theme if c.isalnum() or c in '-_')
        return theme
    return "unknown"


def process_image(image_path, output_dir, lang='eng+hrv', save_preprocessed=False):
    """
    Process a single dictionary page image with OCR.
    
    Args:
        image_path: Path to image file
        output_dir: Directory to save OCR output
        lang: Tesseract language codes (default: 'eng+hrv')
        save_preprocessed: Whether to save the enhanced image
        
    Returns:
        tuple: (theme, output_file_path)
    """
    image_path = Path(image_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load and preprocess image
    print(f"Processing {image_path.name}...")
    img = Image.open(image_path)
    img_enhanced = preprocess_image(img)
    
    # Run OCR
    text = pytesseract.image_to_string(img_enhanced, lang=lang)
    
    # Extract theme for filename
    theme = extract_theme_from_text(text)
    
    # Save OCR output
    output_file = output_dir / f"{theme}.txt"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(text)
    
    print(f"  → Saved to {output_file}")
    
    # Optionally save preprocessed image
    if save_preprocessed:
        preprocessed_file = output_dir / f"{theme}_enhanced.jpg"
        img_enhanced.save(preprocessed_file)
        print(f"  → Preprocessed image: {preprocessed_file}")
    
    return theme, output_file


def process_directory(input_dir, output_dir, lang='eng+hrv', save_preprocessed=False):
    """
    Process all images in a directory.
    
    Args:
        input_dir: Directory containing dictionary page images
        output_dir: Directory to save OCR outputs
        lang: Tesseract language codes
        save_preprocessed: Whether to save enhanced images
        
    Returns:
        list: List of (theme, output_file) tuples
    """
    input_dir = Path(input_dir)
    
    # Supported image extensions
    image_extensions = {'.jpg', '.jpeg', '.png', '.heic', '.heif'}
    
    # Find all images
    image_files = [f for f in input_dir.iterdir() 
                   if f.suffix.lower() in image_extensions]
    
    if not image_files:
        print(f"No images found in {input_dir}")
        return []
    
    print(f"Found {len(image_files)} images to process\n")
    
    results = []
    for image_file in sorted(image_files):
        try:
            theme, output_file = process_image(
                image_file, 
                output_dir, 
                lang=lang,
                save_preprocessed=save_preprocessed
            )
            results.append((theme, output_file))
        except Exception as e:
            print(f"  ✗ Error processing {image_file.name}: {e}")
    
    print(f"\n✓ Processed {len(results)} images successfully")
    return results


def main():
    """
    Command-line interface for standalone usage.
    """
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Extract text from dictionary page images using OCR'
    )
    parser.add_argument(
        'input',
        help='Input image file or directory'
    )
    parser.add_argument(
        '-o', '--output',
        default='data/ocr_output',
        help='Output directory for text files (default: data/ocr_output)'
    )
    parser.add_argument(
        '-l', '--lang',
        default='eng+hrv',
        help='Tesseract language codes (default: eng+hrv)'
    )
    parser.add_argument(
        '--save-preprocessed',
        action='store_true',
        help='Save preprocessed/enhanced images'
    )
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    
    if input_path.is_file():
        # Process single image
        process_image(
            input_path, 
            args.output, 
            lang=args.lang,
            save_preprocessed=args.save_preprocessed
        )
    elif input_path.is_dir():
        # Process directory
        process_directory(
            input_path, 
            args.output, 
            lang=args.lang,
            save_preprocessed=args.save_preprocessed
        )
    else:
        print(f"Error: {input_path} is not a valid file or directory")
        sys.exit(1)


if __name__ == '__main__':
    main()