from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.models import StudentProfile
from logs.models import log_event
from .models import PreSurvey, PostSurvey


@login_required
def pre_survey_view(request):
    try:
        profile = request.user.studentprofile
    except StudentProfile.DoesNotExist:
        return redirect('login')

    if hasattr(profile, 'presurvey'):
        return redirect('activity_home')

    if request.method == 'POST':
        try:
            PreSurvey.objects.create(
                student=profile,
                data_experience=int(request.POST['data_experience']),
                ai_experience=int(request.POST['ai_experience']),
                confidence_before=int(request.POST['confidence_before']),
            )
            log_event(profile, 'survey_pre_completed')
            return redirect('activity_home')
        except (KeyError, ValueError):
            messages.error(request, 'Por favor completa todos los campos.')

    return render(request, 'surveys/pre_survey.html')


@login_required
def post_survey_view(request):
    try:
        profile = request.user.studentprofile
    except StudentProfile.DoesNotExist:
        return redirect('login')

    if hasattr(profile, 'postsurvey'):
        return redirect('thank_you')

    try:
        session = profile.activitysession
        if not session.is_complete:
            return redirect('activity_home')
    except Exception:
        return redirect('activity_home')

    if request.method == 'POST':
        try:
            is_group_a = profile.group == 'A'
            PostSurvey.objects.create(
                student=profile,
                confidence_after=int(request.POST['confidence_after']),
                difficulty_stage_1=int(request.POST['difficulty_stage_1']),
                difficulty_stage_2=int(request.POST['difficulty_stage_2']),
                difficulty_stage_3=int(request.POST['difficulty_stage_3']),
                difficulty_stage_4=int(request.POST['difficulty_stage_4']),
                difficulty_stage_5=int(request.POST['difficulty_stage_5']),
                ai_usefulness_stage_2=int(request.POST['ai_usefulness_stage_2']) if is_group_a else None,
                ai_usefulness_stage_3=int(request.POST['ai_usefulness_stage_3']) if is_group_a else None,
                ai_usefulness_stage_4=int(request.POST['ai_usefulness_stage_4']) if is_group_a else None,
                ai_limited_thinking=int(request.POST['ai_limited_thinking']) if is_group_a else None,
                open_difficult=request.POST.get('open_difficult', ''),
                open_would_change=request.POST.get('open_would_change', ''),
            )
            log_event(profile, 'survey_post_completed')
            return redirect('thank_you')
        except (KeyError, ValueError):
            messages.error(request, 'Por favor completa todos los campos.')

    return render(request, 'surveys/post_survey.html', {'profile': profile})
