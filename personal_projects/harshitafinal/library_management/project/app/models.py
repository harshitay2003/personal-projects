from django.db import models

class Admin(models.Model):
    username=models.CharField(max_length=50,blank=False,null=True,unique=True)
    password=models.CharField(max_length=25)

class Book(models.Model):
    book_title=models.CharField(max_length=50)
    book_author=models.CharField(max_length=50)
    book_genre=models.CharField(max_length=50)
    book_status=models.BooleanField()

class User(models.Model):
    first_name=models.CharField(max_length=50)
    last_name=models.CharField(max_length=50)
    email=models.EmailField(max_length=50,blank=False,null=True)
    username=models.CharField(max_length=50,unique=True,blank=False,null=True)
    password=models.CharField(max_length=50)
    is_suspended = models.BooleanField(null=True)
    is_approved=models.BooleanField(default=False)

class IssueBook(models.Model):
    username=models.CharField(null=True,max_length=50)
    id = models.AutoField(primary_key=True)
    book_id = models.ForeignKey(Book ,null=True,on_delete=models.CASCADE)
    book_name = models.CharField(max_length=50)
    issue_date = models.DateField(null=True)
    due_date = models.DateField(null=True)
    issue_time=models.TimeField(null=True)
class Reservation(models.Model):
    username = models.ForeignKey(User, on_delete=models.CASCADE)
    book_name = models.CharField(max_length=100)
    reserved_at = models.DateTimeField(auto_now_add=True)
    