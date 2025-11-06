from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Product(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

    def get_stock(self):
        in_total = self.incoming.aggregate(models.Sum('quantity'))['quantity__sum'] or 0
        out_total = self.outgoing.aggregate(models.Sum('quantity'))['quantity__sum'] or 0
        return in_total - out_total

class Incoming(models.Model):
    product = models.ForeignKey(Product, related_name='incoming', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    date = models.DateTimeField(auto_now_add=True)

class Outgoing(models.Model):
    product = models.ForeignKey(Product, related_name='outgoing', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    date = models.DateTimeField(auto_now_add=True)

class Supply(models.Model):
    product = models.ForeignKey(Product, related_name='supplies', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    date = models.DateTimeField(auto_now_add=True)
    supplier_name = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Supply {self.product.name} ({self.quantity})"

class Profile(models.Model):
    USER_ROLES = (
        ('admin', 'Админ'),
        ('manager', 'Менеджер'),
        ('worker', 'Рабочий'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=USER_ROLES, default='worker')

    def __str__(self):
        return f"{self.user.username} - {self.role}"


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()
    else:
        print('404 Hahahaha')