# Documents Directory

This directory is where you should place your PDF documents for the Watson RAG Assistant to process.

## Supported Formats
- PDF files (.pdf)

## How to Use
1. Copy your PDF documents into this directory
2. Use the web interface or API to ingest documents
3. Start asking questions about your documents!

## Sample Documents
The system works best with:
- Technical documentation
- User manuals
- FAQ documents
- Product specifications
- Training materials

## Processing Notes
- Documents will be split into chunks for better retrieval
- Text extraction works best with text-based PDFs (not scanned images)
- Large documents will be processed in batches
- Metadata is preserved for source attribution

## Example Usage
```bash
# Copy your documents
cp /path/to/your/documents/*.pdf ./documents/

# Or via the web interface:
# 1. Open http://localhost:5000
# 2. Click "Ingest Documents"
# 3. Wait for processing to complete
# 4. Start asking questions!
```
