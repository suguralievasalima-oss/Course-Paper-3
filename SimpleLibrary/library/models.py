# SimpleLibrary/library/models.py

from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from PIL import Image  # Импорт для обработки изображений (Pillow)
from io import BytesIO
from django.core.files.uploadedfile import InMemoryUploadedFile
import sys

User = get_user_model()  # Получаем текущую активную модель пользователя Django


class Book(models.Model):
    title = models.CharField(max_length=200, verbose_name="Название книги")
    author = models.CharField(max_length=100, verbose_name="Автор")
    description = models.TextField(blank=True, null=True, verbose_name="Описание")
    total_copies = models.PositiveIntegerField(default=1, verbose_name="Общее количество копий")
    available_copies = models.PositiveIntegerField(default=1, verbose_name="Доступные копии")
    isbn = models.CharField(max_length=13, unique=True, blank=True, null=True, help_text="Формат ISBN-13",
                            verbose_name="ISBN")
    cover_image = models.ImageField(upload_to='book_covers/', blank=True, null=True, verbose_name="Обложка")
    published_date = models.DateField(blank=True, null=True, verbose_name="Дата публикации")

    def save(self, *args, **kwargs):
        # При создании новой книги, устанавливаем available_copies равным total_copies
        if not self.pk:  # Проверяем, является ли это новой записью
            self.available_copies = self.total_copies

        super().save(*args, **kwargs)

        # Обработка и изменение размера изображения после сохранения
        if self.cover_image:
            img = Image.open(self.cover_image.path)

            if img.height > 600 or img.width > 600:  # Максимальный размер 600x600
                output_size = (600, 600)
                img.thumbnail(output_size)

                # Сохраняем измененное изображение
                img.save(self.cover_image.path)

    def __str__(self):
        return f"{self.title} by {self.author}"

    class Meta:
        verbose_name = "Книга"
        verbose_name_plural = "Книги"
        ordering = ['title']  # Сортировка книг по названию по умолчанию


class Loan(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='loans', verbose_name="Книга")
    borrower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='borrowed_books', verbose_name="Заемщик")
    borrow_date = models.DateField(default=timezone.now, verbose_name="Дата выдачи")
    due_date = models.DateField(verbose_name="Дата возврата")
    return_date = models.DateField(blank=True, null=True, verbose_name="Дата фактического возврата")

    class Meta:
        verbose_name = "Выдача"
        verbose_name_plural = "Выдачи"
        # Для простоты, allow_reborrow = True, если книга уже возвращена.
        # Если нужна уникальность активных займов, можно добавить:
        # unique_together = ('book', 'borrower', 'return_date')
        ordering = ['-borrow_date']  # Сначала самые новые выдачи

    def __str__(self):
        status = "Взята"
        if self.return_date:
            status = "Возвращена"
        elif self.due_date < timezone.now().date():
            status = "Просрочена"
        return f"{self.borrower.username} взял '{self.book.title}' ({status})"

