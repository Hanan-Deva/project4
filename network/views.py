from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Post
import json
from .models import User
from django.shortcuts import render, get_object_or_404
from .models import Post, Follow, User
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Post

def profile(request, username):
    user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(author=user).order_by("-timestamp")

    followers_count = Follow.objects.filter(followed=user).count()
    following_count = Follow.objects.filter(follower=user).count()

    is_following = False
    if request.user.is_authenticated:
        is_following = Follow.objects.filter(follower=request.user, followed=user).exists()

    return render(request, "network/profile.html", {
        "profile_user": user,
        "posts": posts,
        "followers_count": followers_count,
        "following_count": following_count,
        "is_following": is_following
    })


def index(request):
    all_posts = Post.objects.all().order_by("-timestamp")
    paginator = Paginator(all_posts, 10)  # 10 بوستات بالصفحة

    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "network/index.html", {
        "page_obj": page_obj
    })


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "network/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "network/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "network/register.html")

@csrf_exempt
def new_post(request):
    if request.method == "POST":
        data = json.loads(request.body)
        content = data.get("content", "")
        if content.strip() == "":
            return JsonResponse({"error": "Post content cannot be empty."}, status=400)
        post = Post.objects.create(author=request.user, content=content)
        return JsonResponse({"message": "Post created successfully."}, status=201)
    else:
        return JsonResponse({"error": "POST request required."}, status=400)
    

def follow_toggle(request, username):
    if not request.user.is_authenticated:
        return redirect("login")

    user_to_follow = get_object_or_404(User, username=username)

    # لا تتابع نفسك
    if request.user == user_to_follow:
        return redirect("profile", username=username)

    existing = Follow.objects.filter(follower=request.user, followed=user_to_follow)

    if existing.exists():
        existing.delete()
    else:
        Follow.objects.create(follower=request.user, followed=user_to_follow)

    return redirect("profile", username=username)
   

@login_required
def following(request):
    # أول شي نجيب كل المستخدمين اللي أنا أتابعهم
    following_users = Follow.objects.filter(follower=request.user).values_list("followed", flat=True)

    # بعدين نجيب بوستاتهم فقط
    posts = Post.objects.filter(author__in=following_users).order_by("-timestamp")

    # pagination
    paginator = Paginator(posts, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "network/following.html", {
        "page_obj": page_obj
    })
@csrf_exempt
@login_required
def edit_post(request, post_id):
    if request.method == "PUT":
        try:
            post = Post.objects.get(pk=post_id)
        except Post.DoesNotExist:
            return JsonResponse({"error": "Post not found."}, status=404)

        if post.author != request.user:
            return JsonResponse({"error": "You are not allowed to edit this post."}, status=403)

        data = json.loads(request.body)
        new_content = data.get("content", "")
        post.content = new_content
        post.save()
        return JsonResponse({"message": "Post updated successfully."})
    
    return JsonResponse({"error": "PUT request required."}, status=400)



@login_required
def toggle_like(request, post_id):
    try:
        post = Post.objects.get(pk=post_id)
    except Post.DoesNotExist:
        return JsonResponse({"error": "Post not found."}, status=404)

    user = request.user
    if user in post.likes.all():
        post.likes.remove(user)
        liked = False
    else:
        post.likes.add(user)
        liked = True

    return JsonResponse({
        "liked": liked,
        "likes_count": post.likes.count()
    })
