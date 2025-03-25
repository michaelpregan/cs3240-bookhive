from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView

from BookHive import settings
from .forms import ProfileSettingsForm, CollectionForm
from .models import UserProfile, Collection
from .forms import BookForm
from .models import Book
import boto3



# def home(request):
#     if request.user.is_authenticated:

#         if not hasattr(request.user, 'userprofile'):
#             return redirect('profile_settings')

#         if request.user.userprofile.user_type == "librarian":
#             return redirect('librarian_view')
#         elif request.user.userprofile.user_type == "patron":
#             return redirect('patron_view')

#     return render(request, "home/home.html")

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
    # return render(request, "home/patron_view.html")

    patron_location = request.user.userprofile.location
    books = Book.objects.filter(owner__userprofile__location=patron_location)
    return render(request, "home/patron_view.html", {"books": books})


# @login_required
# def librarian_view(request):
#     return render(request, "home/librarian_view.html")

@login_required
def librarian_view(request):
    if request.user.userprofile.user_type != "librarian":
        return redirect('home')

    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)     
            book.owner = request.user    
            form.save()
            return redirect('librarian_view')
    else:
        form = BookForm()

    books = Book.objects.filter(owner=request.user)

    return render(request, 'home/librarian_view.html', {
        'form': form,
        'books': books,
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
    
    return render(request, 'home/add_book.html', {'form': form})

@login_required
def book_detail(request, book_id):
    book = get_object_or_404(Book, pk=book_id) 
    print("Current user:", request.user)
    print("User type:", request.user.userprofile.user_type)
    print("Book owner:", book.owner)
       
    if request.user.userprofile.user_type == "patron" and book.owner != request.user:
        return redirect('patron_view')
    
    return render(request, 'home/book_detail.html', {'book': book})

class CollectionListView(ListView):
    model = Collection
    template_name = 'collections/collection_list.html'
    context_object_name = 'collections'

    def get_queryset(self):
        user = self.request.user
        # If the user is authenticated, show:
        # - Public collections
        # - Collections the user created
        # - Collections the user is authorized for.
        if user.is_authenticated:
            return Collection.objects.filter(
                Q(collection_type=Collection.CollectionType.PUBLIC) |
                Q(owner=user) |
                Q(authorized_users=user)
            ).distinct()
        # If not logged in, only public collections are shown.
        return Collection.objects.filter(collection_type=Collection.CollectionType.PUBLIC)

class CollectionDetailView(DetailView):
    model = Collection
    template_name = 'collections/collection_detail.html'
    context_object_name = 'collection'

class CollectionCreateView(CreateView):
    model = Collection
    form_class = CollectionForm
    template_name = 'collections/collection_form.html'
    success_url = reverse_lazy('collection-list')

    def form_valid(self, form):
        # Automatically set the current user as the owner.
        form.instance.owner = self.request.user
        return super().form_valid(form)