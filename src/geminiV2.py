import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import os
import threading
import pandas as pd
import google.generativeai as genai
from dotenv import load_dotenv
from PIL import Image
import io

# --- CORE PROCESSING LOGIC (UPDATED WITH ENGLISH COMMENTS/STRINGS) ---

# Load environment variables from the .env file
load_dotenv()

def configure_api():
    """Configures the API key from environment variables."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return False, "GOOGLE_API_KEY not found in .env file."
    try:
        genai.configure(api_key=api_key)
        return True, "API configured successfully."
    except Exception as e:
        return False, f"Failed to configure API: {e}"

def process_images_sequentially(image_paths, update_status_callback):
    """
    Processes images sequentially, making one API call per image and combining the results.
    """
    try:
        update_status_callback("Initializing Gemini model...")
        model = genai.GenerativeModel('gemini-1.5-flash-latest')

        # This prompt is optimized for processing ONE image at a time.
        prompt = """
        B?n l? m?t chuy?n gia tr?ch xu?t d? li?u th?ng minh.

        **B?i c?nh quan tr?ng:** H?nh ?nh ???c cung c?p c? th? l? m?t b?c ?nh ch?p m?n h?nh, ch?a nhi?u c?a s?, menu, ho?c c?c y?u t? n?n kh?ng li?n quan. Nhi?m v? c?a b?n l? x?c ??nh v? **ch? t?p trung v?o b?ng d? li?u ch?nh** trong ?nh. B?ng d? li?u n?y th??ng ch?a th?ng tin v? thu?c, v?i c?c c?t nh? "M? s?", "T?n", "Ho?t ch?t", "?VT", v? "T?n kho". H?y b? qua t?t c? c?c v?n b?n ho?c s? li?u kh?c b?n ngo?i b?ng n?y.

        **Nhi?m v?:** Tr?ch xu?t to?n b? d? li?u t? b?ng ?? v? tr? v? d??i d?ng m?t chu?i v?n b?n ??nh d?ng CSV.

        **Y?u c?u ??nh d?ng ??u ra (r?t nghi?m ng?t):**
        1. D?ng ??u ti?n ph?i l? header (ti?u ?? c?t). D?a v?o h?nh ?nh, c?c c?t c? th? l?: M? s?,T?n,Ho?t ch?t,?VT,.T?n kho. H?y t? nh?n d?ng c?c c?t ch?nh x?c t? h?nh ?nh.
        2. M?i d?ng ti?p theo t??ng ?ng v?i m?t h?ng d? li?u trong b?ng.
        3. S? d?ng '@' ?? ph?n c?ch c?c c?t.
        4. **R?t quan tr?ng:** N?u gi? tr? trong m?t ? c? ch?a d?u ph?y (,), h?y ??t to?n b? gi? tr? ?? trong d?u ngo?c k?p ("").
        5. **Quan tr?ng nh?t:** Kh?ng th?m b?t k? l?i gi?i th?ch, l?i ch?o, hay ghi ch? n?o kh?c. Ch? tr? v? duy nh?t n?i dung CSV.
        """
        
        all_dataframes = []
        total_images = len(image_paths)

        for i, path in enumerate(image_paths):
            filename = os.path.basename(path)
            update_status_callback(f"--- Processing image {i+1}/{total_images}: {filename} ---")
            
            try:
                img = Image.open(path)
                
                update_status_callback(f"[{filename}] Sending image to Gemini...")
                response = model.generate_content([prompt, img])
                print(response)
                # Clean up the response text from markdown formatting
                csv_text = response.text.strip().replace('```csv', '').replace('```', '').strip()
                print(csv_text)
                if csv_text:
                    # Convert the CSV string to a DataFrame to standardize the data
                    df = pd.read_csv(io.StringIO(csv_text))
                    all_dataframes.append(df)
                    update_status_callback(f"[{filename}] Success, extracted {len(df)} rows.")
                else:
                    update_status_callback(f"[{filename}] Warning: No CSV data received from Gemini.")

            except Exception as e:
                update_status_callback(f"[{filename}] Error: {e}")
        
        if not all_dataframes:
            update_status_callback("Processing finished, but no data was extracted.")
            return None
        
        # Concatenate all individual DataFrames into a single one
        update_status_callback("Combining all extracted data...")
        final_df = pd.concat(all_dataframes, ignore_index=True)
        return final_df

    except Exception as e:
        error_message = f"A critical error occurred during processing: {e}"
        update_status_callback(error_message)
        messagebox.showerror("Processing Error", error_message)
        return None

# --- USER INTERFACE (UI) ---

class ImageProcessorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image to CSV Extractor")
        self.root.geometry("600x450")

        self.input_folder_path = ""
        self.output_file_path = ""

        # --- UI Elements ---
        main_frame = tk.Frame(root, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Input Folder Selection
        input_frame = tk.LabelFrame(main_frame, text="1. Select Image Folder", padx=10, pady=10)
        input_frame.pack(fill=tk.X, pady=5)
        
        self.input_label = tk.Label(input_frame, text="No folder selected", wraplength=480, justify=tk.LEFT)
        self.input_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Button(input_frame, text="Browse...", command=self.select_input_folder).pack(side=tk.RIGHT)

        # Output File Selection
        output_frame = tk.LabelFrame(main_frame, text="2. Select Output CSV File", padx=10, pady=10)
        output_frame.pack(fill=tk.X, pady=5)
        
        self.output_label = tk.Label(output_frame, text="No file selected", wraplength=480, justify=tk.LEFT)
        self.output_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Button(output_frame, text="Save As...", command=self.select_output_file).pack(side=tk.RIGHT)

        # Start Button
        self.start_button = tk.Button(main_frame, text="3. Start Processing", command=self.start_processing_thread, bg="#4CAF50", fg="white", font=("Helvetica", 10, "bold"))
        self.start_button.pack(fill=tk.X, pady=10, ipady=5)

        # Status Area
        status_frame = tk.LabelFrame(main_frame, text="Processing Log", padx=10, pady=10)
        status_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.status_text = scrolledtext.ScrolledText(status_frame, wrap=tk.WORD, height=10)
        self.status_text.pack(fill=tk.BOTH, expand=True)
        self.update_status("Welcome! Please select folders and start processing.")

    def select_input_folder(self):
        folder_path = filedialog.askdirectory(title="Select Folder Containing Images")
        if folder_path:
            self.input_folder_path = folder_path
            self.input_label.config(text=folder_path)
            self.update_status(f"Input folder set to: {folder_path}")

    def select_output_file(self):
        file_path = filedialog.asksaveasfilename(
            title="Select Where to Save the CSV File",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if file_path:
            self.output_file_path = file_path
            self.output_label.config(text=file_path)
            self.update_status(f"Output file will be saved to: {file_path}")

    def update_status(self, message):
        self.status_text.insert(tk.END, message + "\n")
        self.status_text.see(tk.END) # Auto-scroll to the bottom
        self.root.update_idletasks()

    def start_processing_thread(self):
        if not self.input_folder_path or not self.output_file_path:
            messagebox.showerror("Error", "Please select both an input folder and an output file.")
            return
        
        # Disable the button to prevent multiple clicks during processing
        self.start_button.config(state=tk.DISABLED, text="Processing...")
        
        # Run the processing in a separate thread to keep the UI responsive
        thread = threading.Thread(target=self.run_processing)
        thread.start()

    def run_processing(self):
        try:
            self.update_status("--- Starting New Process ---")
            
            is_configured, msg = configure_api()
            if not is_configured:
                messagebox.showerror("API Configuration Error", msg)
                self.update_status(f"Error: {msg}")
                return
            
            self.update_status("API configured successfully.")

            # Find all valid image files in the selected folder
            valid_extensions = ('.png', '.jpg', '.jpeg', '.bmp', '.webp')
            image_paths = [
                os.path.join(self.input_folder_path, f)
                for f in os.listdir(self.input_folder_path)
                if f.lower().endswith(valid_extensions)
            ]

            if not image_paths:
                self.update_status("No valid image files found in the selected folder.")
                messagebox.showwarning("Warning", "No image files (.png, .jpg, etc.) were found in the selected folder.")
                return

            self.update_status(f"Found {len(image_paths)} images to process.")

            # Call the main processing function
            final_df = process_images_sequentially(image_paths, self.update_status)

            # Save the final result if data was extracted
            if final_df is not None and not final_df.empty:
                final_df.to_csv(self.output_file_path, index=False, encoding='utf-8-sig')
                self.update_status(f"SUCCESS! Combined data saved to: {self.output_file_path}")
                messagebox.showinfo("Success", f"Processing complete! The file has been saved to:\n{self.output_file_path}")
            else:
                 self.update_status("No data was extracted to save.")
                 messagebox.showwarning("Finished", "Processing completed, but no data was extracted.")

        except Exception as e:
            error_msg = f"An unexpected error occurred: {e}"
            self.update_status(error_msg)
            messagebox.showerror("Error", error_msg)
        finally:
            # Re-enable the button once processing is complete or an error occurs
            self.start_button.config(state=tk.NORMAL, text="3. Start Processing")

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageProcessorApp(root)
    root.mainloop()