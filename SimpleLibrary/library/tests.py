# SimpleLibrary/library/tests.py

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Book, Loan
import datetime

User = get_user_model()


class BookModelTest(TestCase):
    def test_book_creation(self):
        book = Book.objects.create(title="Test Title", author="Test Author", total_copies=5)
        self.assertEqual(book.title, "Test Title")
        self.assertEqual(book.available_copies, 5)
        self.assertEqual(str(book), "Test Title by Test Author")

    def test_available_copies_cannot_exceed_total_copies_on_initial_save(self):
        book = Book.objects.create(title="Test", author="Test", total_copies=3)
        self.assertEqual(book.available_copies, 3)


class LoanModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.book = Book.objects.create(title="Loan Test Book", author="Loan Author", total_copies=1)

    def test_loan_creation(self):
        due_date = timezone.now().date() + datetime.timedelta(days=14)
        loan = Loan.objects.create(book=self.book, borrower=self.user, due_date=due_date)
        self.assertIsNotNone(loan.pk)
        self.assertEqual(loan.borrower, self.user)
        self.assertEqual(loan.book, self.book)
        self.assertIsNone(loan.return_date)

    def test_loan_str_method(self):
        due_date = timezone.now().date() + datetime.timedelta(days=14)
        loan = Loan.objects.create(book=self.book, borrower=self.user, due_date=due_date)
        self.assertIn("Borrowed", str(loan))

        loan.return_date = timezone.now().date()
        loan.save()
        self.assertIn("Returned", str(loan))


class ViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.employee = User.objects.create_user(username='employee', password='password')
        self.librarian = User.objects.create_user(username='librarian', password='password', is_staff=True)
        self.book1 = Book.objects.create(title="Book 1", author="Author A", total_copies=2, available_copies=2)
        self.book2 = Book.objects.create(title="Book 2", author="Author B", total_copies=1, available_copies=1)
        self.book_unavailable = Book.objects.create(title="No stock", author="Auth C", total_copies=1,
                                                    available_copies=0)

    def test_book_list_view(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.book1.title)
        self.assertContains(response, self.book2.title)
        self.assertTemplateUsed(response, 'library/book_list.html')

    def test_book_detail_view(self):
        response = self.client.get(reverse('book_detail', args=[self.book1.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.book1.title)
        self.assertTemplateUsed(response, 'library/book_detail.html')

    @classmethod
    def tearDownClass(cls):
        User.objects.all().delete()
        Book.objects.all().delete()
        super().tearDownClass()


class AuthenticatedViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.employee = User.objects.create_user(username='employee', password='password')
        self.librarian = User.objects.create_user(username='librarian', password='password', is_staff=True)
        self.book1 = Book.objects.create(title="Book Alpha", author="Auth A", total_copies=2, available_copies=2)
        self.book2 = Book.objects.create(title="Book Beta", author="Auth B", total_copies=1, available_copies=1)
        self.book_unavailable = Book.objects.create(title="No stock", author="Auth C", total_copies=1,
                                                    available_copies=0)

    def test_employee_can_borrow_book(self):
        self.client.login(username='employee', password='password')
        response = self.client.post(reverse('borrow_book', args=[self.book1.pk]))
        self.assertEqual(response.status_code, 302)
        self.book1.refresh_from_db()
        self.assertEqual(self.book1.available_copies, 1)
        self.assertTrue(Loan.objects.filter(book=self.book1, borrower=self.employee, return_date__isnull=True).exists())

    def test_employee_cannot_borrow_unavailable_book(self):
        self.client.login(username='employee', password='password')
        response = self.client.post(reverse('borrow_book', args=[self.book_unavailable.pk]))
        self.assertEqual(response.status_code, 302)
        messages = list(response.wsgi_request._messages)
        self.assertEqual(str(messages[0]), f"Sorry, '{self.book_unavailable.title}' is currently not available.")
        self.book_unavailable.refresh_from_db()
        self.assertEqual(self.book_unavailable.available_copies, 0)
        self.assertFalse(Loan.objects.filter(book=self.book_unavailable, borrower=self.employee).exists())

    def test_employee_cannot_borrow_same_book_twice(self):
        self.client.login(username='employee', password='password')
        self.client.post(reverse('borrow_book', args=[self.book1.pk]))

        response = self.client.post(reverse('borrow_book', args=[self.book1.pk]))
        self.assertEqual(response.status_code, 302)
        messages = list(response.wsgi_request._messages)
        self.assertEqual(str(messages[0]),
                         f"You currently have '{self.book1.title}' borrowed. Please return it before borrowing again.")
        self.book1.refresh_from_db()
        self.assertEqual(self.book1.available_copies, 1)

    def test_employee_can_return_book(self):
        self.client.login(username='employee', password='password')
        self.client.post(reverse('borrow_book', args=[self.book1.pk]))
        loan = Loan.objects.get(book=self.book1, borrower=self.employee, return_date__isnull=True)

        response = self.client.post(reverse('return_book', args=[loan.pk]))
        self.assertEqual(response.status_code, 302)
        loan.refresh_from_db()
        self.assertIsNotNone(loan.return_date)
        self.book1.refresh_from_db()
        self.assertEqual(self.book1.available_copies, 2)

    def test_my_loans_view(self):
        self.client.login(username='employee', password='password')
        self.client.post(reverse('borrow_book', args=[self.book1.pk]))
        response = self.client.get(reverse('my_loans'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.book1.title)
        self.assertTemplateUsed(response, 'library/my_loans.html')

    def test_librarian_can_add_book(self):
        self.client.login(username='librarian', password='password')
        response = self.client.post(reverse('book_add'), {
            'title': 'New Librarian Book',
            'author': 'Librarian',
            'total_copies': 5,
            'description': 'A new book.',
            'isbn': '1234567890123',
            'published_date': '2023-01-01',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Book.objects.filter(title='New Librarian Book').exists())
        new_book = Book.objects.get(title='New Librarian Book')
        self.assertEqual(new_book.available_copies, 5)

    def test_employee_cannot_add_book(self):
        self.client.login(username='employee', password='password')
        response = self.client.get(reverse('book_add'))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith('/accounts/login/'))

    def test_librarian_can_manage_loans(self):
        self.client.login(username='employee', password='password')
        self.client.post(reverse('borrow_book', args=[self.book1.pk]))
        self.client.logout()

        self.client.login(username='librarian', password='password')
        response = self.client.get(reverse('manage_loans'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.book1.title)
        self.assertTemplateUsed(response, 'library/manage_loans.html')

    def test_librarian_can_mark_loan_as_returned(self):
        self.client.login(username='employee', password='password')
        self.client.post(reverse('borrow_book', args=[self.book1.pk]))
        loan = Loan.objects.get(book=self.book1, borrower=self.employee, return_date__isnull=True)
        self.client.logout()

        self.client.login(username='librarian', password='password')
        response = self.client.post(reverse('librarian_return_book', args=[loan.pk]))
        self.assertEqual(response.status_code, 302)

        loan.refresh_from_db()
        self.assertIsNotNone(loan.return_date)
        self.book1.refresh_from_db()
        self.assertEqual(self.book1.available_copies, 2)
