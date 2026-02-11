from django.core.mail import EmailMessage
from hayek.settings import DEFAULT_FROM_EMAIL 


def send_service_email(subject, body, email_to, pdf_bytes):
    try:
        email = EmailMessage(subject=subject, body=body, from_email=DEFAULT_FROM_EMAIL, to=[email_to])
        email.attach("presupuesto.pdf", pdf_bytes, "application/pdf")
        #msg = email.send(fail_silently=False)
        msg = email.send()
        #print(msg)
    except Exception as e:
        print(f"Error enviando email: {e}")

def send_budget_email(subject, body, email_to, pdf_bytes):
    try:
        email = EmailMessage(subject=subject, body=body, from_email=DEFAULT_FROM_EMAIL, to=[email_to])
        email.attach("presupuesto.pdf", pdf_bytes, "application/pdf")
        #msg = email.send(fail_silently=False)
        msg = email.send()
        #print(msg)
    except Exception as e:
        print(f"Error enviando email: {e}")


