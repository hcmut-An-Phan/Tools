import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk # Add ttk for Combobox
import os
import threading
import pandas as pd
import google.generativeai as genai
from dotenv import load_dotenv
from PIL import Image
import io

# --- CORE PROCESSING LOGIC ---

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

def post_process_at_symbol_text(at_separated_text):
    """
    Converts the AI's '@'-separated output into a standard CSV format.
    """
    if not at_separated_text:
        return ""

    final_csv_lines = []
    lines = at_separated_text.strip().split('\n')

    for line in lines:
        if not line.strip():
            continue
        
        parts = line.split('@')
        processed_parts = []
        for part in parts:
            # If a part contains a comma, enclose it in double quotes.
            if ',' in part:
                processed_parts.append(f'"{part.strip()}"')
            else:
                processed_parts.append(part.strip())
        
        # Join the processed parts back together with a standard comma delimiter.
        final_csv_lines.append(",".join(processed_parts))
            
    return "\n".join(final_csv_lines)

# CHANGE: Added model_name parameter
def process_images_sequentially(image_paths, model_name, update_status_callback):
    """
    Processes images sequentially using the '@' delimiter strategy.
    """
    try:
        # CHANGE: Use the passed-in model_name
        update_status_callback(f"Initializing Gemini model: {model_name}...")
        model = genai.GenerativeModel(model_name)

        prompt = """
        Bạn là một chuyên gia trích xuất dữ liệu thông minh và chính xác.

        **Bối cảnh quan trọng:** Hình ảnh được cung cấp có thể là một bức ảnh chụp màn hình, chứa nhiều cửa sổ, menu, hoặc các yếu tố nền không liên quan. Nhiệm vụ của bạn là xác định và **chỉ tập trung vào bảng dữ liệu chính** trong ảnh. Bảng dữ liệu này thường chứa thông tin về thuốc, với các cột như "Mã số", "Tên", "Hoạt chất", "ĐVT", và "Tồn kho". Hãy bỏ qua tất cả các văn bản hoặc số liệu khác bên ngoài bảng này.

        **Nhiệm vụ:**
        1. Phân tích hình ảnh, xác định bảng dữ liệu chính và bỏ qua mọi thông tin nhiễu xung quanh.
        2. Trích xuất toàn bộ dữ liệu từ bảng.
        3. Trả về kết quả dưới dạng văn bản thuần túy (plain text).

        **Yêu cầu định dạng đầu ra (CỰC KỲ QUAN TRỌNG):**
        - **Sử dụng ký tự '@' để phân tách các cột.** KHÔNG SỬ DỤNG DẤU PHẨY (,) ĐỂ PHÂN TÁCH.
        - Dòng đầu tiên phải là header (tiêu đề cột).
        - Mỗi dòng tiếp theo là một hàng dữ liệu.
        - Chỉ trả về dữ liệu, không thêm bất kỳ lời giải thích nào khác.

        Ví dụ: Mã số@Tên@Hoạt chất@ĐVT@Tồn kho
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
                
                raw_at_text = response.text.strip().replace('```', '').strip()

                if raw_at_text:
                    update_status_callback(f"[{filename}] Received raw data. Converting to CSV format...")
                    
                    final_csv_text = post_process_at_symbol_text(raw_at_text)
                    
                    df = pd.read_csv(io.StringIO(final_csv_text))
                    all_dataframes.append(df)
                    update_status_callback(f"[{filename}] Success, extracted {len(df)} rows.")
                else:
                    update_status_callback(f"[{filename}] Warning: No data received from Gemini.")

            except Exception as e:
                update_status_callback(f"[{filename}] Error: {e}")
        
        if not all_dataframes:
            update_status_callback("Processing finished, but no data was extracted.")
            return None
        
        update_status_callback("Combining all extracted data...")
        final_df = pd.concat(all_dataframes, ignore_index=True)
        return final_df

    except Exception as e:
        error_message = f"A critical error occurred during processing: {e}"
        update_status_callback(error_message)
        messagebox.showerror("Processing Error", error_message)
        return None

# --- USER INTERFACE ---
class ImageProcessorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image to CSV Extractor")
        self.root.geometry("600x500") # Increase height to make space for the model selection menu

        self.input_folder_path = ""
        self.output_file_path = ""

        main_frame = tk.Frame(root, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Image Folder Selection Frame ---
        input_frame = tk.LabelFrame(main_frame, text="1. Select Image Folder", padx=10, pady=10)
        input_frame.pack(fill=tk.X, pady=5)
        
        self.input_label = tk.Label(input_frame, text="No folder selected", wraplength=480, justify=tk.LEFT)
        self.input_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Button(input_frame, text="Browse...", command=self.select_input_folder).pack(side=tk.RIGHT)

        # --- Output CSV File Selection Frame ---
        output_frame = tk.LabelFrame(main_frame, text="2. Select Output CSV File", padx=10, pady=10)
        output_frame.pack(fill=tk.X, pady=5)
        
        self.output_label = tk.Label(output_frame, text="No file selected", wraplength=480, justify=tk.LEFT)
        self.output_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Button(output_frame, text="Save As...", command=self.select_output_file).pack(side=tk.RIGHT)

        # --- CHANGE: Add Model Selection Frame ---
        model_frame = tk.LabelFrame(main_frame, text="3. Select Model", padx=10, pady=10)
        model_frame.pack(fill=tk.X, pady=5)
        
        self.models = [
            "gemini-2.0-flash",
            "gemini-1.5-flash-latest", 
            # Add other models here if you wish
        ]
        self.selected_model = tk.StringVar()
        
        self.model_combobox = ttk.Combobox(
            model_frame, 
            textvariable=self.selected_model, 
            values=self.models,
            state='readonly' # Prevents the user from typing custom text
        )
        self.model_combobox.pack(fill=tk.X, expand=True)
        self.model_combobox.set(self.models[0]) # Set the default value

        # --- Start Processing Button ---
        self.start_button = tk.Button(main_frame, text="4. Start Processing", command=self.start_processing_thread, bg="#4CAF50", fg="white", font=("Helvetica", 10, "bold"))
        self.start_button.pack(fill=tk.X, pady=10, ipady=5)

        # --- Log Display Frame ---
        status_frame = tk.LabelFrame(main_frame, text="Processing Log", padx=10, pady=10)
        status_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.status_text = scrolledtext.ScrolledText(status_frame, wrap=tk.WORD, height=10)
        self.status_text.pack(fill=tk.BOTH, expand=True)
        self.update_status("Welcome! Please select folders, model and start processing.")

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
        self.status_text.see(tk.END)
        self.root.update_idletasks()

    def start_processing_thread(self):
        if not self.input_folder_path or not self.output_file_path:
            messagebox.showerror("Error", "Please select both an input folder and an output file.")
            return
            
        if not self.selected_model.get():
            messagebox.showerror("Error", "Please select a model.")
            return

        self.start_button.config(state=tk.DISABLED, text="Processing...")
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

            # CHANGE: Get the selected model and pass it to the processing function
            selected_model_name = self.selected_model.get()
            final_df = process_images_sequentially(image_paths, selected_model_name, self.update_status)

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
            # CHANGE: Update the button text again
            self.start_button.config(state=tk.NORMAL, text="4. Start Processing")

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageProcessorApp(root)
    root.mainloop()