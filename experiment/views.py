import json
from pathlib import Path
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.conf import settings
from accounts.models import StudentProfile
from logs.models import log_event
from .models import ActivitySession, StageSubmission

STAGE_NAMES = {
    1: 'Exploración del dataset',
    2: 'Formulación de pregunta narrativa',
    3: 'Selección y justificación de insights',
    4: 'Construcción de la narrativa',
    5: 'Reflexión y cierre',
}

STAGE_DESCRIPTIONS = {
    1: 'Explora el dataset. Observa las variables disponibles, los rangos de valores y los patrones generales.',
    2: 'Formula una pregunta narrativa concreta que puedas responder con los datos. Escribe tu pregunta y justifícala.',
    3: 'Identifica y selecciona los insights más relevantes del dataset que respondan tu pregunta narrativa.',
    4: 'Construye tu narrativa escrita integrando la pregunta, los insights seleccionados y una conclusión clara.',
    5: 'Reflexiona sobre el proceso. ¿Qué aprendiste? ¿Qué fue lo más difícil? ¿Qué cambiarías?',
}

AI_STAGES = {2, 3, 4}


def get_or_create_session(profile):
    session, _ = ActivitySession.objects.get_or_create(student=profile)
    return session


@login_required
def activity_home(request):
    try:
        profile = request.user.studentprofile
    except StudentProfile.DoesNotExist:
        return redirect('login')

    if not hasattr(profile, 'presurvey'):
        return redirect('pre_survey')

    session = get_or_create_session(profile)

    if session.is_complete:
        if not hasattr(profile, 'postsurvey'):
            return redirect('post_survey')
        return redirect('thank_you')

    return redirect('stage', stage_num=session.current_stage)


@login_required
def stage_view(request, stage_num):
    try:
        profile = request.user.studentprofile
    except StudentProfile.DoesNotExist:
        return redirect('login')

    if not hasattr(profile, 'presurvey'):
        return redirect('pre_survey')

    session = get_or_create_session(profile)

    if session.is_complete:
        return redirect('post_survey')

    if stage_num != session.current_stage:
        return redirect('stage', stage_num=session.current_stage)

    existing = StageSubmission.objects.filter(
        session=session, stage_number=stage_num
    ).order_by('-version').first()

    if request.method == 'GET' and not existing:
        log_event(profile, 'stage_started', stage=stage_num)

    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        time_spent = request.POST.get('time_spent', '0')
        try:
            time_spent = int(time_spent)
        except ValueError:
            time_spent = 0

        if content:
            version = (existing.version + 1) if existing else 1
            event = 'stage_edited' if existing else 'stage_submitted'
            StageSubmission.objects.create(
                session=session,
                stage_number=stage_num,
                content=content,
                time_spent_seconds=time_spent,
                version=version,
            )
            log_event(profile, event, stage=stage_num, version=version)

            if stage_num == 5:
                session.current_stage = 5
                session.is_complete = True
                session.completed_at = timezone.now()
                session.save()
                log_event(profile, 'session_completed')
                return redirect('post_survey')
            else:
                session.current_stage = stage_num + 1
                session.save()
                return redirect('stage', stage_num=stage_num + 1)

    latest_submissions = {}
    for s in range(1, stage_num):
        sub = StageSubmission.objects.filter(
            session=session, stage_number=s
        ).order_by('-version').first()
        if sub:
            latest_submissions[s] = sub

    show_ai = profile.group == 'A' and stage_num in AI_STAGES

    context = {
        'stage_num': stage_num,
        'stage_name': STAGE_NAMES[stage_num],
        'stage_description': STAGE_DESCRIPTIONS[stage_num],
        'existing_content': existing.content if existing else '',
        'show_ai': show_ai,
        'latest_submissions': latest_submissions,
        'total_stages': 5,
        'profile': profile,
    }
    return render(request, 'experiment/stage.html', context)


@login_required
def activity_complete(request):
    return redirect('post_survey')


@login_required
def thank_you(request):
    try:
        profile = request.user.studentprofile
    except StudentProfile.DoesNotExist:
        return redirect('login')
    return render(request, 'experiment/thank_you.html', {'profile': profile})


@login_required
def dataset_view(request):
    try:
        profile = request.user.studentprofile
    except StudentProfile.DoesNotExist:
        return redirect('login')

    import pandas as pd
    dataset_path = Path(settings.BASE_DIR) / 'datasets' / 'student_performance.csv'

    df = None
    stats = {}
    columns = []
    rows = []
    page_data = []
    total_rows = 0
    error = None

    if dataset_path.exists():
        try:
            df = pd.read_csv(dataset_path)
            columns = list(df.columns)
            total_rows = len(df)

            sort_by = request.GET.get('sort_by', '')
            sort_order = request.GET.get('sort_order', 'asc')
            if sort_by and sort_by in columns:
                ascending = sort_order != 'desc'
                df = df.sort_values(by=sort_by, ascending=ascending)

            page = int(request.GET.get('page', 1))
            per_page = 25
            start = (page - 1) * per_page
            end = start + per_page
            page_data = df.iloc[start:end].values.tolist()
            total_pages = (total_rows + per_page - 1) // per_page

            for col in columns:
                col_stats = {'type': str(df[col].dtype)}
                if df[col].dtype in ['int64', 'float64']:
                    col_stats['mean'] = round(df[col].mean(), 2)
                    col_stats['min'] = df[col].min()
                    col_stats['max'] = df[col].max()
                else:
                    col_stats['unique'] = df[col].nunique()
                    col_stats['mode'] = df[col].mode()[0] if not df[col].mode().empty else '-'
                stats[col] = col_stats

            log_event(profile, 'dataset_viewed', stage=1)
        except Exception as e:
            error = str(e)
            total_pages = 1
            page = 1
    else:
        error = 'El archivo del dataset no está disponible aún.'
        total_pages = 1
        page = 1

    context = {
        'columns': columns,
        'page_data': page_data,
        'stats': stats,
        'page': page,
        'total_pages': total_pages,
        'total_rows': total_rows,
        'sort_by': request.GET.get('sort_by', ''),
        'sort_order': request.GET.get('sort_order', 'asc'),
        'error': error,
        'profile': profile,
    }
    return render(request, 'experiment/dataset.html', context)
