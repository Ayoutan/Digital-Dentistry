# PDF 3D Software Literature Analyzer

## Overview

The PDF 3D Software Literature Analyzer is a Python tool that automatically processes academic PDF documents to identify and analyze the use of non-dental 3D software in dental literature. It leverages the DeepSeek API to extract structured information about software usage, application fields, and usage scenarios from research papers.

## Features

- **Automated PDF Processing**: Batch process multiple PDF files from a folder
- **Text Extraction**: Extracts text from the first 3 pages of each PDF
- **AI-Powered Analysis**: Uses DeepSeek API to analyze literature content
- **Structured Output**: Generates CSV reports with standardized fields
- **Error Handling**: Includes retry logic and error recovery mechanisms
- **Progress Tracking**: Displays progress bars for batch processing
- **CSV Preview**: Shows preview of results after processing

## Requirements

### Dependencies

```
Python 3.7+
requests
PyPDF2
tqdm
```

### Installation

```bash
pip install requests PyPDF2 tqdm
```

### API Key

You need a DeepSeek API key. Sign up at [DeepSeek Platform](https://platform.deepseek.com/) to obtain one.

## Configuration

### Input Parameters

| Parameter | Description |
|-----------|-------------|
| `api_key` | Your DeepSeek API key |
| `pdf_folder` | Path to folder containing PDF files |
| `output_folder` | Path where results will be saved |

### CSV Output Fields

| Field | Description |
|-------|-------------|
| `PDF_File_Name` | Original PDF filename |
| `Article_Title` | Extracted title of the literature |
| `Uses_NonDental_3D_Software` | Indicates if non-dental 3D software is used |
| `Software_Names_and_Purposes` | Names of software and their purposes |
| `Application_Field_and_Scenario` | Dental discipline and usage scenario |

## Usage

### Basic Setup

1. **Clone or download** the script to your local machine

2. **Update configuration** in the `main()` function:

```python
API_KEY = "your-deepseek-api-key-here"
PDF_FOLDER = "/path/to/your/pdf/folder"
OUTPUT_FOLDER = "results"
```

3. **Place PDF files** in the specified input folder

4. **Run the script**:

```bash
python pdf_analyzer.py
```

### Example

```python
from pdf_analyzer import PDF3DSoftwareAnalyzer

# Initialize analyzer
analyzer = PDF3DSoftwareAnalyzer(
    api_key="sk-xxxxx",
    pdf_folder="./papers",
    output_folder="./results"
)

# Process all PDFs
analyzer.process_all_pdfs()
```

## How It Works

1. **PDF Processing**: The script reads all PDF files from the specified folder
2. **Text Extraction**: Extracts text from the first 3 pages of each PDF
3. **API Query**: Sends the extracted text to DeepSeek API with a structured prompt
4. **Response Parsing**: Parses the AI response into structured fields
5. **CSV Generation**: Appends results to a CSV file in the output folder
6. **Preview**: Displays a preview of the first 5 rows of results

## Analysis Criteria

The AI analyzes each PDF based on the following criteria:

- **Language Validation**: Only English literature is processed; non-English content is flagged
- **Software Detection**: Identifies explicit mentions of non-dental 3D software
- **Purpose Extraction**: Determines the specific purposes of software usage
- **Field Classification**: Identifies the dental discipline or application field
- **Scenario Description**: Extracts detailed usage scenarios

### Exclusion Criteria

The following are **NOT** considered as valid software usage:
- Hardware-related 3D software
- Integrated 3D software without explicit mention
- Dental-specific 3D software (unless specifically configured otherwise)

## Output Example

### CSV Format

```csv
PDF_File_Name,Article_Title,Uses_NonDental_3D_Software,Software_Names_and_Purposes,Application_Field_and_Scenario
paper1.pdf,3D Analysis of Dental Implants,Blender,[Software Details]Blender for 3D visualization,[Application Field]Oral Surgery [Usage Scenario]Preoperative planning
paper2.pdf,Digital Dentistry Review,No,,
```

## Error Handling

The script includes several error handling mechanisms:

- **PDF Reading Errors**: Skips unreadable PDFs and continues processing
- **API Timeouts**: Retries failed API requests up to 3 times
- **Network Issues**: Handles connection errors gracefully
- **Invalid Responses**: Parses and handles malformed AI responses

## Limitations

- **API Costs**: Each PDF processed consumes API credits
- **Rate Limiting**: Includes 1-second delay between requests to avoid rate limits
- **Text Extraction**: Only processes first 3 pages of each PDF
- **Language Support**: Optimized for English literature only
- **File Size**: Truncates text to 10,000 characters per request

## Customization

### Modify Page Extraction

Change the number of pages extracted in `_extract_pdf_text()`:

```python
for page_num in range(min(5, len(pdf_reader.pages))):  # Extract first 5 pages
```

### Adjust API Parameters

Modify the payload in `_query_deepseek()`:

```python
"temperature": 0.3,  # Increase for more creative responses
"max_tokens": 2000   # Increase for longer responses
```

### Change Output Format

Modify the `csv_data` dictionary in `process_single_pdf()` to include additional fields.

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| No PDF files found | Check that PDF_FOLDER path is correct and contains .pdf files |
| API authentication error | Verify your API key is valid and correctly formatted |
| Empty CSV output | Check API response parsing; enable debug printing |
| Slow processing | Reduce delay between requests or process fewer files |

### Debug Mode

Add print statements to debug API responses:

```python
print(f"API Response: {response}")
```

## License

This project is provided for research and educational purposes.

## Support

For issues or questions:
- Check the DeepSeek API documentation
- Review the error messages in the console output
- Ensure all dependencies are correctly installed

## Version History

- **v1.0**: Initial release with basic PDF processing and DeepSeek integration

## Acknowledgments

- DeepSeek for providing the AI API
- PyPDF2 library for PDF text extraction
- tqdm for progress bar functionality# Digital-Dentistry
