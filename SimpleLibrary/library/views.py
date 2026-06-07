# SimpleLibrary/library/views.py

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from .models import Book, Loan
from .forms import BookForm
import datetime


# Helper function for librarian permission check
def is_librarian(user):
    return user.is_staff  # For a junior project, is_staff is our "librarian" role


# --- Public Views (Employee & Librarian) ---

def book_list(request):
    """
    Displays a list of all books, with search functionality.
    Serves as the home page.
    """
    query = request.GET.get('q')
    books = Book.objects.all()

    if query:
        books = books.filter(title__icontains=query) | \
                books.filter(author__icontains=query) | \
                books.filter(isbn__icontains=query)

    context = {
        'books': books,
        'query': query
    }
    return render(request, 'library/book_list.html', context)


def book_detail(request, pk):
    """
    Displays details of a single book.
    """
    book = get_object_or_404(Book, pk=pk)
    has_borrowed = False
    active_loan = None

    if request.user.is_authenticated:
        # Check if the user has an active loan for this book
        active_loan = Loan.objects.filter(book=book, borrower=request.user, return_date__isnull=True).first()
        if active_loan:
            has_borrowed = True

    context = {
        'book': book,
        'has_borrowed': has_borrowed,
        'active_loan': active_loan,
    }
    return render(request, 'library/book_detail.html', context)


@login_required
def borrow_book(request, pk):
    """
    Allows a logged-in user to borrow an available book.
    """
    book = get_object_or_404(Book, pk=pk)

    if request.method == 'POST':
        if book.available_copies > 0:
            # Check if the user already has an active loan for this specific book
            if Loan.objects.filter(book=book, borrower=request.user, return_date__isnull=True).exists():
                messages.warning(request,
                                 f"You currently have '{book.title}' borrowed. Please return it before borrowing again.")
                return redirect('book_detail', pk=book.pk)

            # Create a new loan
            due_date = timezone.now().date() + datetime.timedelta(days=14)  # 2-week loan period
            Loan.objects.create(book=book, borrower=request.user, due_date=due_date)
            book.available_copies -= 1
            book.save()
            messages.success(request,
                             f"You have successfully borrowed '{book.title}'. Due date: {due_date.strftime('%d.%m.%Y')}.")
        else:
            messages.error(request, f"Sorry, '{book.title}' is currently not available.")
        return redirect('book_detail', pk=book.pk)
    return redirect('book_detail', pk=book.pk)


@login_required
def return_book(request, pk):
    """
    Allows a logged-in user to return a borrowed book.
    """
    loan = get_object_or_404(Loan, pk=pk, borrower=request.user, return_date__isnull=True)

    if request.method == 'POST':
        loan.return_date = timezone.now().date()
        loan.save()
        loan.book.available_copies += 1
        loan.book.save()
        messages.success(request, f"You have successfully returned '{loan.book.title}'.")
        return redirect('my_loans')

    return redirect('my_loans')


@login_required
def my_loans(request):
    """
    Displays all books currently borrowed by the logged-in user.
    """
    active_loans = Loan.objects.filter(borrower=request.user, return_date__isnull=True).order_by('due_date')
    past_loans = Loan.objects.filter(borrower=request.user, return_date__isnull=False).order_by('-borrow_date')

    context = {
        'active_loans': active_loans,
        'past_loans': past_loans,
        'today': timezone.now().date(),
    }
    return render(request, 'library/my_loans.html', context)


# --- Librarian Views ---

@login_required
@user_passes_test(is_librarian)
def book_add(request):
    """
    Allows a librarian to add a new book to the library.
    """
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save(commit=False)
            book.save()
            messages.success(request, f"'{book.title}' added successfully!")
            return redirect('book_detail', pk=book.pk)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = BookForm()
    return render(request, 'library/book_form.html', {'form': form, 'title': 'Add New Book'})


@login_required
@user_passes_test(is_librarian)
def book_edit(request, pk):
    """
    Allows a librarian to edit an existing book's details.
    """
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            old_total_copies = book.total_copies
            new_total_copies = form.cleaned_data['total_copies']

            if new_total_copies != old_total_copies:
                difference = new_total_copies - old_total_copies
                book.available_copies += difference
                if book.available_copies < 0:
                    book.available_copies = 0

            form.save()
            messages.success(request, f"'{book.title}' updated successfully!")
            return redirect('book_detail', pk=book.pk)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = BookForm(instance=book)
    return render(request, 'library/book_form.html', {'form': form, 'title': 'Edit Book'})


@login_required
@user_passes_test(is_librarian)
def book_delete(request, pk):
    """
    Allows a librarian to delete a book.
    """
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        if book.loans.filter(return_date__isnull=True).exists():
            messages.error(request, f"Cannot delete '{book.title}'. There are active loans for this book.")
            return redirect('book_detail', pk=book.pk)

        book.delete()
        messages.success(request, f"Book '{book.title}' deleted successfully.")
        return redirect('book_list')
    return render(request, 'library/book_confirm_delete.html', {'book': book})


@login_required
@user_passes_test(is_librarian)
def manage_loans(request):
    """
    Allows a librarian to view and manage all active and overdue loans.
    """
    active_loans = Loan.objects.filter(return_date__isnull=True).order_by('due_date')
    overdue_loans = active_loans.filter(due_date__lt=timezone.now().date())
    returned_loans_recent = Loan.objects.filter(return_date__isnull=False).order_by('-return_date')[:10]

    context = {
        'active_loans': active_loans,
        'overdue_loans': overdue_loans,
        'returned_loans_recent': returned_loans_recent,
        'today': timezone.now().date(),
    }
    return render(request, 'library/manage_loans.html', context)


@login_required
@user_passes_test(is_librarian)
def librarian_return_book(request, pk):
    """
    Librarian marks a specific loan as returned.
    """
    loan = get_object_or_404(Loan, pk=pk, return_date__isnull=True)

    if request.method == 'POST':
        loan.return_date = timezone.now().date()
        loan.save()
        loan.book.available_copies += 1
        loan.book.save()
        messages.success(request, f"'{loan.book.title}' (borrowed by {loan.borrower.username}) marked as returned.")
        return redirect('manage_loans')

    return redirect('manage_loans')


#python manage.py runserver