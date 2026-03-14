from django.shortcuts import redirect, get_object_or_404, render
from catalog.models import Book
from django.contrib.auth.decorators import login_required
from datetime import date, timedelta
from .models import Loan, Fine

@login_required
def my_loans(request):

    loans = Loan.objects.filter(user=request.user, is_active=True)

    return render(request, "loans/my_loans.html", {"loans": loans})

@login_required
def borrow_book(request, book_id):

    book = get_object_or_404(Book, id=book_id)

    if not book.is_available:
        return redirect("book_detail", book_id=book.id)

    Loan.objects.create(
        book=book,
        user=request.user,
        due_date=date.today() + timedelta(days=7)
    )

    book.is_available = False
    book.save()

    return redirect("book_detail", book_id=book.id)

@login_required
def return_book(request, loan_id):

    loan = get_object_or_404(Loan, id=loan_id, user=request.user)

    if not loan.is_active:
        return redirect("my_loans")

    today = date.today()

    loan.end_date = today
    loan.is_active = False
    loan.save()

    book = loan.book
    book.is_available = True
    book.save()

    # calcular retraso
    if today > loan.due_date:

        late_days = (today - loan.due_date).days
        fine_amount = late_days * 1000

        Fine.objects.create(
            loan=loan,
            late_days=late_days,
            fine_amount=fine_amount
        )

    return redirect("my_loans")

@login_required
def my_loans(request):

    loans = Loan.objects.filter(user=request.user).order_by("-start_date")

    return render(request, "loans/my_loans.html", {"loans": loans})