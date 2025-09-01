import pandas as pd
import google.generativeai as genai
import os
from dotenv import load_dotenv
from PIL import Image
import io

# Load environment variables from .env file
load_dotenv()

# Configure the API key
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY not found. Please make sure you have created the .env file")
genai.configure(api_key=api_key)

# Path to the image file
image_path = r"E:\AnPhan\WS\Bingo\tesseract_test.png" # << CHANGE THE IMAGE FILENAME IF NEEDED

# Create a clear prompt for the AI
# This is the most important step to ensure accurate results
prompt = """
B?n l? m?t chuy?n gia tr?ch xu?t d? li?u th?ng minh.

**B?i c?nh quan tr?ng:** H?nh ?nh ???c cung c?p c? th? l? m?t b?c ?nh ch?p m?n h?nh, ch?a nhi?u c?a s?, menu, ho?c c?c y?u t? n?n kh?ng li?n quan. Nhi?m v? c?a b?n l? x?c ??nh v? **ch? t?p trung v?o b?ng d? li?u ch?nh** trong ?nh. B?ng d? li?u n?y th??ng ch?a th?ng tin v? thu?c, v?i c?c c?t nh? "M? s?", "T?n", "Ho?t ch?t", "?VT", v? "T?n kho". H?y b? qua t?t c? c?c v?n b?n ho?c s? li?u kh?c b?n ngo?i b?ng n?y.

**Nhi?m v?:** Tr?ch xu?t to?n b? d? li?u t? b?ng ?? v? tr? v? d??i d?ng m?t chu?i v?n b?n ??nh d?ng CSV.

**Y?u c?u ??nh d?ng ??u ra (r?t nghi?m ng?t):**
1. D?ng ??u ti?n ph?i l? header (ti?u ?? c?t). D?a v?o h?nh ?nh, c?c c?t c? th? l?: M? s?,T?n,Ho?t ch?t,?VT,Th?nh ti?n. H?y t? nh?n d?ng c?c c?t ch?nh x?c t? h?nh ?nh.
2. M?i d?ng ti?p theo t??ng ?ng v?i m?t h?ng d? li?u trong b?ng.
3. S? d?ng d?u ph?y (,) ?? ph?n c?ch c?c c?t.
4. N?u gi? tr? trong m?t ? c? ch?a d?u ph?y, h?y ??t to?n b? gi? tr? ?? trong d?u ngo?c k?p "".
5. **Quan tr?ng nh?t:** Kh?ng th?m b?t k? l?i gi?i th?ch, l?i ch?o, hay ghi ch? n?o kh?c. Ch? tr? v? duy nh?t n?i dung CSV.
"""

try:
    # Open the image
    img = Image.open(image_path)

    # Initialize the Gemini Vision model
    # Using 'gemini-1.5-flash-latest' which is fast and efficient for vision tasks
    model = genai.GenerativeModel('gemini-1.5-flash-latest')

    print("Sending image to Gemini for processing...")
    
    # Send the prompt and image to the API
    response = model.generate_content([prompt, img])

    # Get the returned text result
    csv_text = response.text.strip()
    
    # Sometimes the AI returns the result in a markdown code block, so it needs to be cleaned
    csv_text = csv_text.replace('```csv', '').replace('```', '').strip()

    print("\n--- CSV data received from Gemini ---")
    print(csv_text)
    print("---------------------------------------")

    # Use pandas to read the CSV string and create a DataFrame
    # io.StringIO allows pandas to read a string as if it were a file
    df = pd.read_csv(io.StringIO(csv_text))

    # Export to CSV and Excel files
    df.to_csv('inventory_gemini.csv', index=False, encoding='utf-8-sig')
    #df.to_excel('inventory_gemini.xlsx', index=False)

    print("\nSuccess! Data has been extracted and saved to the following files:")
    print("- inventory_gemini.csv")
    # print("- inventory_gemini.xlsx")

except Exception as e:
    print(f"\nAn error occurred: {e}")