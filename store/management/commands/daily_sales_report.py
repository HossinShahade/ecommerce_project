from django.core.management.base import BaseCommand
from store.models import Order, OrderItem
from django.utils import timezone
from datetime import timedelta

class Command(BaseCommand):
    help = 'Process daily sales report in batches'

    def handle(self, *args, **kwargs):
        today = timezone.now().date()
        yesterday = today - timedelta(days=1)

        self.stdout.write(f"Processing sales report for {yesterday}...")

        total_revenue = 0
        total_orders = 0
        chunk_size = 100

        # iterator() with chunk_size is Django's built-in batch processing
        orders = Order.objects.filter(
            created_at__date=yesterday,
            status='completed'
        ).iterator(chunk_size=chunk_size)

        for order in orders:
            total_revenue += float(order.total_price)
            total_orders += 1

            # Simulate heavier per-order processing
            if total_orders % chunk_size == 0:
                self.stdout.write(f"  Processed {total_orders} orders so far...")

        self.stdout.write(self.style.SUCCESS(
            f"Done. {total_orders} orders, total revenue: ${total_revenue:.2f}"
        ))