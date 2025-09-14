from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .forms import RegisterForm
import cv2
import numpy as np
import os

smile_cascade = cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, 'haarcascade_smile.xml'))
face_cascade = cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, 'haarcascade_frontalface_default.xml'))
# body_cascade = cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, 'haarcascade_body.xml'))


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('menu')
        else:
            # Проверка, занят ли логин
            if User.objects.filter(username=request.POST.get('username')).exists():
                form.add_error('username', 'Этот логин уже занят.')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('menu')
        else:
            error = 'Неправильный логин или пароль.'
            return render(request, 'login.html', {'error': error})
    return render(request, 'login.html')

@login_required
def menu(request):
    return render(request, 'menu.html')

@login_required
def analyze_photo(request):
    if request.method == 'POST':
        analysis_type = request.POST.get('analysis_type')
        uploaded_file = request.FILES['photo']
        img_bytes = uploaded_file.read()

        np_arr = np.frombuffer(img_bytes, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        if analysis_type == 'faces':
            objects = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
        elif analysis_type == 'smiles':
            objects = smile_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
        # elif analysis_type == 'bodies':
        #     objects = body_cascade.detectMultiScale(gray, scaleFactor=1.05, minNeighbors=3, minSize=(30,30))
        else:
            objects = []

        count = len(objects)
        return render(request, 'result.html', {'count': count})

    return redirect('menu')