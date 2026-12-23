
import json

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from openai import OpenAI

from .tools import hitung_karyawan


@login_required
def chat(request):
    if request.method == "GET":
        templates = {
            "HRD": "hrd/base.html",
            "MANAGER": "manager/base.html",
            "FINANCE": "finance/base.html",
        }

        base_template = templates.get(request.user.role)

        if not base_template:
            return JsonResponse(
                {"error": "Role tidak memiliki akses chatbot."},
                status=403,
            )

        return render(request, "chatbot/chat.html", {
            "base_template": base_template
        })

    if request.method != "POST":
        return JsonResponse({"error": "Metode tidak diizinkan."}, status=405)

    try:
        data = json.loads(request.body)
        question = data.get("message", "").strip()

        if not question:
            return JsonResponse(
                {"error": "Pertanyaan tidak boleh kosong."},
                status=400,
            )

        role = request.user.role

        client = OpenAI(
            api_key=settings.GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1",
        )

        tools = [
            {
                "type": "function",
                "function": {
                    "name": "hitung_karyawan",
                    "description": "Menghitung jumlah seluruh karyawan HRIS.",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": [],
                    },
                },
            }
        ]

        response = client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=[{"role": "user", "content": question}],
            tools=tools,
            tool_choice="auto",
            max_completion_tokens=300,
        )

        message = response.choices[0].message

        if message.tool_calls:
            tool_call = message.tool_calls[0]

            if tool_call.function.name == "hitung_karyawan":
                result = hitung_karyawan(role)

                if "error" in result:
                    return JsonResponse(result, status=403)

                messages = [
                    {"role": "user", "content": question},
                    message.model_dump(exclude_none=True),
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result),
                    },
                ]

                final_response = client.chat.completions.create(
                    model="qwen/qwen3.8-27b",
                    messages=messages,
                    max_completion_tokens=300,
                )

                answer = final_response.choices[0].message.content

                return JsonResponse({
                    "answer": answer or "Maaf, saya belum bisa menjawab."
                })

        return JsonResponse({
            "answer": message.content or "Maaf, saya belum bisa menjawab."
        })

    except Exception:
        return JsonResponse(
            {"error": "Terjadi kesalahan saat memproses pertanyaan."},
            status=500,
        )
