import re
import os

def extract_text_from_file(file_path, file_obj=None):
    """
    Extracts raw text content from uploaded .pdf, .docx, or .txt file.
    """
    text = ""
    file_ext = os.path.splitext(file_path)[1].lower() if file_path else ""

    if file_ext == '.txt' or not file_ext:
        try:
            if file_obj:
                file_obj.seek(0)
                text = file_obj.read().decode('utf-8', errors='ignore')
            elif file_path and os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    text = f.read()
        except Exception as e:
            print(f"Error reading TXT file: {e}")

    elif file_ext == '.docx':
        try:
            import docx
            doc = docx.Document(file_obj if file_obj else file_path)
            full_text = []
            for para in doc.paragraphs:
                full_text.append(para.text)
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        full_text.append(cell.text)
            text = '\n'.join(full_text)
        except Exception as e:
            # Fallback raw string decode for docx
            print(f"docx library error or fallback: {e}")
            try:
                if file_obj:
                    file_obj.seek(0)
                    raw_bytes = file_obj.read()
                else:
                    with open(file_path, 'rb') as f:
                        raw_bytes = f.read()
                text = re.sub(r'[^\x20-\x7E\n\r\t]', ' ', raw_bytes.decode('ascii', errors='ignore'))
            except Exception:
                text = ""

    elif file_ext == '.pdf':
        try:
            # Try pypdf or PyPDF2 if installed
            try:
                import pypdf
                reader = pypdf.PdfReader(file_obj if file_obj else file_path)
                text = "\n".join([page.extract_text() or "" for page in reader.pages])
            except ImportError:
                import PyPDF2
                reader = PyPDF2.PdfReader(file_obj if file_obj else file_path)
                text = "\n".join([page.extract_text() or "" for page in reader.pages])
        except Exception as e:
            print(f"pdf library error or fallback: {e}")
            try:
                if file_obj:
                    file_obj.seek(0)
                    raw_bytes = file_obj.read()
                else:
                    with open(file_path, 'rb') as f:
                        raw_bytes = f.read()
                text = re.sub(r'[^\x20-\x7E\n\r\t]', ' ', raw_bytes.decode('ascii', errors='ignore'))
            except Exception:
                text = ""

    return text.strip()

def extract_contact_info(text):
    """
    Extracts email, phone, and links (LinkedIn, GitHub) from raw text.
    """
    # Email Regex
    email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
    email = email_match.group(0) if email_match else ""

    # Phone Regex
    phone_match = re.search(r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
    phone = phone_match.group(0) if phone_match else ""

    # Links (LinkedIn, GitHub, Portfolio)
    links = []
    urls = re.findall(r'(https?://[^\s]+|linkedin\.com/in/[^\s]+|github\.com/[^\s]+)', text, re.IGNORECASE)
    for url in urls:
        clean_url = url.rstrip('.,;)')
        if clean_url not in links:
            links.append(clean_url)

    return {
        'email': email,
        'phone': phone,
        'links': ", ".join(links) if links else "Not found"
    }
