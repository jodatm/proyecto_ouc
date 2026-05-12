from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from accounts.models import StudentProfile
from experiment.models import StageSubmission, ActivitySession
from .models import RubricEvaluation


@staff_member_required
def evaluation_list(request):
    profiles = StudentProfile.objects.select_related('user').prefetch_related('evaluations')
    sessions = {
        s.student_id: s
        for s in ActivitySession.objects.filter(is_complete=True)
    }
    evaluated_ids = set(
        RubricEvaluation.objects.values_list('student_id', flat=True)
    )

    students_data = []
    for profile in profiles:
        session = sessions.get(profile.id)
        students_data.append({
            'profile': profile,
            'session': session,
            'is_complete': session is not None,
            'is_evaluated': profile.id in evaluated_ids,
        })

    return render(request, 'evaluation/list.html', {'students_data': students_data})


@staff_member_required
def evaluate_student(request, student_id):
    profile = get_object_or_404(StudentProfile, id=student_id)
    existing_eval = RubricEvaluation.objects.filter(student=profile).first()

    submissions = {}
    for stage in [2, 3, 4]:
        try:
            session = profile.activitysession
            sub = StageSubmission.objects.filter(
                session=session, stage_number=stage
            ).order_by('-version').first()
            submissions[stage] = sub
        except ActivitySession.DoesNotExist:
            submissions[stage] = None

    if request.method == 'POST':
        try:
            dims = ['clarity', 'insight_quality', 'narrative_coherence', 'transparency', 'alternative_hypotheses']
            kwargs = {d: int(request.POST[d]) for d in dims}
            for v in kwargs.values():
                if not (1 <= v <= 4):
                    raise ValueError('Valor fuera de rango')

            if existing_eval:
                for k, v in kwargs.items():
                    setattr(existing_eval, k, v)
                existing_eval.comments = request.POST.get('comments', '')
                existing_eval.save()
                messages.success(request, 'Evaluación actualizada.')
            else:
                RubricEvaluation.objects.create(
                    student=profile,
                    evaluator=request.user,
                    comments=request.POST.get('comments', ''),
                    **kwargs,
                )
                messages.success(request, 'Evaluación guardada.')
            return redirect('evaluation_list')
        except (KeyError, ValueError):
            messages.error(request, 'Por favor completa todos los campos con valores del 1 al 4.')

    return render(request, 'evaluation/evaluate.html', {
        'profile': profile,
        'submissions': submissions,
        'existing_eval': existing_eval,
    })
