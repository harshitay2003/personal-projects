
from django.urls import path
from app import views

urlpatterns = [
    path('', views.index),
    path('index',views.home),
    path('login/',views.login),
    path('authenticate',views.authenticate),
    path('adminpanel/',views.adminpanel),
    path('userpanel/',views.userpanel),
    path('book/',views.book),
    path('insertbook',views.insertbook),
    path('addbook/',views.addbook),
    path('update',views.updatedata),
    path('book/<int:id>',views.updateddata),
    path('delete',views.delete),
    path('signup/',views.signup),
    path('savedata',views.savedata),
    path('user/',views.showuser),
    path('Remove',views.removeuser),
    path('suspend_user/',views.suspend_user),
    
    path('requests/',views.requests),
    path('issue_book',views.issue_book),
    path('schedule',views.schedule),
    path('approveuser/',views.approveuser),
    path('approved_user',views.approved_user),
    path('dashboard/', views.dashboard),
    path('unavailable_books',views.unavailable_books),
   path('reserve_book/<int:book_id>', views.reserve_book)

    

]