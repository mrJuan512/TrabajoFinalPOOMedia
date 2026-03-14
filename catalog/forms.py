# catalog/forms.py
from django import forms
from .models import Book

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author', 'isbn', 'is_available']

    def clean_isbn(self):
        isbn = self.cleaned_data['isbn']

        # Validación simple: ISBN debe tener 10 o 13 dígitos
        if not isbn.isdigit() or len(isbn) not in (10, 13):
            raise forms.ValidationError("ISBN must be 10 or 13 digits.")

        # Validar que no exista otro libro con el mismo ISBN
        if Book.objects.filter(isbn=isbn).exists():
            raise forms.ValidationError("A book with this ISBN already exists.")

        return isbn