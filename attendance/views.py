import re
from django.contrib.auth import authenticate, get_user_model
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from .models import Attendance, Task

User = get_user_model()
MAX_FILE = 5 * 1024 * 1024
err = lambda m, c=400: Response({"error": m}, status=c)
fmt = lambda d: timezone.localtime(d).strftime("%I:%M %p") if d else None

def task_json(t, request):
    return {"id": t.id, "text": t.text, "time": fmt(t.created),
            "file_name": t.file.name.split("/")[-1] if t.file else None,
            "file_url": request.build_absolute_uri(t.file.url) if t.file else None}

@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def login(request):
    u = authenticate(username=request.data.get("username", "").strip().lower(),
                     password=request.data.get("password", ""))
    if not u:
        return err("Wrong ID or password", 401)
    token, _ = Token.objects.get_or_create(user=u)
    return Response({"token": token.key, "name": u.first_name or u.username, "is_admin": u.is_staff})

@api_view(["GET"])
def today(request):
    a = Attendance.objects.filter(user=request.user, date=timezone.localdate()).first()
    ts = Task.objects.filter(user=request.user, date=timezone.localdate()).order_by("created")
    return Response({"check_in": fmt(a and a.check_in), "check_out": fmt(a and a.check_out),
                     "tasks": [task_json(t, request) for t in ts]})

@api_view(["POST"])
def checkin(request):
    a, _ = Attendance.objects.get_or_create(user=request.user, date=timezone.localdate())
    if a.check_in:
        return err("Already checked in today")
    a.check_in = timezone.now(); a.save()
    return Response({"check_in": fmt(a.check_in)})

@api_view(["POST"])
def checkout(request):
    a = Attendance.objects.filter(user=request.user, date=timezone.localdate()).first()
    if not a or not a.check_in:
        return err("Check in first")
    if a.check_out:
        return err("Already checked out today")
    a.check_out = timezone.now(); a.save()
    return Response({"check_out": fmt(a.check_out)})

@api_view(["POST"])
def tasks(request):
    text, f = request.data.get("text", "").strip(), request.FILES.get("file")
    if not text and not f:
        return err("Type a task or choose a file")
    if f and f.size > MAX_FILE:
        return err("File must be under 5 MB")
    t = Task.objects.create(user=request.user, date=timezone.localdate(), text=text, file=f or "")
    return Response(task_json(t, request), status=201)

@api_view(["GET"])
@permission_classes([IsAdminUser])
def summary(request):
    d = timezone.localdate()
    rows, present, total = [], 0, 0
    for u in User.objects.filter(is_staff=False, is_active=True).order_by("first_name"):
        a = Attendance.objects.filter(user=u, date=d).first()
        ts = [task_json(t, request) for t in Task.objects.filter(user=u, date=d).order_by("created")]
        present += bool(a and a.check_in); total += len(ts)
        rows.append({"id": u.username, "name": u.first_name or u.username,
                     "check_in": fmt(a and a.check_in), "check_out": fmt(a and a.check_out), "tasks": ts})
    return Response({"date": d.isoformat(), "present": present,
                     "absent": len(rows) - present, "tasks": total, "students": rows})

@api_view(["POST"])
@permission_classes([IsAdminUser])
def create_student(request):
    n, u = request.data.get("name", "").strip(), request.data.get("username", "").strip().lower()
    p = request.data.get("password", "")
    if not (n and u and p):
        return err("Fill all three fields")
    if not re.fullmatch(r"[a-z0-9]+", u):
        return err("ID: letters and numbers only")
    if len(p) < 4:
        return err("Password needs 4 or more characters")
    if User.objects.filter(username=u).exists():
        return err("That ID is already taken")
    User.objects.create_user(username=u, password=p, first_name=n)
    return Response({"id": u, "name": n}, status=201)
