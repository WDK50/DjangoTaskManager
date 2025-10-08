from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.urls import reverse

from rest_framework import status, viewsets
from rest_framework.views import APIView, exception_handler as drf_exception_handler
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

from .forms import LoginForm, RegisterForm, TodoForm
from .models import Todo
from .serializers import TodoSerializer

def tester(request):
    return render(request, 'tasks/api_test.html')

@login_required
def update_task(request, id):
    todo = get_object_or_404(Todo, pk=id, user=request.user)

    if request.method == "POST":
        todo.title = request.POST.get('title')
        todo.details = request.POST.get('details')
        todo.completed = 'completed' in request.POST
        todo.save()
        return HttpResponseRedirect(reverse('tasker'))

    return render(request, 'tasks/edit.html', {'todo': todo})


@login_required
def tasker(request):
    item_list = Todo.objects.filter(user=request.user).order_by("-date")

    if request.method == "POST":
        form = TodoForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            return redirect('/tasks')
    else:
        form = TodoForm()

    page = {
        "forms": form,
        "list": item_list,
        "title": "TODO LIST",
    }

    return render(request, 'tasks/tasks.html', page)


@api_view(['GET', 'POST', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
@authentication_classes([JWTAuthentication])
def task_api(request, id=None):
    user = request.user

    if request.method == 'GET':
        if id is None:
            qs = Todo.objects.filter(user=user).order_by('-date')
            serializer = TodoSerializer(qs, many=True)
            return Response(serializer.data)
        else:
            todo = get_object_or_404(Todo, pk=id, user=user)
            serializer = TodoSerializer(todo)
            return Response(serializer.data)

    if request.method == 'POST':
        serializer = TodoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'PUT' and id is not None:
        todo = get_object_or_404(Todo, pk=id, user=user)
        serializer = TodoSerializer(todo, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE' and id is not None:
        todo = get_object_or_404(Todo, pk=id, user=user)
        todo.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)


def remove(request, item_id):
    item = Todo.objects.get(id=item_id)
    item.delete()
    messages.info(request, "item removed !!!")
    return redirect('tasker')


def custom_exception_handler(exc, context):
    if isinstance(exc, (TokenError, InvalidToken)):
        return Response({'detail': 'Failed!!'}, status=status.HTTP_401_UNAUTHORIZED)
    return drf_exception_handler(exc, context)


def index(request):
    return HttpResponse("Hello, world. You'have created a django app.")


def test(request):
    return render(request, 'tasks/test.html')


@login_required #For Frontend Use
def home(request):
    return render(request, 'tasks/home.html')


from django.contrib.auth.hashers import make_password

def sign_up(request):
    if request.method == 'GET':
        form = RegisterForm()
        return render(request, 'tasks/register.html', {'form': form})

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.username = user.username.lower()
            user.password = make_password(user.password)  # hash the password
            user.save()
            return redirect('login')
        else:
            return render(request, 'tasks/register.html', {'form': form})


def sign_in(request):
    if request.method == 'GET':
        form = LoginForm()
        return render(request, 'tasks/login.html', {'form': form})

    elif request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            print(username, password)
            user = authenticate(request, username=username, password=password)
            print("Authenticated user:", user)

            if user:
                login(request, user)

                return redirect('home')

        messages.error(request, 'Invalid username or password')
        return render(request, 'tasks/login.html', {'form': form})


def sign_out(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('login')


class TodoViewSet(viewsets.ModelViewSet):
    queryset = Todo.objects.all()
    serializer_class = TodoSerializer


class Home(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        content = {'message': 'Hello, World!'}
        return Response(content)