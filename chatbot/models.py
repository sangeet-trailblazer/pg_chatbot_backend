from django.db import models

# Create your models here.

# User booking table
class Booking(models.Model):
    phone_number = models.CharField(max_length=15)
    room_type = models.CharField(max_length=50)
    meal_type = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

# Room prices
class RoomPrice(models.Model):
    room_type = models.CharField(max_length=50)
    price = models.IntegerField()

# Meal prices
class MealPrice(models.Model):
    meal_type = models.CharField(max_length=50)
    price = models.IntegerField()