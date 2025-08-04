#!/usr/bin/env python3
"""
QR Code Generator for invitat.io.qr project
Overlays QR codes on a template image based on CSV data
"""

import csv
import os
import qrcode
from PIL import Image, ImageDraw, ImageFont
import pandas as pd
import barcode
from barcode.writer import ImageWriter
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader


def load_template_image(template_path):
    """Load the template image"""
    try:
        template = Image.open(template_path)
        print(f"Template loaded: {template_path}")
        return template
    except Exception as e:
        print(f"Error loading template: {e}")
        return None


def generate_qr_code(data, size=(200, 200), fill_color="black", back_color="white"):
    """Generate QR code from data with customizable colors"""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    qr_img = qr.make_image(fill_color=fill_color, back_color=back_color)
    qr_img = qr_img.resize(size, Image.Resampling.LANCZOS)
    return qr_img


def overlay_qr_on_template(template, qr_code, position=(100, 100)):
    """Overlay QR code on template image"""
    # Create a copy of the template
    result = template.copy()
    
    # Paste QR code on the template
    result.paste(qr_code, position)
    
    return result


def add_text_to_image(image, text, position=(50, 50), font_size=24, font_color="black"):
    """Add text overlay to image"""
    # Create a copy of the image
    result = image.copy()
    draw = ImageDraw.Draw(result)
    
    try:
        # Try to use a nice font
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        try:
            # Fallback to a default font
            font = ImageFont.load_default()
        except:
            # If all else fails, use basic font
            font = None
    
    # Add text to image
    draw.text(position, text, fill=font_color, font=font)
    
    return result


def generate_barcode(data, size=(200, 50)):
    """Generate barcode from data"""
    try:
        # Use Code128 barcode format (most common)
        # Set write_text=False to remove the text below the barcode
        code = barcode.get('code128', str(data), writer=ImageWriter())
        
        # Generate barcode image in memory without text
        buffer = BytesIO()
        code.write(buffer, options={'write_text': False})
        buffer.seek(0)
        
        # Open the barcode image and resize it
        barcode_img = Image.open(buffer)
        barcode_img = barcode_img.resize(size, Image.Resampling.LANCZOS)
        
        return barcode_img
    except Exception as e:
        print(f"Error generating barcode for '{data}': {e}")
        # Return a blank image if barcode generation fails
        blank_img = Image.new('RGB', size, 'white')
        return blank_img


def overlay_barcode_on_template(template, barcode_img, position=(300, 400)):
    """Overlay barcode on template image"""
    # Create a copy of the template
    result = template.copy()
    
    # Paste barcode on the template
    result.paste(barcode_img, position)
    
    return result


