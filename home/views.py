from django.contrib.auth.models import User
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from BookHive import settings
from .forms import ProfileSettingsForm, BookForm, CollectionForm, AuthorizedUsersForm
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
    if request.user.userprofile.user_type != "patron":
        return redirect('home')
    books = Book.objects.filter(owner=request.user)
    collections = Collection.objects.filter(creator=request.user)
    authorized_collections = Collection.objects.filter(authorized_users=request.user)
    return render(request, 'home/patron_view.html', {
        'books': books,
        'collections': collections,
        'authorized_collections': authorized_collections
    })

@login_required
def librarian_view(request):
    if request.user.userprofile.user_type != "librarian":
        return redirect('home')
    books = Book.objects.filter(owner=request.user)
    collections = Collection.objects.filter(creator=request.user)
    authorized_collections = Collection.objects.filter(authorized_users=request.user)
    return render(request, 'home/librarian_view.html', {
        'books': books,
        'collections': collections,
        'authorized_collections': authorized_collections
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
    if request.user.userprofile.user_type not in ["librarian", "patron"]:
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

            selected_collections = form.cleaned_data.get('collections')
            for collection in selected_collections:
                collection.items.add(book)

            return redirect('patron_view' if request.user.userprofile.user_type == "patron" else 'librarian_view')  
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

            for collection in Collection.objects.filter(items=book):
                collection.items.remove(book)
            selected_collections = form.cleaned_data.get('collections')
            for collection in selected_collections:
                collection.items.add(book)

            return redirect('patron_view' if request.user.userprofile.user_type == "patron" else 'librarian_view')
    else:
        form = BookForm(instance=book)
    return render(request, 'home/book_form.html', {'form': form})

@login_required
def delete_book(request, book_id):
    book = get_object_or_404(Book, pk=book_id, owner=request.user)
    if request.method == 'POST':
        book.delete()
        return redirect('patron_view' if request.user.userprofile.user_type == "patron" else 'librarian_view')
    return redirect('patron_view' if request.user.userprofile.user_type == "patron" else 'librarian_view')

@login_required
def add_collection(request):
    if request.user.userprofile.user_type not in ["librarian", "patron"]:
        return redirect('home')
    
    # Get books not in any private collection
    restricted_books = Book.objects.filter(collections__is_public=False).distinct()
    available_books = Book.objects.exclude(id__in=restricted_books)
    
    if request.method == 'POST':
        form = CollectionForm(request.POST, user=request.user)
        if form.is_valid():
            collection = form.save(commit=False)
            collection.creator = request.user
            # Force patron collections to be public
            if request.user.userprofile.user_type == "patron":
                collection.is_public = True
            # Validate selected items
            selected_items = form.cleaned_data['items']
            for item in selected_items:
                private_collections = Collection.objects.filter(items=item, is_public=False)
                if private_collections.exists():
                    return render(request, 'home/collection_form.html', {
                        'form': form,
                        'error': f"Item '{item.title}' is already in a private collection and cannot be added."
                    })
            collection.save()
            form.save_m2m()
            if not collection.is_public:
                return redirect('add_authorized_users', collection_id=collection.id)
            collection.authorized_users.set(User.objects.filter().values_list('id', flat=True))
            return redirect('patron_view' if request.user.userprofile.user_type == "patron" else 'librarian_view')
    else:
        form = CollectionForm(user=request.user)
        # Restrict items field to available books
        form.fields['items'].queryset = available_books
        # Hide is_public for patrons
        if request.user.userprofile.user_type == "patron":
            del form.fields['is_public']

    return render(request, 'home/collection_form.html', {'form': form})

@login_required
def edit_collection(request, collection_id):
    collection = get_object_or_404(Collection, pk=collection_id, creator=request.user)
    
    # Get books not in any private collection, except this one if it's private
    restricted_books = Book.objects.filter(collections__is_public=False).exclude(collections__id=collection.id).distinct()
    available_books = Book.objects.exclude(id__in=restricted_books)
    
    if request.method == 'POST':
        form = CollectionForm(request.POST, instance=collection, user=request.user)
        if form.is_valid():
            updated_collection = form.save(commit=False)
            # Force patron collections to be public
            if request.user.userprofile.user_type == "patron":
                updated_collection.is_public = True
            # Validate selected items
            selected_items = form.cleaned_data['items']
            for item in selected_items:
                private_collections = Collection.objects.filter(items=item, is_public=False).exclude(id=collection.id)
                if private_collections.exists():
                    return render(request, 'home/collection_form.html', {
                        'form': form,
                        'error': f"Item '{item.title}' is already in another private collection."
                    })
            updated_collection.save()
            form.save_m2m()
            if not collection.is_public:
                return redirect('add_authorized_users', collection_id=collection.id)
            print(User.objects.values())
            collection.authorized_users.set(User.objects.filter().values_list('id', flat=True))
            return redirect('patron_view' if request.user.userprofile.user_type == "patron" else 'librarian_view')
    else:
        form = CollectionForm(instance=collection, user=request.user)
        # Restrict items field to available books
        form.fields['items'].queryset = available_books
        # Hide is_public for patrons
        if request.user.userprofile.user_type == "patron":
            del form.fields['is_public']
    return render(request, 'home/collection_form.html', {'form': form})


from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from home.models import Book, UserProfile
from django.contrib import messages

@login_required
def borrowed_books(request):
    user_profile = request.user.userprofile
    books_list = user_profile.borrowed_books.all()

    # Apply pagination (like browse)
    paginator = Paginator(books_list, 9)  # 9 books per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Handle return action
    if request.method == 'POST':
        book_id = request.POST.get('book_id')
        book = get_object_or_404(Book, pk=book_id)
        if book in user_profile.borrowed_books.all():
            user_profile.borrowed_books.remove(book)
            book.book_status = 'available'
            book.save()
            messages.success(request, f"You have returned '{book.title}'!")
        else:
            messages.warning(request, f"'{book.title}' was not in your borrowed list!")
        return redirect('borrowed_books')

    # Subjects for filter (optional, can remove if not needed)
    subjects = Book.objects.exclude(subject__isnull=True).exclude(subject__exact='').values_list('subject', flat=True).distinct().order_by('subject')

    context = {
        'books': page_obj,
        'pagination': page_obj,
        'subjects': subjects,
    }
    return render(request, 'borrowed_books.html', context)


@login_required
def delete_collection(request, collection_id):
    collection = get_object_or_404(Collection, pk=collection_id, creator=request.user)
    if request.method == 'POST':
        collection.delete()
        return redirect('patron_view' if request.user.userprofile.user_type == "patron" else 'librarian_view')
    return redirect('patron_view' if request.user.userprofile.user_type == "patron" else 'librarian_view')

@login_required
def book_detail(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    if request.user.userprofile.user_type == "patron" and book.owner != request.user:
        return render(request, 'home/book_detail.html', {'book': book})
    return render(request, 'home/book_detail.html', {'book': book})

@login_required
def collection_detail(request, collection_id):
    collection = get_object_or_404(Collection, pk=collection_id)

    if not collection.is_public:
        if (request.user != collection.creator and
            request.user not in collection.authorized_users.all() and
            request.user.userprofile.user_type != "librarian"):
            return redirect('patron_view')
    return render(request, 'home/collection_detail.html', {'collection': collection})

@login_required
def add_authorized_users(request, collection_id):
    collection = get_object_or_404(Collection, id=collection_id, creator=request.user)

    if collection.is_public:
        return redirect('home')

    if request.method == 'POST':
        form = AuthorizedUsersForm(request.POST, instance=collection)
        if form.is_valid():
            librarians = User.objects.filter(userprofile__user_type='librarian').values_list('id', flat=True)
            selected_patrons = form.cleaned_data['authorized_users'].values_list('id', flat=True)
            new_authorized_users = list(selected_patrons) + list(librarians)
            collection.authorized_users.set(new_authorized_users)
            return redirect('home')
    else:
        form = AuthorizedUsersForm(instance=collection)

    return render(request, 'home/add_authorized_users.html', {
        'form': form,
        'collection': collection,
    })