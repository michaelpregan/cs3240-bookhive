from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from BookHive import settings
from .forms import ProfileSettingsForm
from .models import UserProfile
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
        return redirect('patron_view')
    return render(request, "home/home.html")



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
            if profile.profile_picture:
                uploaded_file = request.FILES["profile_picture"]
                content_type = uploaded_file.content_type

                s3 = boto3.client(
                    's3',
                    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                    region_name=settings.AWS_S3_REGION_NAME
                )

                file_name = f"{profile.user.id}/{profile.profile_picture.name}"
                file_content = uploaded_file.read()

                s3.put_object(
                    Bucket=settings.AWS_STORAGE_BUCKET_NAME,
                    Key=file_name,
                    Body=file_content,
                    ContentType=content_type
                )

                profile.profile_picture.name = file_name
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