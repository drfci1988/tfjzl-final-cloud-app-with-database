from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.views import generic
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from .models import Course, Enrollment, Question, Choice, Submission
import logging

logger = logging.getLogger(__name__)

# ... (باقي الـ Views القديمة زي course_list, course_details, login_view, logout_view, registration)

def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    enrollment = Enrollment.objects.get(user=request.user, course=course)
    
    if request.method == 'POST':
        selected_choices = []
        for key, value in request.POST.items():
            if key.startswith('choice_'):
                choice_id = int(value)
                selected_choices.append(choice_id)
                
        submission = Submission.objects.create(enrollment=enrollment)
        for choice_id in selected_choices:
            choice = get_object_or_404(Choice, pk=choice_id)
            submission.choices.add(choice)
        submission.save()
        
        return redirect('onlinecourse:show_exam_result', course_id=course_id, submission_id=submission.id)
    
    return render(request, 'onlinecourse/course_details_bootstrap.html', {'course': course})

def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id)
    
    selected_choices = submission.choices.all()
    total_score = 0
    
    for question in course.question_set.all():
        if question.is_get_score(selected_choices.values_list('id', flat=True)):
            total_score += question.grade
            
    context = {
        'course': course,
        'submission': submission,
        'selected_choices': selected_choices,
        'total_score': total_score,
    }
    return render(request, 'onlinecourse/exam_result_bootstrap.html', context)
