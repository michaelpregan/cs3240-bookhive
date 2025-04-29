"""
References
* https://medium.com/@nasim.fatima015/implementing-request-and-response-logging-middleware-in-django-d08a4dbf4dfb
"""
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.urls import reverse

class BlockAdminAccessMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if (request.user.is_authenticated and request.user.is_superuser
                and not request.path.startswith(reverse('admin:index'))):
            logout(request)
            return redirect('/')

        return self.get_response(request)