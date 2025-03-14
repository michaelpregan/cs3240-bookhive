from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import ProfileSettingsForm
from .models import UserProfile
from .forms import BookForm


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
    return render(request, "home/patron_view.html")


@login_required
def librarian_view(request):
    return render(request, "home/librarian_view.html")


@login_required
def profile_settings(request):
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = ProfileSettingsForm(request.POST, request.FILES, instance=user_profile)
        if form.is_valid():
            form.save()
            return redirect("home")

    else:
        form = ProfileSettingsForm(instance=user_profile)

    return render(request, "home/profile_settings.html", {"form": form})

@login_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('librarian_view')  
    else:
        form = BookForm()
    
    return render(request, 'home/add_book.html', {'form': form})
