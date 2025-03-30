from django.shortcuts import render, get_object_or_404
from .models import Book
from django.core.paginator import Paginator
from django.db.models import Q
from home.models import Book

def browse_home(request):
    query = request.GET.get('q', '')
    category_filter = request.GET.get('category', '')

    books_list = Book.objects.all()

    if query:
        books_list = books_list.filter(
            Q(title__icontains=query) |
            Q(author__icontains=query) |
            Q(subject__icontains=query) |
            Q(isbn__icontains=query)
        )
    
    if category_filter:
        books_list = books_list.filter(subject=category_filter)

    books_list = books_list.order_by('title')
    subjects = Book.objects.exclude(subject__isnull=True).exclude(subject__exact='').values_list('subject', flat=True).distinct().order_by('subject')

    paginator = Paginator(books_list, 9)  # 9 books per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # categories = []
    # categories = Book.objects.values_list('category', flat=True).distinct()

    context = {
        'books': page_obj,
        'pagination': page_obj,
        'subjects': subjects,
    }

    return render(request, 'browse/browse.html', context)

def book_detail(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    return render(request, 'browse/book_detail.html', {'book': book})