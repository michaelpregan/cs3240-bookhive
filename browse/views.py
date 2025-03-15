from django.shortcuts import render, get_object_or_404
from .models import Book
from django.core.paginator import Paginator

def browse_home(request):
    query = request.GET.get('q', '')
    # category = request.GET.get('category', '')

    books = Book.objects.all()

    if query:
        books = books.filter(title__icontains=query)
    
    # if category:
        # books = books.filter(category=category)

    paginator = Paginator(books, 9)  # 9 books per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = []
    # categories = Book.objects.values_list('category', flat=True).distinct()

    context = {
        'books': page_obj,
        'pagination': page_obj,
        'categories': categories,
    }

    return render(request, 'browse/browse.html', context)

def book_detail(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    return render(request, 'browse/book_detail.html', {'book': book})