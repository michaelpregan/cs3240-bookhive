from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from BookHive import settings
from .forms import ProfileSettingsForm, BookForm, CollectionForm
from .models import UserProfile, Book, Collection
import boto3

def home(request):
    if request.user.is_authenticated:
        if not hasattr(request.user, 'userprofile'):
            return redirect('profile_settings')

        if request.user.userprofile.user_type == "librarian":
            return redirect('librarian_view')
        elif request.user.userprofile.user_type == "patron":
            return redirect('patron_view')

    return render(request, "home/home.html")

def learn_more(request):
    return render(request, 'learn_more.html')

@login_required
def patron_view(request):
    patron_location = request.user.userprofile.location
    books = Book.objects.filter(owner__userprofile__location=patron_location)
    return render(request, "home/patron_view.html", {"books": books})

@login_required
def librarian_view(request):
    if request.user.userprofile.user_type != "librarian":
        return redirect('home')

    books = Book.objects.filter(owner=request.user)
    collections = Collection.objects.filter(creator=request.user)

    return render(request, 'home/librarian_view.html', {
        'books': books,
        'collections': collections,
    })

@login_required
def profile_settings(request):
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = ProfileSettingsForm(request.POST, request.FILES, instance=user_profile)
        if form.is_valid():
            profile = form.save(commit=False)
            if "profile_picture" in request.FILES:
                uploaded_file = request.FILES["profile_picture"]
                uploaded_file.seek(0)
                profile.profile_picture = uploaded_file
            profile.save()
            return redirect("home")
    else:
        form = ProfileSettingsForm(instance=user_profile)

    return render(request, "home/profile_settings.html", {"form": form})

@login_required
def add_book(request):
    if request.user.userprofile.user_type != "librarian":
        return redirect('home')
    
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save(commit=False)
            if "book_picture" in request.FILES:
                uploaded_file = request.FILES["book_picture"]
                uploaded_file.seek(0)
                book.book_picture = uploaded_file
            book.owner = request.user 
            form.save()
            return redirect('librarian_view')  
    else:
        form = BookForm()
    
    return render(request, 'home/book_form.html', {'form': form})

@login_required
def edit_book(request, book_id):
    book = get_object_or_404(Book, pk=book_id, owner=request.user)
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            book = form.save(commit=False)
            if "book_picture" in request.FILES:
                uploaded_file = request.FILES["book_picture"]
                uploaded_file.seek(0)
                book.book_picture = uploaded_file
            book.save()
            return redirect('librarian_view')
    else:
        form = BookForm(instance=book)
    return render(request, 'home/book_form.html', {'form': form})

@login_required
def delete_book(request, book_id):
    book = get_object_or_404(Book, pk=book_id, owner=request.user)
    if request.method == 'POST':
        book.delete()
        return redirect('librarian_view')
    return redirect('librarian_view')

@login_required
def add_collection(request):
    if request.user.userprofile.user_type != "librarian":
        return redirect('home')
    
    if request.method == 'POST':
        form = CollectionForm(request.POST, user=request.user)
        if form.is_valid():
            collection = form.save(commit=False)
            collection.creator = request.user
            collection.save()
            form.save_m2m()
            return redirect('librarian_view')
    else:
        form = CollectionForm(user=request.user)
    
    return render(request, 'home/collection_form.html', {'form': form})

@login_required
def edit_collection(request, collection_id):
    collection = get_object_or_404(Collection, pk=collection_id, creator=request.user)
    if request.method == 'POST':
        form = CollectionForm(request.POST, instance=collection, user=request.user)
        if form.is_valid():
            collection = form.save(commit=False)
            collection.save()
            form.save_m2m()
            return redirect('librarian_view')
    else:
        form = CollectionForm(instance=collection, user=request.user)
    return render(request, 'home/collection_form.html', {'form': form})

@login_required
def delete_collection(request, collection_id):
    collection = get_object_or_404(Collection, pk=collection_id, creator=request.user)
    if request.method == 'POST':
        collection.delete()
        return redirect('librarian_view')
    return redirect('librarian_view')

@login_required
def book_detail(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    if request.user.userprofile.user_type == "patron" and book.owner != request.user:
        return redirect('patron_view')
    return render(request, 'home/book_detail.html', {'book': book})

@login_required
def collection_detail(request, collection_id):
    collection = get_object_or_404(Collection, pk=collection_id, creator=request.user)
    return render(request, 'home/collection_detail.html', {'collection': collection})