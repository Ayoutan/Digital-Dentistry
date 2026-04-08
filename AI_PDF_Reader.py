import os
import requests
import json
import PyPDF2
import re
from tqdm import tqdm
import time
from datetime import datetime
import csv


class PDF3DSoftwareAnalyzer:
    def __init__(self, api_key, pdf_folder, output_folder):
        self.api_key = api_key
        self.pdf_folder = pdf_folder
        self.output_folder = output_folder
        self.api_url = "https://api.deepseek.com/v1/chat/completions"
        os.makedirs(output_folder, exist_ok=True)

    def _extract_pdf_text(self, pdf_path):
        """Extract text from first 3 pages of PDF"""
        try:
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ''.join(page.extract_text() + ' '
                               for page in reader.pages[:3])
                return text.strip()
        except Exception as e:
            return f"Error reading PDF: {str(e)}"

    def _clean_text(self, text):
        """Clean and truncate text for API"""
        if text.startswith("Error reading PDF"):
            return text
        return re.sub(r'\s+', ' ', text)[:10000]

    def _parse_ai_response(self, response_text):
        """Parse structured AI response"""
        fields = ['title', 'software_usage', 'software_details',
                  'application_field', 'usage_scenario']
        result = {field: '' for field in fields}

        for field in fields:
            pattern = rf"【{field}】:\s*(.*?)(?=\n【|$)"
            match = re.search(pattern, response_text, re.DOTALL)
            if match:
                result[field] = match.group(1).strip()
        return result

    def _query_deepseek(self, text, filename):
        """Query DeepSeek API with retry logic"""
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

        prompt = f"""Please analyze the following academic literature:

File name: {filename}

Content:
{text}

Instructions:
0. Consider only English literature; if non-English, respond with "No" and indicate the language.
1. Does the literature use non-dental 3D software? If no explicit 3D software names are mentioned, answer "No". Integrated 3D software without explicit use should also be "No". Hardware-related 3D software is excluded.
2. If software is used, list the names and specific purposes.
3. Identify the dental discipline or field of application.
4. Describe the specific usage scenario.
5. Extract the accurate title of the literature.

Please respond in Chinese and follow the format:
[title]: 
[software_usage]: 
[software_details]: 
[application_field]: 
[usage_scenario]: """

        payload = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system",
                 "content": "You are a professional medical literature analyst specialized in 3D software applications in dentistry. For non-English literature, clearly state 'Non-English' under software_usage."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.1,
            "max_tokens": 1500
        }

        for attempt in range(3):
            try:
                response = requests.post(self.api_url, headers=headers,
                                         json=payload, timeout=60)
                response.raise_for_status()
                return response.json()["choices"][0]["message"]["content"]
            except requests.exceptions.RequestException:
                if attempt == 2:
                    return "API request failed after multiple attempts."
                time.sleep(2)
            except Exception as e:
                return f"Error: {str(e)}"
        return "Unexpected error in API communication."

    def _save_to_csv(self, data, csv_path):
        """Append data to CSV file"""
        is_new = not os.path.exists(csv_path)
        with open(csv_path, 'a', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=data.keys())
            if is_new:
                writer.writeheader()
            writer.writerow(data)

    def process_single_pdf(self, pdf_filename, csv_path):
        """Process a single PDF file"""
        pdf_path = os.path.join(self.pdf_folder, pdf_filename)
        print(f"Processing: {pdf_filename}")

        text = self._extract_pdf_text(pdf_path)
        if text.startswith("Error reading PDF"):
            return f"PDF read error: {pdf_filename}"

        response = self._query_deepseek(self._clean_text(text), pdf_filename)
        parsed = self._parse_ai_response(response)

        # Prepare CSV data
        title = parsed['title'] or os.path.splitext(pdf_filename)[0]
        software_usage = 'Non-English' if any(term in parsed['software_usage']
                                              for term in ['Non-English', 'non-english']) else parsed['software_usage']

        software_info = f"[Software Details]{parsed['software_details']}" if parsed['software_details'] else ""

        application_info = ' '.join(filter(None, [
            f"[Application Field]{parsed['application_field']}" if parsed['application_field'] else "",
            f"[Usage Scenario]{parsed['usage_scenario']}" if parsed['usage_scenario'] else ""
        ]))

        csv_data = {
            'PDF_File_Name': pdf_filename,
            'Article_Title': title,
            'Uses_NonDental_3D_Software': software_usage,
            'Software_Names_and_Purposes': software_info,
            'Application_Field_and_Scenario': application_info
        }

        self._save_to_csv(csv_data, csv_path)
        return f"Successfully processed: {pdf_filename}"

    def process_all_pdfs(self):
        """Process all PDF files in the folder"""
        pdf_files = [f for f in os.listdir(self.pdf_folder)
                     if f.lower().endswith('.pdf')]

        if not pdf_files:
            print("No PDF files found in the specified folder.")
            return

        print(f"Found {len(pdf_files)} PDF files.")
        csv_path = os.path.join(self.output_folder, "literature_analysis_results.csv")

        success_count = 0
        for pdf_file in tqdm(pdf_files, desc="Processing PDFs"):
            try:
                result = self.process_single_pdf(pdf_file, csv_path)
                print(result)
                success_count += 1
                time.sleep(1)
            except Exception as e:
                print(f"Error processing {pdf_file}: {str(e)}")

        print(f"\nProcessing complete. Successfully processed {success_count}/{len(pdf_files)} files.")
        print(f"Results saved to: {csv_path}")
        self._preview_csv(csv_path)

    def _preview_csv(self, csv_path):
        """Display CSV preview"""
        try:
            if os.path.exists(csv_path):
                print("\nCSV preview (first 5 rows):")
                print("-" * 100)
                with open(csv_path, 'r', encoding='utf-8-sig') as f:
                    for i, row in enumerate(csv.reader(f)):
                        if i < 6:
                            print(row)
                        else:
                            break
                print("-" * 100)
        except Exception as e:
            print(f"Could not display CSV preview: {str(e)}")


def main():
    API_KEY = "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"  # Replace with your actual API key
    PDF_FOLDER = "/path/to/your/pdf/folder"  # Update with your folder path
    OUTPUT_FOLDER = "results"

    analyzer = PDF3DSoftwareAnalyzer(API_KEY, PDF_FOLDER, OUTPUT_FOLDER)
    print("Starting PDF literature analysis...")
    analyzer.process_all_pdfs()


if __name__ == "__main__":
    main()