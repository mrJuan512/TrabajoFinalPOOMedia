from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import user_passes_test
from django.contrib.admin.views.decorators import staff_member_required
from loans.models import Loan
from django.core.paginator import Paginator
from .forms import BookForm
from .models import Book


def book_list(request):

    query = request.GET.get("q")

    if query:
        books = Book.objects.filter(
            title__icontains=query
        ) | Book.objects.filter(
            author__name__icontains=query
        )
    else:
        books = Book.objects.all()

    paginator = Paginator(books, 10)

    page = request.GET.get("page")

    books = paginator.get_page(page)

    return render(request, "catalog/book_list.html", {"books": books})

def book_detail(request, book_id):

    book = get_object_or_404(Book, id=book_id)

    last_loan = Loan.objects.filter(book=book).order_by("-start_date").first()

    return render(
        request,
        "catalog/book_detail.html",
        {
            "book": book,
            "last_loan": last_loan
        }
    )

@user_passes_test(lambda u: u.is_staff)
def create_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('book_list')
    else:
        form = BookForm()
    return render(request, 'catalog/book_form.html', {'form': form})

@user_passes_test(lambda u: u.is_staff)
def edit_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            return redirect('book_detail', book_id=book.id)
    else:
        form = BookForm(instance=book)
    
    return render(request, 'catalog/book_form.html', {'form': form, 'book': book})

@user_passes_test(lambda u: u.is_staff)
def delete_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    
    if request.method == 'POST':
        book.delete()
        return redirect('book_list')
    
    return render(request, 'catalog/book_confirm_delete.html', {'book': book})


@staff_member_required
def book_create(request):
    if request.method == "POST":
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("book_list")
    else:
        form = BookForm()
    return render(request, "catalog/book_form.html", {"form": form})