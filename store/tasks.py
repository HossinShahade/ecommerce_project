import time
from celery import shared_task

@shared_task
def generate_invoice(order_id):
    time.sleep(2)  # simulates PDF generation
    print(f"[CELERY] Invoice generated for order {order_id}")
    return f"Invoice done for {order_id}"

@shared_task
def send_notification(user_id, message):
    time.sleep(1)  # simulates sending email/SMS
    print(f"[CELERY] Notification sent to user {user_id}: {message}")
    return "Notification sent"