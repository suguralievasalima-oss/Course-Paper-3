# SimpleLibrary/library/admin.py

from django.contrib import admin
from django.utils import timezone
from .models import Book, Loan


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'total_copies', 'available_copies', 'isbn', 'published_date')
    search_fields = ('title', 'author', 'isbn')
    list_filter = ('author', 'published_date')
    readonly_fields = ('available_copies',)

    fieldsets = (
        (None, {
            'fields': ('title', 'author', 'description', 'isbn', 'published_date', 'cover_image')
        }),
        ('Quantity and Availability', {  # Изменено
            'fields': ('total_copies', 'available_copies')
        }),
    )


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ('book', 'borrower', 'borrow_date', 'due_date', 'return_date', 'is_overdue_display',
                    'mark_as_returned_action')
    list_filter = ('borrow_date', 'due_date', 'return_date')
    search_fields = ('book__title', 'borrower__username', 'borrower__first_name', 'borrower__last_name')
    date_hierarchy = 'borrow_date'

    actions = ['mark_loans_as_returned']

    def is_overdue_display(self, obj):
        if not obj.return_date and obj.due_date < timezone.now().date():
            return True
        return False

    is_overdue_display.boolean = True
    is_overdue_display.short_description = "Overdue"  # Изменено

    def mark_as_returned_action(self, obj):
        if not obj.return_date:
            return admin.display(description="Mark as Returned")(
                lambda self, obj: self._mark_loan_returned(obj)
            )
        return "Returned"

    mark_as_returned_action.short_description = "Action"  # Изменено
    mark_as_returned_action.allow_tags = True

    def _mark_loan_returned(self, loan):
        if not loan.return_date:
            loan.return_date = timezone.now().date()
            loan.save()
            loan.book.available_copies += 1
            loan.book.save()
            return f'<a href="#" onclick="return false;">Returned</a>'
        return 'Returned'

    @admin.action(description='Mark selected loans as returned')  # Изменено
    def mark_loans_as_returned(self, request, queryset):
        count = 0
        for loan in queryset:
            if not loan.return_date:
                loan.return_date = timezone.now().date()
                loan.save()
                loan.book.available_copies += 1
                loan.book.save()
                count += 1
        self.message_user(request, f'{count} loans were successfully marked as returned.', level='success')  # Изменено
