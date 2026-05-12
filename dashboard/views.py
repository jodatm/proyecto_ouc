import json
from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Avg, Count, Q
from accounts.models import StudentProfile
from experiment.models import ActivitySession, StageSubmission
from ai_assistant.models import AIInteraction
from evaluation.models import RubricEvaluation
from logs.models import InteractionLog
from surveys.models import PreSurvey, PostSurvey


@staff_member_required
def dashboard_view(request):
    total_students = StudentProfile.objects.count()
    count_a = StudentProfile.objects.filter(group='A').count()
    count_b = StudentProfile.objects.filter(group='B').count()

    completed_sessions = ActivitySession.objects.filter(is_complete=True)
    completed_count = completed_sessions.count()

    def avg_completion_seconds(group):
        sessions = completed_sessions.filter(student__group=group).exclude(completed_at=None)
        times = []
        for s in sessions:
            delta = (s.completed_at - s.started_at).total_seconds()
            times.append(delta)
        return round(sum(times) / len(times) / 60, 1) if times else 0

    avg_time_a = avg_completion_seconds('A')
    avg_time_b = avg_completion_seconds('B')

    def rubric_avg(group):
        evals = RubricEvaluation.objects.filter(student__group=group)
        agg = evals.aggregate(
            avg_total=Avg('total_score'),
            avg_clarity=Avg('clarity'),
            avg_insight=Avg('insight_quality'),
            avg_coherence=Avg('narrative_coherence'),
            avg_transparency=Avg('transparency'),
            avg_hypotheses=Avg('alternative_hypotheses'),
        )
        return {k: round(v, 2) if v else 0 for k, v in agg.items()}

    scores_a = rubric_avg('A')
    scores_b = rubric_avg('B')

    score_dist_a = list(
        RubricEvaluation.objects.filter(student__group='A')
        .values_list('total_score', flat=True)
    )
    score_dist_b = list(
        RubricEvaluation.objects.filter(student__group='B')
        .values_list('total_score', flat=True)
    )

    def confidence_delta(group):
        data = []
        for post in PostSurvey.objects.filter(student__group=group).select_related('student'):
            try:
                pre = post.student.presurvey
                data.append(post.confidence_after - pre.confidence_before)
            except PreSurvey.DoesNotExist:
                pass
        return round(sum(data) / len(data), 2) if data else 0

    conf_delta_a = confidence_delta('A')
    conf_delta_b = confidence_delta('B')

    ai_queries_by_stage = {}
    for stage in [2, 3, 4]:
        count = AIInteraction.objects.filter(stage_number=stage).count()
        student_count = AIInteraction.objects.filter(stage_number=stage).values('student').distinct().count()
        ai_queries_by_stage[stage] = {
            'total': count,
            'avg_per_student': round(count / student_count, 1) if student_count else 0,
        }

    most_queried_stage = max(ai_queries_by_stage, key=lambda s: ai_queries_by_stage[s]['total'], default=2)

    corr_data = []
    for profile in StudentProfile.objects.filter(group='A'):
        query_count = AIInteraction.objects.filter(student=profile).count()
        eval_obj = RubricEvaluation.objects.filter(student=profile).first()
        if eval_obj:
            corr_data.append({'queries': query_count, 'score': eval_obj.total_score})

    def avg_versions(group):
        vals = []
        for profile in StudentProfile.objects.filter(group=group):
            try:
                session = profile.activitysession
                max_v = StageSubmission.objects.filter(session=session, stage_number=4).aggregate(
                    mv=Avg('version')
                )['mv']
                if max_v:
                    vals.append(max_v)
            except ActivitySession.DoesNotExist:
                pass
        return round(sum(vals) / len(vals), 1) if vals else 0

    avg_versions_a = avg_versions('A')
    avg_versions_b = avg_versions('B')

    def avg_time_by_stage(group):
        result = {}
        for stage in range(1, 6):
            subs = StageSubmission.objects.filter(
                session__student__group=group,
                stage_number=stage,
                version=1,
            ).aggregate(avg=Avg('time_spent_seconds'))
            result[stage] = round((subs['avg'] or 0) / 60, 1)
        return result

    time_by_stage_a = avg_time_by_stage('A')
    time_by_stage_b = avg_time_by_stage('B')

    heavy_editors = []
    for profile in StudentProfile.objects.all():
        try:
            session = profile.activitysession
            max_version = StageSubmission.objects.filter(session=session).aggregate(
                mv=Count('id')
            )['mv'] or 0
            versions = StageSubmission.objects.filter(session=session, stage_number=4)
            if versions.exists() and versions.order_by('-version').first().version > 3:
                heavy_editors.append(profile)
        except ActivitySession.DoesNotExist:
            pass

    ai_interactions_by_student = []
    for profile in StudentProfile.objects.filter(group='A'):
        interactions = AIInteraction.objects.filter(student=profile).order_by('timestamp')
        ai_interactions_by_student.append({
            'profile': profile,
            'interactions': interactions,
            'count': interactions.count(),
        })

    context = {
        'total_students': total_students,
        'count_a': count_a,
        'count_b': count_b,
        'completed_count': completed_count,
        'avg_time_a': avg_time_a,
        'avg_time_b': avg_time_b,
        'scores_a': scores_a,
        'scores_b': scores_b,
        'score_dist_a': json.dumps(score_dist_a),
        'score_dist_b': json.dumps(score_dist_b),
        'conf_delta_a': conf_delta_a,
        'conf_delta_b': conf_delta_b,
        'ai_queries_by_stage': ai_queries_by_stage,
        'most_queried_stage': most_queried_stage,
        'corr_data': json.dumps(corr_data),
        'avg_versions_a': avg_versions_a,
        'avg_versions_b': avg_versions_b,
        'time_by_stage_a': json.dumps(time_by_stage_a),
        'time_by_stage_b': json.dumps(time_by_stage_b),
        'heavy_editors': heavy_editors,
        'ai_interactions_by_student': ai_interactions_by_student,
    }
    return render(request, 'dashboard/dashboard.html', context)
