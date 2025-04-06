from django.shortcuts import render, get_object_or_404, redirect  # Added redirect here
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from home.models import Book, UserProfile
from django.contrib import messages

def browse_home(request):
    query = request.GET.get('q', '')
    category_filter = request.GET.get('category', '')

    books_list = Book.objects.all()
    if query:
        books_list = books_list.filter(
            Q(title__icontains=query) | Q(author__icontains=query) |
            Q(subject__icontains=query) | Q(isbn__icontains=query)
        )
    if category_filter:
        books_list = books_list.filter(subject=category_filter)

    books_list = books_list.order_by('title')
    subjects = Book.objects.exclude(subject__isnull=True).exclude(subject__exact='').values_list('subject', flat=True).distinct().order_by('subject')

    paginator = Paginator(books_list, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Handle borrow action
    if request.method == 'POST' and request.user.is_authenticated:
        book_id = request.POST.get('book_id')
        book = get_object_or_404(Book, pk=book_id)
        user_profile = request.user.userprofile
        if book not in user_profile.borrowed_books.all():
            user_profile.borrowed_books.add(book)
            book.book_status = 'borrowed'
            book.save()
            messages.success(request, f"You have borrowed '{book.title}'!")
        else:
            messages.warning(request, f"You already borrowed '{book.title}'!")
        return redirect('browse')  # This line now works with redirect imported

    context = {
        'books': page_obj,
        'pagination': page_obj,
        'subjects': subjects,
    }
    return render(request, 'browse/browse.html', context)

def book_detail(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    return render(request, 'browse/book_detail.html', {'book': book})