def create_pdf_from_images(image_paths, output_pdf_path, images_per_page=4, page_size="letter", 
                          orientation="portrait", margin_inches=0.5, spacing_inches=0.1):
    """Create a printable PDF from generated images with flexible layout options
    
    Args:
        image_paths: List of image file paths
        output_pdf_path: Output PDF file path
        images_per_page: Number of images per page (1, 2, 3, 4, 6, 8, 9, 12, 16)
        page_size: Page size ("letter", "a4", "legal", "tabloid")
        orientation: Page orientation ("portrait", "landscape")
        margin_inches: Margin size in inches
        spacing_inches: Spacing between images in inches
    """
    try:
        # Define page sizes in points (72 points = 1 inch)
        page_sizes = {
            "letter": (612, 792),    # 8.5" x 11"
            "a4": (595, 842),        # 8.27" x 11.69"
            "legal": (612, 1008),    # 8.5" x 14"
            "tabloid": (792, 1224)   # 11" x 17"
        }
        
        # Get page dimensions
        if page_size.lower() in page_sizes:
            page_width, page_height = page_sizes[page_size.lower()]
        else:
            page_width, page_height = page_sizes["letter"]  # Default to letter
        
        # Handle orientation
        if orientation.lower() == "landscape":
            page_width, page_height = page_height, page_width
        
        # Calculate margins and spacing in points
        margin = margin_inches * 72
        spacing = spacing_inches * 72
        
        available_width = page_width - (2 * margin)
        available_height = page_height - (2 * margin)
        
        # Define grid layouts for different images_per_page options
        layout_configs = {
            1: (1, 1),   # 1 column, 1 row
            2: (1, 2),   # 1 column, 2 rows
            3: (1, 3),   # 1 column, 3 rows
            4: (2, 2),   # 2 columns, 2 rows
            6: (2, 3),   # 2 columns, 3 rows
            8: (2, 4),   # 2 columns, 4 rows
            9: (3, 3),   # 3 columns, 3 rows
            12: (3, 4),  # 3 columns, 4 rows
            16: (4, 4)   # 4 columns, 4 rows
        }
        
        # Get layout or default to 2x2
        if images_per_page in layout_configs:
            cols, rows = layout_configs[images_per_page]
        else:
            cols, rows = 2, 2  # Default to 4 images per page
            images_per_page = 4
        
        # Calculate image size accounting for spacing
        total_spacing_width = (cols - 1) * spacing
        total_spacing_height = (rows - 1) * spacing
        
        img_width = (available_width - total_spacing_width) / cols
        img_height = (available_height - total_spacing_height) / rows
        
        # Create PDF
        c = canvas.Canvas(output_pdf_path, pagesize=(page_width, page_height))
        
        for i, image_path in enumerate(image_paths):
            # Calculate position in grid
            page_index = i // images_per_page
            position_in_page = i % images_per_page
            
            # Start new page if needed
            if position_in_page == 0 and i > 0:
                c.showPage()
            
            # Calculate x, y position for this image with spacing
            col = position_in_page % cols
            row = position_in_page // cols
            
            x = margin + (col * (img_width + spacing))
            y = page_height - margin - ((row + 1) * img_height) - (row * spacing)
            
            # Load and add image to PDF
            try:
                img = Image.open(image_path)
                
                # Calculate scaling to maintain aspect ratio
                img_ratio = img.width / img.height
                target_ratio = img_width / img_height
                
                if img_ratio > target_ratio:
                    # Image is wider, scale by width
                    scaled_width = img_width
                    scaled_height = img_width / img_ratio
                else:
                    # Image is taller, scale by height
                    scaled_height = img_height
                    scaled_width = img_height * img_ratio
                
                # Center the image in its allocated space
                x_offset = (img_width - scaled_width) / 2
                y_offset = (img_height - scaled_height) / 2
                
                c.drawImage(image_path, x + x_offset, y + y_offset, 
                           width=scaled_width, height=scaled_height)
                           
            except Exception as e:
                print(f"Error adding image {image_path} to PDF: {e}")
                # Draw a placeholder rectangle
                c.rect(x, y, img_width, img_height)
                c.drawString(x + 10, y + img_height/2, f"Error: {os.path.basename(image_path)}")
        
        c.save()
        print(f"PDF created successfully: {output_pdf_path}")
        return True
        
    except Exception as e:
        print(f"Error creating PDF: {e}")
        return False


