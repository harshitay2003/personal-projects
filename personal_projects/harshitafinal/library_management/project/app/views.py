from django.shortcuts import redirect, render
from app.models import Admin,Book,User,IssueBook,Reservation
from django.http import HttpResponse,HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from datetime import datetime, timedelta

def home(request):
    return render (request,"index.html")

def index(request):
    return render(request,"index.html")

def login(request):
    return render(request,"login.html")

def authenticate(request):
    id=request.session.get('id')
    first_name=request.session.get('first_name')
    last_name=request.session.get('last_name')
    username=request.session.get('username')
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        try:
            admin_user = Admin.objects.get(username=username)
            if admin_user.password == password:
                return render(request, "adminpanel.html")
        except Admin.DoesNotExist:
            pass 
        try:
            normal_user = User.objects.get(username=username)
            if not normal_user.is_approved:
                messages.error(request, 'Admin has not approved your registration.')
                return render(request,"login.html")
            if normal_user.is_suspended:
                messages.error(request, 'Your account has been suspended. Please contact admin.')
                return render(request, "login.html")
            if normal_user.password == password:
                return render(request, "userpanel.html")
        except User.DoesNotExist:
            pass  

        return HttpResponse("Authentication failed")
    else:
        return render(request, "login.html")

        
def adminpanel(request):
    data=Book.objects.all()
    return render(request,"adminpanel.html",{"data":data})

def userpanel(request):
    data=Book.objects.all()
    return render(request,"userpanel.html",{"data":data})

def book(request):
   data=Book.objects.all()
   return render(request,"book.html",{"data":data})

def addbook(request):
    return render(request,"addbook.html")

def insertbook(request):
    if request.method =='POST':
        book_title=request.POST['book_title']
        book_author=request.POST['book_author']
        book_genre=request.POST['book_genre']
        book_status=request.POST['book_status']
        print(book_status)
        if book_status == 'available':
            book_status=Trueusername = request.POST.get('username')
        password = request.POST.get('password')
        HttpResponse("something went wrong")

    data=Book.objects.all()
    return render(request,"book.html",{"data":data})

def updatedata(request):
    if request.method == 'POST':
        book_id=request.POST['book_id']
        book_title = request.POST['book_title']
        book_author = request.POST['book_author']
        book_genre = request.POST['book_genre']
        book_status = request.POST['book_status']
        if book_status == 'available':
            book_status=True
        else:
            book_status=False
        data=Book.objects.all()
        Book.objects.filter(id=book_id).update(book_title=book_title,book_author=book_author,book_genre=book_genre,book_status=book_status)
        return render(request,"book.html",{"data":data})
    else:
        id=request.GET['id']
        data=Book.objects.get(id=id)
        context= {
                "id":id,           
                "book_title":data.book_title,
                "book_author":data.book_author,
                "book_genre":data.book_genre,
                "book_status":data.book_status          
            }
        return render(request,"update.html",context)

def updateddata(request,id):
 
     if request.method == 'POST':
        book_title = request.POST['book_title']
        book_author = request.POST['book_author']
        book_genre = request.POST['book_genre']
        book_status = request.POST['book_status']
        print(id)
        if book_status == 'available':
            book_status = True
        else:
            book_status = False

        book = Book.objects.get(id=id)
        book.book_title = book_title
        book.book_author = book_author
        book.book_genre = book_genre
        book.book_status = book_status
      
        book.save()
        data=Book.objects.all()

        return render(request,"book.html",{"data":data})
     else:
        
        pass
     
def delete(request):
    id=request.GET['id']
    print(id)
    Book.objects.filter(id=id).delete()
    # data.delete()
    data=Book.objects.all()
    return render(request,"book.html",{"data":data})

def signup(request):
    return render(request,"signup.html")
   

def savedata(request):
    if request.method=="POST":
        first_name=request.POST['first_name']
        last_name=request.POST['last_name']
        email=request.POST['email']
        username=request.POST['username']
        password=request.POST['password']
        User.objects.create(first_name=first_name,last_name=last_name,email=email,username=username,password=password)
       
        return render(request,"index.html")



