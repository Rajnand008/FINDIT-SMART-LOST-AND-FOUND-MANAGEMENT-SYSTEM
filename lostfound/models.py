from django.db import models
from django.contrib.auth.models import User

# Create your models here.

# Accounts
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return self.user.username


# Items
class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Item(models.Model):
    REPORT_TYPES = [('lost', 'Lost'), ('found', 'Found')]
    STATUSES = [('open', 'Open'), ('possible_match', 'Possible Match'),
                ('returned', 'Returned'), ('closed', 'Closed')]

    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    report_type = models.CharField(max_length=5, choices=REPORT_TYPES)
    name = models.CharField(max_length=100)
    description = models.TextField()
    location = models.CharField(max_length=100)
    date = models.DateField()
    image = models.ImageField(upload_to='items/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUSES, default='open')
    is_hidden = models.BooleanField(default=False)

    def __str__(self):
        return self.name    

# Matching
class Match(models.Model):
    STATUSES = [('suggested', 'Suggested'), ('confirmed', 'Confirmed'),
                ('dismissed', 'Dismissed')]

    lost_item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='lost_matches')
    found_item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='found_matches')
    status = models.CharField(max_length=10, choices=STATUSES, default='suggested')

    class Meta:
        unique_together = ['lost_item', 'found_item']

    def __str__(self):
        return f"{self.lost_item} - {self.found_item}"    



class Message(models.Model):
    match = models.ForeignKey(Match, on_delete=models.CASCADE)
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.text[:30]    


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.CharField(max_length=200)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)    