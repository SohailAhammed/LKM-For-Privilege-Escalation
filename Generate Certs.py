import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import os
from reportlab.pdfgen import canvas

def generate_certificates():
    # 1. Read the provided CSV, skipping the first 5 empty/title rows
    csv_file = 'Participants list music competitions.xlsx - Sheet1.csv'
    df = pd.read_csv(csv_file, skiprows=5)

    # 2. Extract names from the three categories (Solo, Jodi, Group)
    # Based on the CSV structure, names are located in specific columns
    names = []
    
    # Extracting from all columns that contain 'NAME' in their header or data
    for col in df.columns:
        col_data = df[col].dropna().astype(str).tolist()
        for item in col_data:
            # Filter out headers, empty strings, and obvious non-names like departments
            if item.strip() and item != 'NAME' and item not in ['AIML', 'DS', '3rd', '2nd', '3RD', '2ND']:
                # Basic check to skip registration numbers (which start with digits)
                if not item[0].isdigit() and len(item) > 2:
                    names.append(item.strip())

    # Remove duplicates so no one gets two certificates
    names = list(set(names))
    print(f"Found {len(names)} unique participants.")

    template_path = 'image_9aaabd.png'
    output_pdf = 'All_Certificates_Compiled.pdf'
    temp_dir = 'temp_certs'
    os.makedirs(temp_dir, exist_ok=True)

    # 3. Load font (Adjust "arial.ttf" to an available font on your system, e.g., "DejaVuSans.ttf" on Linux)
    try:
        font = ImageFont.truetype("arial.ttf", 80)
    except IOError:
        print("Standard font not found, falling back to default. For better results, provide a valid .ttf font path.")
        font = ImageFont.load_default()

    image_files = []

    # 4. Generate individual certificate images
    for i, name in enumerate(names):
        img = Image.open(template_path)
        draw = ImageDraw.Draw(img)

        # --- CONFIGURE THESE COORDINATES ---
        # You will need to adjust x and y to place the name exactly on the blank line of your template
        text_x = 800
        text_y = 600 
        # -----------------------------------

        # Optional: Auto-center the text based on image width
        # text_bbox = draw.textbbox((0, 0), name, font=font)
        # text_width = text_bbox[2] - text_bbox[0]
        # text_x = (img.width - text_width) / 2

        draw.text((text_x, text_y), name, fill="black", font=font)

        temp_file = os.path.join(temp_dir, f'cert_{i}.png')
        img.save(temp_file)
        image_files.append(temp_file)

    # 5. Compile all images into a single PDF
    if image_files:
        first_img = Image.open(image_files[0])
        width, height = first_img.size

        c = canvas.Canvas(output_pdf, pagesize=(width, height))

        for img_file in image_files:
            c.drawImage(img_file, 0, 0, width, height)
            c.showPage() # Starts a new page for the next certificate

        c.save()
        print(f"\nSuccess! All certificates have been compiled into '{output_pdf}'")

    # 6. Cleanup the temporary image files
    for file in image_files:
        os.remove(file)
    os.rmdir(temp_dir)

if __name__ == "__main__":
    generate_certificates()