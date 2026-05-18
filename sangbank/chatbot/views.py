from django.http import JsonResponse
from django.conf import settings
from openai import OpenAI
import json

def chatbot_api(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    try:
        data = json.loads(request.body)
        user_message = data.get('message', '')
    except Exception:
        user_message = request.POST.get('message', '')

    user = request.user

    client = OpenAI(
        base_url=settings.NVIDIA_BASE_URL,
        api_key=settings.NVIDIA_API_KEY
    )

    # Build context-aware system prompt
    system_prompt = """
    You are BloodBot, the intelligent assistant for BloodConnect — a blood donation platform.
    You help donors understand their eligibility, answer questions about blood types and compatibility,
    guide users through the donation process, and provide information about campaigns and urgent requests.

    Blood compatibility reference:
    - O- is the universal donor (can donate to all groups)
    - AB+ is the universal recipient (can receive from all groups)
    - Donation intervals: 56 days for men, 84 days for women
    - Each donation is approximately 450ml (1 blood bag)
    - Donors must be 18-65 years old and weigh at least 50kg

    Always be warm, encouraging, and medically accurate. Never provide specific medical diagnoses.
    If someone describes a medical emergency, always direct them to call emergency services immediately.
    Respond in the same language the user writes in (French or English).
    """

    # Add user-specific context if authenticated
    if user.is_authenticated:
        try:
            donor = user.donor
            context_addition = f"""
            Current user context:
            - Name: {user.get_full_name()}
            - Blood group: {donor.blood_group}
            - Total donations: {donor.total_donations}
            - Eligible to donate: {'Yes' if donor.is_eligible else f'No, eligible from {donor.next_eligible_date}'}
            - City: {donor.city}
            """
            system_prompt += context_addition
        except:
            pass

    try:
        completion = client.chat.completions.create(
            model=settings.NVIDIA_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            temperature=0.7,
            top_p=0.9,
            max_tokens=1024,
            stream=False
        )

        return JsonResponse({
            'response': completion.choices[0].message.content
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
