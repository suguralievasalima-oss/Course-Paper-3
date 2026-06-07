# SimpleLibrary/library/forms.py

from django import forms
from .models import Book

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author', 'description', 'isbn', 'published_date', 'total_copies', 'cover_image']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter book title'}),
            'author': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter author name'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 1, 'placeholder': 'Provide a brief description of the book'}),
            'isbn': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 97979866785876'}),
            'published_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control', 'placeholder': 'YYYY-MM-DD'}),
            'total_copies': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'placeholder': 'e.g., 1, 5, 10'}),
            'cover_image': forms.ClearableFileInput(attrs={'class': 'form-control', 'lang': 'en'}), # Added lang="en" for potential browser hint
        }
        labels = {
            'title':  ' Book Title',
            'author': ' Author',
            'description': ' Description',
            'isbn': ' ISBN (optional)',
            'published_date': ' Publication Date (optional)',
            'total_copies': ' Total Copies',
            'cover_image': ' Cover Image (optional)',
        }
        help_texts = {
            'isbn': ' Enter the 13-digit ISBN for the book.',
            'published_date': ' Format: YYYY-MM-DD',
            'total_copies': ' Total number of physical copies available.',
            'cover_image':   ' Upload an image for the book cover.',
        }

