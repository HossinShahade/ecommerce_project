from datetime import timezone
from django.db import transaction
from django.http import JsonResponse
from rest_framework.decorators import api_view
from .models import Product, Order, OrderItem
from .tasks import generate_invoice, send_notification
import threading
from django.contrib.auth.decorators import login_required

order_semaphore = threading.Semaphore(10)

@api_view(['GET'])
def product_list(request):
    products = Product.objects.all().values('id', 'name', 'price', 'stock')
    return JsonResponse(list(products), safe=False)

@api_view(['POST'])
@login_required

def place_order(request):
    product_id = request.data.get('product_id')
    quantity = request.data.get('quantity', 1)

    acquired = order_semaphore.acquire(blocking=False)
    if not acquired:
        return JsonResponse({'error': 'Server busy, try again'}, status=503)

    try:
        with transaction.atomic():
            product = Product.objects.select_for_update().get(id=product_id)

            if product.stock < quantity:
                return JsonResponse({'error': 'Out of stock'}, status=400)

            product.stock -= quantity
            product.save()

            order = Order.objects.create(
                user=request.user,
                status='completed',
                total_price=product.price * quantity
            )
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=product.price
            )

        generate_invoice.delay(order.id)
        send_notification.delay(request.user.id, "Your order was placed!")

        return JsonResponse({'success': True, 'order_id': order.id})

    except Product.DoesNotExist:
        return JsonResponse({'error': 'Product not found'}, status=404)

    finally:
        order_semaphore.release()
@api_view(['GET'])
def daily_sales_report(request):
    # Example: sales for today (UTC)
    today = timezone.now().date()
    orders = Order.objects.filter(created_at__date=today, status='completed')
    total_sales = orders.aggregate(total=sum('total_price'))['total'] or 0

    return JsonResponse({
        'date': today,
        'total_sales': float(total_sales),
        'order_count': orders.count(),
    })