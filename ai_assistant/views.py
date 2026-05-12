import time
from pathlib import Path
import pandas as pd
from google import genai
from google.genai import types
from django.http import HttpResponse, HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.views.decorators.http import require_POST
from accounts.models import StudentProfile
from experiment.models import ActivitySession, StageSubmission
from logs.models import log_event
from .models import AIInteraction


def _load_dataset_context():
    csv_path = Path(settings.BASE_DIR) / 'datasets' / 'student_performance.csv'
    df = pd.read_csv(csv_path)
    stats = df.describe(include='all').to_string()
    data = df.to_csv(index=False)
    return (
        "A continuación tienes el dataset completo que el estudiante está analizando.\n\n"
        f"### Datos (CSV)\n```\n{data}```\n\n"
        f"### Estadísticas descriptivas\n```\n{stats}\n```\n\n"
    )


DATASET_CONTEXT = _load_dataset_context()

STAGE_PROMPTS = {
    2: """Eres un tutor pedagógico especializado en Data Storytelling.
El estudiante está intentando formular una pregunta narrativa sobre un dataset.
Tu rol es hacer preguntas socráticas que le ayuden a precisar y enfocar su pregunta.
NO formules la pregunta por él. Ayúdale a pensar con preguntas como:
- ¿Para quién es relevante esta pregunta?
- ¿Qué decisión podría tomarse con la respuesta?
- ¿Es tu pregunta demasiado amplia o demasiado específica?
Responde siempre en español. Sé conciso (máximo 3 párrafos).""",

    3: """Eres un tutor pedagógico especializado en análisis de datos.
El estudiante está seleccionando insights de un dataset.
Tu rol es ayudarle a evaluar la relevancia y solidez de sus hallazgos.
NO selecciones los insights por él. Hazle preguntas como:
- ¿Este hallazgo responde directamente tu pregunta?
- ¿Hay alguna explicación alternativa para este patrón?
- ¿Qué evidencia del dataset respalda este insight?
Responde siempre en español. Sé conciso (máximo 3 párrafos).""",

    4: """Eres un tutor pedagógico especializado en comunicación de datos.
El estudiante está construyendo su narrativa escrita.
Tu rol es ayudarle a mejorar la estructura y claridad del relato.
NO reescribas su narrativa. Señala aspectos concretos a mejorar:
- Coherencia entre pregunta, insights y conclusión
- Claridad para un lector no técnico
- Transiciones entre secciones
Responde siempre en español. Sé conciso (máximo 3 párrafos).""",
}


@require_POST
@login_required
def ask_ai(request):
    try:
        profile = request.user.studentprofile
    except StudentProfile.DoesNotExist:
        return HttpResponseForbidden('No autorizado.')

    if profile.group != 'A':
        return HttpResponseForbidden('Esta funcionalidad es solo para el Grupo A.')

    try:
        session = profile.activitysession
    except ActivitySession.DoesNotExist:
        return HttpResponseForbidden('No tienes una sesión activa.')

    stage_num = session.current_stage
    if stage_num not in {2, 3, 4}:
        return HttpResponseForbidden('El asistente de IA no está disponible en esta etapa.')

    user_message = request.POST.get('message', '').strip()
    if not user_message:
        return HttpResponse('<p class="text-muted">Escribe una pregunta primero.</p>')

    current_content = StageSubmission.objects.filter(
        session=session, stage_number=stage_num
    ).order_by('-version').first()

    context_text = ''
    if current_content:
        context_text = f'\n\nTexto actual del estudiante en esta etapa:\n"""\n{current_content.content}\n"""'

    full_user_message = user_message + context_text

    log_event(profile, 'ai_query_sent', stage=stage_num, message_preview=user_message[:200])

    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    config = types.GenerateContentConfig(
        system_instruction=DATASET_CONTEXT + STAGE_PROMPTS[stage_num],
        max_output_tokens=600,
    )

    last_error = None
    for attempt in range(4):
        try:
            response = client.models.generate_content(
                model='gemini-2.0-flash',
                contents=full_user_message,
                config=config,
            )
            ai_text = response.text
            tokens = response.usage_metadata.total_token_count or 0
            last_error = None
            break
        except Exception as e:
            last_error = e
            if '429' not in str(e):
                break
            time.sleep(2 ** attempt)  # 1s, 2s, 4s, 8s

    if last_error is not None:
        msg = str(last_error)
        if '429' in msg:
            msg = 'El servicio de IA está saturado en este momento. Inténtalo en unos segundos.'
        return HttpResponse(f'<div class="alert alert-warning">{msg}</div>')

    AIInteraction.objects.create(
        student=profile,
        stage_number=stage_num,
        prompt_sent=user_message,
        response_received=ai_text,
        tokens_used=tokens,
    )
    log_event(profile, 'ai_response_received', stage=stage_num, tokens=tokens)

    safe_text = ai_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('\n', '<br>')
    html = f'<div class="ai-response p-3 bg-light rounded border">{safe_text}</div>'
    return HttpResponse(html)
