from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.db import IntegrityError
from .models import Student

def home(request):
    students = Student.objects.all()
    return render(request, 'home.html', {'students': students})


def create_view(request):
    return render(request, 'create.html')

def create_student(request):
    if request.method == 'POST':
        s_id_str = request.POST.get('first')
        s_name = request.POST.get('last')
        s_dept = request.POST.get('country')

        if s_id_str and s_name and s_dept:
            try:
                s_id = int(s_id_str)
                Student.objects.create(
                    s_id=s_id,
                    s_name=s_name,
                    s_dept=s_dept
                )
                return redirect('/')  # redirect only if created
            except ValueError:
                # Handle invalid s_id
                pass
            except IntegrityError:
                # Handle duplicate s_id
                pass

    return render(request, 'create.html')

def update_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        s_id_str = request.POST.get('first')
        s_name = request.POST.get('last')
        s_dept = request.POST.get('country')

        if s_id_str and s_name and s_dept:
            try:
                s_id = int(s_id_str)
                student.s_id = s_id
                student.s_name = s_name
                student.s_dept = s_dept
                student.save()
                return redirect('/')
            except ValueError:
                pass
            except IntegrityError:
                pass

    return render(request, 'create.html', {'student': student})

def delete_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.delete()
        return redirect('/')
    return render(request, 'delete_confirm.html', {'student': student})
