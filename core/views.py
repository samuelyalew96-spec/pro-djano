from django.http import HttpResponse

def home(request):
    return HttpResponse("<h1>Selam Samuel! Professional Django Project is Live!</h1>")