def process_csv_and_generate_images(csv_path, template_path, output_dir="output", qr_position=(100, 100), qr_size=(200, 200), 
                                   text_column=None, text_position=(50, 50), text_font_size=24, text_color="black",
                                   qr_column="url", qr_fill_color="black", qr_back_color="white",
                                   barcode_column=None, barcode_position=(300, 400), barcode_size=(200, 50),
                                   create_pdf=False, images_per_page=4, pdf_page_size="letter", 
                                   pdf_orientation="portrait", pdf_margin=0.5, pdf_spacing=0.1):
    """Process CSV file and generate images with QR codes, optional text overlay, optional barcode, and optional PDF"""
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Load template
    template = load_template_image(template_path)
    if template is None:
        return
    
    try:
        # Read CSV file
        df = pd.read_csv(csv_path)
        print(f"Processing {len(df)} records from CSV...")
        
        generated_images = []  # Track generated image paths for PDF creation
        
        for index, row in df.iterrows():
            # Get QR data from specified column or fallback to URL or all data
            if qr_column and qr_column in row and pd.notna(row[qr_column]):
                qr_data = str(row[qr_column])
            elif 'url' in row and pd.notna(row['url']):
                qr_data = str(row['url'])
            else:
                # Fallback: Use all row data as JSON-like string
                qr_data = ', '.join([f"{k}: {v}" for k, v in row.items() if pd.notna(v)])
            
            # Generate QR code with custom colors
            qr_code = generate_qr_code(qr_data, size=qr_size, fill_color=qr_fill_color, back_color=qr_back_color)
            
            # Overlay QR on template
            final_image = overlay_qr_on_template(template, qr_code, position=qr_position)
            
            # Add text overlay if specified
            if text_column and text_column in row and pd.notna(row[text_column]):
                text_to_add = str(row[text_column])
                final_image = add_text_to_image(final_image, text_to_add, text_position, text_font_size, text_color)
            
            # Add barcode overlay if specified
            if barcode_column and barcode_column in row and pd.notna(row[barcode_column]):
                barcode_data = str(row[barcode_column])
                barcode_img = generate_barcode(barcode_data, size=barcode_size)
                final_image = overlay_barcode_on_template(final_image, barcode_img, position=barcode_position)
            
            # Save image with a meaningful name
            if 'name' in row:
                # Use name for filename if available
                safe_name = "".join(c for c in str(row['name']) if c.isalnum() or c in (' ', '-', '_')).rstrip()
                output_filename = f"invitation_{safe_name.replace(' ', '_')}.jpg"
            else:
                output_filename = f"invitation_{index + 1}.jpg"
            
            output_path = os.path.join(output_dir, output_filename)
            final_image.save(output_path, "JPEG", quality=95)
            generated_images.append(output_path)  # Add to list for PDF creation
            
            print(f"Generated: {output_filename}")
            
        print(f"All images saved to '{output_dir}' directory")
        
        # Create PDF if requested
        if create_pdf and generated_images:
            pdf_filename = f"invitations_{pdf_page_size}_{pdf_orientation}_{len(generated_images)}_images.pdf"
            pdf_path = os.path.join(output_dir, pdf_filename)
            
            print(f"Creating PDF with {images_per_page} images per page ({pdf_page_size}, {pdf_orientation})...")
            if create_pdf_from_images(generated_images, pdf_path, images_per_page, 
                                    pdf_page_size, pdf_orientation, pdf_margin, pdf_spacing):
                print(f"PDF created: {pdf_filename}")
            else:
                print("Failed to create PDF")
        
    except Exception as e:
        print(f"Error processing CSV: {e}")


def main():
    """Main function"""
    print("QR Code Image Generator")
    print("=" * 30)
    
    # Configuration - you can modify these values
    template_path = "images/plantilla.jpg"
    csv_path = "data.csv"
    output_dir = "output"
    qr_position = (100, 100)  # (x, y) position for QR code on template
    qr_size = (200, 200)      # (width, height) size of QR code
    
    # QR Code content and color configuration
    qr_column = "url"         # CSV column to use for QR code data
    qr_fill_color = "black"   # QR code color
    qr_back_color = "white"   # QR code background color
    
    # Text overlay configuration
    text_column = "name"      # CSV column to use for text (set to None to disable)
    text_position = (50, 50)  # (x, y) position for text on template
    text_font_size = 24       # Font size for text
    text_color = "black"      # Text color
    
    # Barcode configuration
    barcode_column = "id"     # CSV column to use for barcode (set to None to disable)
    barcode_position = (300, 400)  # (x, y) position for barcode on template
    barcode_size = (200, 50)  # (width, height) size of barcode
    
    # PDF configuration
    create_pdf = True         # Create a combined PDF (True/False)
    images_per_page = 4       # Images per PDF page (1, 2, 3, 4, 6, 8, 9, 12, 16)
    pdf_page_size = "letter"  # Page size: "letter", "a4", "legal", "tabloid"
    pdf_orientation = "portrait"  # Orientation: "portrait", "landscape"
    pdf_margin = 0.5          # Margin size in inches
    pdf_spacing = 0.1         # Spacing between images in inches
    
    # Check if files exist
    if not os.path.exists(template_path):
        print(f"Template image not found: {template_path}")
        return
    
    if not os.path.exists(csv_path):
        print(f"CSV file not found: {csv_path}")
        print("Please create a CSV file with your data.")
        return
    
    # Process and generate images
    process_csv_and_generate_images(csv_path, template_path, output_dir, qr_position, qr_size,
                                   text_column, text_position, text_font_size, text_color,
                                   qr_column, qr_fill_color, qr_back_color,
                                   barcode_column, barcode_position, barcode_size,
                                   create_pdf, images_per_page, pdf_page_size, 
                                   pdf_orientation, pdf_margin, pdf_spacing)


if __name__ == "__main__":
    main()
