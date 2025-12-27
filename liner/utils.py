import fitz  # PyMuPDF
import os
from django.conf import settings

def apply_court_formatting(document_id):
    from .models import CourtDocument
    doc_instance = CourtDocument.objects.get(id=document_id)
    
    # 1. PATH SETUP
    input_path = os.path.abspath(doc_instance.original_file.path)
    output_filename = f"compliant_{os.path.basename(input_path)}"
    
    # Directories for PDF and Previews
    processed_dir = os.path.join(settings.MEDIA_ROOT, 'processed')
    preview_dir = os.path.join(settings.MEDIA_ROOT, 'previews')
    
    for folder in [processed_dir, preview_dir]:
        if not os.path.exists(folder):
            os.makedirs(folder)
        
    output_path = os.path.join(processed_dir, output_filename)

    doc = fitz.open(input_path)
    page_count = len(doc)
    
    # --- PREVIEW GENERATION (First Page) ---
    if page_count > 0:
        first_page = doc[0]
        # Zoom 2x for a sharp preview image
        pix = first_page.get_pixmap(matrix=fitz.Matrix(2, 2))
        preview_filename = f"preview_{doc_instance.id}.jpg"
        preview_path = os.path.join(preview_dir, preview_filename)
        pix.save(preview_path)
        doc_instance.preview_image = f"previews/{preview_filename}"

    # 2. FORMATTING LOOP
    for page in doc:
        # Page numbering (Top Right)
        page.insert_text((page.rect.width - 70, 40), f"Page {page.number + 1}", 
                         fontsize=9, fontname="helv", color=(0, 0, 0))

        # Line Numbering (Extreme Right Margin)
        for line in range(10, 51, 10):
            y_coord = 160 + (line * 12) 
            page.insert_text(
                (page.rect.width - 20, y_coord), 
                str(line), 
                fontsize=7, 
                color=(0.5, 0.5, 0.5),
                fontname="helv",
                overlay=True
            )

    # 3. SAVE & CLEANUP
    doc.save(output_path, garbage=3, deflate=True, clean=True)
    doc.close()

    # Update metadata
    doc_instance.page_count = page_count
    doc_instance.total_cost = page_count * 1
    doc_instance.processed_file = f"processed/{output_filename}"
    doc_instance.status = 'completed'
    doc_instance.save()

def trigger_stk_push(phone, amount, doc_id):
    from django_daraja.mpesa.core import MpesaClient
    cl = MpesaClient()
    
    callback_url = 'https://unabruptly-uneuphemistic-ora.ngrok-free.dev/mpesa/callback/'
    
    if phone.startswith('0'):
        phone = '254' + phone[1:]
    elif phone.startswith('+'):
        phone = phone[1:]
        
    response = cl.stk_push(
        phone_number=phone,
        amount=int(float(amount)),
        account_reference=f'DOC{doc_id}',
        transaction_desc=f'Lining Fee {doc_id}',
        callback_url=callback_url
    )
    return response