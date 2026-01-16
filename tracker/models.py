from django.db import models
from django.contrib.auth.models import User

class Transaction(models.Model):

    CATEGORY_CHOICES = [
        ('Income', 'Income'),
        ('Food', '🍔 Food'),
        ('Travel', '🚗 Travel'),
        ('Shopping', '🛍 Shopping'),
        ('Investment', '📈 Investment'),
        ('Savings', '💰 Savings'),
        ('Other', 'Other'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    amount = models.FloatField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.amount}"
