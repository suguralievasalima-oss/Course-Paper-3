# SimpleLibrary/library/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('', views.book_list, name='home'),  # Главная страница - это список книг
    path('books/', views.book_list, name='book_list'),
    path('books/<int:pk>/', views.book_detail, name='book_detail'),
    path('books/<int:pk>/borrow/', views.borrow_book, name='borrow_book'),

    path('loans/my/', views.my_loans, name='my_loans'),
    path('loans/<int:pk>/return/', views.return_book, name='return_book'),

    # URL-ы специфичные для библиотекаря (требуют is_staff=True)
    path('books/add/', views.book_add, name='book_add'),
    path('books/<int:pk>/edit/', views.book_edit, name='book_edit'),
    path('books/<int:pk>/delete/', views.book_delete, name='book_delete'),
    path('loans/manage/', views.manage_loans, name='manage_loans'),
    path('loans/<int:pk>/librarian_return/', views.librarian_return_book, name='librarian_return_book'),
]
