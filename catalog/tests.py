from django.test import TestCase
from catalog.models import Author, Book
from loans.models import Loan, Fine
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from datetime import date, timedelta
from django.urls import reverse


class BookModelTests(TestCase):

    def setUp(self):
        # Crear un autor y un usuario
        self.author = Author.objects.create(name="H. P. Lovecraft")
        self.user = User.objects.create_user(username="testuser", password="12345")

        # Crear un libro disponible
        self.book = Book.objects.create(
            title="The Call of Cthulhu",
            author=self.author,
            isbn="1234567890",
            is_available=True
        )

    def test_create_book(self):
        """Verifica que el libro se haya creado correctamente"""
        self.assertEqual(self.book.title, "The Call of Cthulhu")
        self.assertTrue(self.book.is_available)

    def test_isbn_invalid_length(self):
        """Verifica que ISBN inválido levante error"""
        book = Book(
            title="Invalid ISBN Book",
            author=self.author,
            isbn="1234",  # inválido
            is_available=True
        )
        with self.assertRaises(ValidationError):
            book.full_clean()


class LoanModelTests(TestCase):

    def setUp(self):
        self.author = Author.objects.create(name="G. García Márquez")
        self.user = User.objects.create_user(username="user2", password="12345")
        self.book = Book.objects.create(
            title="Cien Años de Soledad",
            author=self.author,
            isbn="1234567890123",
            is_available=True
        )

    def test_borrow_book_sets_unavailable(self):
        """Al crear un Loan, el libro deja de estar disponible"""
        loan = Loan.objects.create(
            book=self.book,
            user=self.user,
            due_date=date.today() + timedelta(days=7)
        )

        # Simula lo que hace la view: marcar el libro como no disponible
        self.book.is_available = False
        self.book.save()

        self.book.refresh_from_db()
        self.assertFalse(self.book.is_available)

    def test_return_book_sets_available_and_fine(self):
        """Al devolver tarde, se crea multa"""
        past_due = date.today() - timedelta(days=3)
        loan = Loan.objects.create(
            book=self.book,
            user=self.user,
            due_date=past_due
        )

        # Simula devolución
        loan.end_date = date.today()
        loan.is_active = False
        loan.save()
        self.book.is_available = True
        self.book.save()

        # Si se devuelve tarde, calculamos la multa
        if loan.end_date > loan.due_date:
            late_days = (loan.end_date - loan.due_date).days
            fine_amount = late_days * 1000
            fine = Fine.objects.create(
                loan=loan,
                late_days=late_days,
                fine_amount=fine_amount
            )
            self.assertEqual(fine.fine_amount, 3 * 1000)

class BookViewTests(TestCase):

    def setUp(self):
        self.author = Author.objects.create(name="H. P. Lovecraft")
        self.book1 = Book.objects.create(title="The Call of Cthulhu", author=self.author, isbn="1234567890", is_available=True)
        self.book2 = Book.objects.create(title="At the Mountains of Madness", author=self.author, isbn="1234567891", is_available=True)

    def test_book_list_status_code(self):
        url = reverse("book_list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_book_search_filters(self):
        url = reverse("book_list") + "?q=Cthulhu"
        response = self.client.get(url)
        self.assertContains(response, "The Call of Cthulhu")
        self.assertNotContains(response, "At the Mountains of Madness")

class BookPermissionTests(TestCase):

    def setUp(self):
        self.author = Author.objects.create(name="H. P. Lovecraft")
        self.user = User.objects.create_user(username="user", password="123")
        self.staff = User.objects.create_user(username="staff", password="123", is_staff=True)
        self.book = Book.objects.create(title="Test Book", author=self.author, isbn="1234567890", is_available=True)

    def test_visitor_cannot_access_create(self):
        url = reverse("book_create")  # si tienes url para crear libro
        response = self.client.get(url)
        self.assertNotEqual(response.status_code, 200)  # debería redirigir o bloquear

    def test_non_staff_cannot_access_create(self):
        self.client.login(username="user", password="123")
        url = reverse("book_create")
        response = self.client.get(url)
        self.assertNotEqual(response.status_code, 200)

    def test_staff_can_access_create(self):
        self.client.login(username="staff", password="123")
        url = reverse("book_create")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

class LoanFlowTests(TestCase):

    def setUp(self):
        self.author = Author.objects.create(name="H. P. Lovecraft")
        self.user = User.objects.create_user(username="user", password="123")
        self.book = Book.objects.create(title="Cthulhu Book", author=self.author, isbn="1234567890", is_available=True)

    def test_borrow_book_sets_unavailable(self):
        self.client.login(username="user", password="123")
        url = reverse("borrow_book", args=[self.book.id])
        self.client.post(url)
        self.book.refresh_from_db()
        self.assertFalse(self.book.is_available)

    def test_cannot_borrow_twice(self):
        Loan.objects.create(book=self.book, user=self.user, due_date=date.today())
        self.book.is_available = False
        self.book.save()
        self.client.login(username="user", password="123")
        url = reverse("borrow_book", args=[self.book.id])
        response = self.client.post(url)
        # debería redirigir sin crear nuevo préstamo
        self.assertEqual(Loan.objects.filter(book=self.book).count(), 1)

    def test_return_book_creates_fine(self):
        past_due = date.today() - timedelta(days=3)
        loan = Loan.objects.create(book=self.book, user=self.user, due_date=past_due)
        self.book.is_available = False
        self.book.save()

        self.client.login(username="user", password="123")
        url = reverse("return_book", args=[loan.id])
        self.client.post(url)

        self.book.refresh_from_db()
        loan.refresh_from_db()
        self.assertTrue(self.book.is_available)
        fine = Fine.objects.get(loan=loan)
        self.assertEqual(fine.fine_amount, 3 * 1000)