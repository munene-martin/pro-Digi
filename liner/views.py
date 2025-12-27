from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.contrib import messages
import json

# Ensure you have created 'EmailRegistrationForm' in your liner/forms.py
from .forms import DocumentUploadForm, EmailRegistrationForm 
from .models import CourtDocument
from .utils import apply_court_formatting, trigger_stk_push

# 1. DASHBOARD & UPLOAD
@login_required
def upload_document(request):
    if request.method == 'POST':
        form = DocumentUploadForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.user = request.user # Links doc to the logged-in lawyer
            doc.save()
            
            try:
                apply_court_formatting(doc.id)
            except Exception as e:
                print(f"Formatting Error: {e}")
                doc.status = 'failed'
                doc.save()
            return redirect('upload_document')
    else:
        form = DocumentUploadForm()

    # Shows only the files belonging to the current lawyer
    documents = CourtDocument.objects.filter(user=request.user).order_by('-upload_date')
    return render(request, 'liner/upload.html', {'form': form, 'documents': documents})

# 2. MPESA INITIATION
@login_required
def initiate_payment(request, doc_id):
    if request.method == "POST":
        # Security: Check that the doc belongs to the person paying
        doc = CourtDocument.objects.get(id=doc_id, user=request.user)
        phone = request.POST.get('phone')
        
        response = trigger_stk_push(phone, doc.total_cost, doc_id)
        
        # Extract ID based on how the library returns it
        if hasattr(response, 'CheckoutRequestID'):
            doc.checkout_id = response.CheckoutRequestID
        elif hasattr(response, 'checkout_request_id'):
            doc.checkout_id = response.checkout_request_id
        
        doc.save()
        return redirect('upload_document')

# 3. MPESA CALLBACK (Safaricom calls this)
@csrf_exempt
def mpesa_callback(request):
    try:
        stk_data = json.loads(request.body)
        callback_obj = stk_data.get('Body', {}).get('stkCallback', {})
        result_code = callback_obj.get('ResultCode')
        checkout_id = callback_obj.get('CheckoutRequestID')

        if result_code == 0:
            doc = CourtDocument.objects.get(checkout_id=checkout_id)
            doc.is_paid = True
            doc.status = 'completed'
            doc.save()
            print(f"Success: Doc {doc.id} paid.")
        
        return HttpResponse("Success")
    except Exception as e:
        print(f"Callback Error: {e}")
        return HttpResponse("Error", status=500)

# 4. AUTHENTICATION (Registration & Logout)
def register(request):
    if request.method == 'POST':
        form = EmailRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"Account created for {user.email}! You can now login.")
            return redirect('login')
    else:
        form = EmailRegistrationForm()
    return render(request, 'liner/register.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')