def showuser(request):
     
    data=User.objects.all()
    return render(request,"user.html",{"data":data})
# Check if the user is an admin

def approveuser(request):
    data=User.objects.all()
    return render(request,"approveuser.html",{"data":data})

def approved_user(request):
    id=request.GET['id']
    print(id )
    user = get_object_or_404(User , pk=id)
    user.is_approved = not user.is_approved
    user.save()
    data=User.objects.all()
    return render(request,"approveuser.html",{"data":data})


def suspend_user(request):
    id=request.GET['id']
    print(id )
    user1 = get_object_or_404(User , pk=id)
    user1.is_suspended = not user1.is_suspended
    user1.save()
    data=User.objects.all()
    return render(request,"user.html",{"data":data}) 


        
def removeuser(request):# Check if the user is an admin
    id=request.GET['id']
    data=User.objects.get(id=id)
    data.delete()
    data=User.objects.all()
    return render(request,"user.html",{"data":data})

def search_books(request):
    return render(request,"search_books.html")

       

   

def requests(request):
    return render(request,"requests.html")
  



def issue_book(request):
    if request.method == 'POST':
        id = request.session.get('id')
        reserv_book = get_object_or_404(Book, pk=id)
        book_name = reserv_book.book_title

        # Check if the book is already issued to the user
        books = IssueBook.objects.filter(book_title=book_name, student_id=id)
        if books.exists():
            messages.error(request, f"You have already issued the book '{book_name}'. You can issue it again after the expiry date.")
            return redirect('user_login_page')
        
        # Get the issue date from the form
        issue_date_str = request.POST.get('issue_date')
        if not issue_date_str:
            messages.error(request, "Please provide an issue date.")
            return redirect('issue_book', book_id=id)
        
        try:
            issue_date = datetime.strptime(issue_date_str, '%Y-%m-%d').date()
        except ValueError:
            messages.error(request, "Invalid date format. Please use YYYY-MM-DD.")
            return redirect('issue_book', book_id=id)
        
        expiry_date = issue_date + timedelta(days=14)
        book = Book.objects.get(pk=id)
        issued_book = IssueBook(
            book_id = book,
            student_id=id,
            book_title=book_name,
            issued_date=issue_date,
            expiry_date=expiry_date
        )
        
        issued_book.save()
        messages.success(request, f"The book '{book_name}' has been successfully issued.")
        return redirect('user_login_page')
    
    return render(request, 'sechdule_pickup.html', {'book_id': id})

      
def schedule(request):
     
     return render(request,"schedule.html")

def scheduleddata(request):
    if request.method=="POST":
        username=request.POST['username']
        issue_date=request.POST['issue_date']
        due_date=request.POST['due_date']
        time=request.POST['time']
        try:
            IssueBook.objects.create(username=username,issue_date=issue_date,due_date=due_date,time=time)
        except:
            HttpResponse("something went wrong")


    data=IssueBook.objects.all()
    return render(request,"schedule.html",{"data":data})

def dashboard(request):
    return render(request,"dashboard.html")

def unavailable_books(request):
   
    unavailable_books = Book.objects.filter(book_status=0)
   
    for book in unavailable_books:
        print(book.book_title)

    return render(request, 'unavailable_books.html', {'unavailable_books': unavailable_books})
print(unavailable_books)


   

def reserve_book(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    user_id = request.GET.get('id')
    if user_id:
          user = get_object_or_404(User, pk=user_id)
    else:
         return render(request, 'error.html', {'error_message': 'User id is missing'})
    
    if request.method == 'POST':
        book.is_reserved = True
        book.save()

    if book.book_status == 0 and book.is_reserved:
            Reservation.objects.create(username=user.username, book_name=book.book_title)
            print(f"Book '{book.book_title}' has been reserved. Reservation created.")
        
   

    return render(request, 'reservation_confirmation.html')





    