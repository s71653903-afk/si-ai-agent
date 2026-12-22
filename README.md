# SI — مساعد ذكاء اصطناعي متعدد النماذج

تطبيق محادثة ذاتي الاستضافة بواجهة عربية، وسجل محادثات محلي، واختيار بين OpenAI وClaude وGitHub Models. لا توجد ادعاءات بأن النماذج خالية من الأخطاء؛ يعرض التطبيق المزوّد المستخدم ويشجّع على التحقق من المعلومات المهمة.

## البدء

يتطلب Python 3.10+ ولا يحتاج إلى حزم خارجية.

```bash
git clone https://github.com/s71653903-afk/si-ai-agent.git
cd si-ai-agent
cp .env.example .env
```

أضف مفتاحًا واحدًا أو أكثر إلى `.env`:

```dotenv
OPENAI_API_KEY=...
ANTHROPIC_API_KEY=...
GITHUB_TOKEN=...
```

ثم شغّل الخادم وافتح `http://127.0.0.1:8080`:

```bash
python3 server.py
```

يمكن تشغيل مزوّد واحد أو أكثر. يتطلب وضع **دمج عدة نماذج** مفتاحين مهيّأين على الأقل؛ يرسل الطلب إلى النماذج المحددة ثم يطلب من أحدها تركيب إجابة مشتركة، لذلك قد يستغرق وقتًا أطول وتُحتسب تكلفة كل استدعاء لدى مزوّده. يوجّه الوضع التلقائي الطلبات البرمجية والتحليلية باستخدام قواعد بسيطة قابلة للتوقع، وليس تصنيفًا مضمونًا.

## الإعدادات

| المتغير | الاستخدام |
|---|---|
| `OPENAI_API_KEY` | مفتاح OpenAI |
| `ANTHROPIC_API_KEY` | مفتاح Anthropic |
| `GITHUB_TOKEN` أو `GH_TOKEN` | مفتاح GitHub Models وGitHub CLI |
| `OPENAI_MODEL` | معرّف نموذج OpenAI |
| `ANTHROPIC_MODEL` | معرّف نموذج Claude |
| `GITHUB_MODEL` | معرّف نموذج GitHub Models |
| `DEFAULT_PROVIDER` | المزوّد الافتراضي |
| `PROVIDER_TIMEOUT_SECONDS` | مهلة طلب المزوّد (افتراضيًا 45 ثانية) |
| `SI_DATABASE_PATH` | مسار قاعدة SQLite (افتراضيًا `si_agent.db`) |
| `HOST` و`PORT` | عنوان ومنفذ خادم الويب |

تُقرأ متغيرات النظام أولًا، ثم تُستخدم قيم `.env` فقط للمتغيرات غير المضبوطة. لا ترفع `.env` أو مفاتيح API إلى Git. يعمل الخادم افتراضيًا على loopback فقط (`127.0.0.1`)؛ لا تعرضه على شبكة عامة دون إضافة مصادقة وHTTPS أمامه.

## الميزات

- محادثات متعددة محفوظة محليًا في SQLite، مع استعادة السجل وحذف المحادثات وتصدير النص.
- اختيار يدوي للمزوّد، توجيه تلقائي، أو دمج متوازٍ متعدد النماذج.
- أزرار قراءة لحالة Git وGitHub Issues وPull Requests وعمليات workflow باستخدام `gh`.
- واجهة عربية RTL متجاوبة؛ محتوى المحادثة يعرض كنص عادي ولا ينفذ HTML مرسلًا من النموذج.
- لا تُرسل مفاتيح API إلى المتصفح.

أدوات GitHub تحتاج تثبيت `gh` وتسجيل الدخول إليه. الأزرار الحالية للقراءة فقط. يقتصر السجل على قاعدة محلية غير مشفرة؛ لا تحفظ فيه معلومات حساسة.

## الاختبار

```bash
python3 -m unittest discover -s tests -v
```
from openai import OpenAI

client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://api.shannon-ai.com/v1"
)

for model in client.models.list():
    print(model.id)
    {
  "error": {
    "type": "invalid_request_error",
    "message": "unknown model: gpt-4o"
  }
}
{
  "type": "error",
  "error": {
    "type": "invalid_request_error",
    "message": "unknown model: gpt-4o"
  }
shannon-1.6-lite
shannon-1.6-pro
shannon-2-lite
shannon-2-pro
shannon-3
shannon-3-pro
shannon-3.1
shannon-3.1-pro
shannon-3.5
shannon-coder-1
DeepSeek-V4.1-Flash-1214-uncensored-3BIT-REAP
Hy4-Flash-uncensored-W4A4
MiniMax-M3.1-Flash-uncensored-W4A4
Nemotron-3.5-Super-uncensored-W4A4
Qwen4-35B-A3B-uncensored-FP8
Inkling-2-Mini-uncensored-FP8
GLM-5.3-Flash-uncensored-W4A4
Mistral-Large-4-uncensored-3BIT-REAP
Ergo-1.0-uncensored-3BIT-REAP
DeepSeek-V4.1-Flash-1017-uncensored-W4A4
Inkling-2-Small-uncensored-W4A4
Qwen3.8-27B-uncensored-FP8
GLM-5.3-uncensored-W4A4
Muse-Glimmer-1.5-uncensored-FP8
ERNIE-5.5-Flash-Preview-uncensored-W4A4
Nemotron3Ultra-uncensored-3BIT-REAP
Qwen3.8-Flash-uncensored-W4A4
MiMo-V2.6-Flash-uncensored-W4A4
DeepSeek-V4.1-Flash-uncensored-3BIT-REAP
Mistral-5-Flash-uncensored-W4A4
Hy4-uncensored-3BIT-REAP
GLM-5.2-uncensored-3BIT-REAP
MiMo-V2.6-Pro-uncensored-W4A4
INTELLECT-4-uncensored-W4A4
Nemotron-3.5-Lightning-uncensored-FP8
Kimi-K3-uncensored-3BIT-REAP
inkling-uncensored-W4A16-AUTOROUND-REAP
DeepSeek-V4-Flash-0731-uncensored-W4A16-AUTOROUND-REAP
Beam-1.0-uncensored-W4A4
Nemotron-3-Super-uncensored-W4A16-AUTOROUND-REAP
MiniMax-M3-uncensored-3BIT-REAP
DeepSeek-V3.2-uncensored-3BIT-REAP
Step-5-Preview-uncensored-W4A4
gpt-oss-20b-uncensored-FP8
Ling-3.1-Flash-uncensored-W4A4
DeepSeek-V4-Pro-0813-uncensored-3BIT-REAP
Qwen3.8-2.4T-uncensored-W4A4
Muse-Spark-Open-uncensored-W4A4
Kimi-K2.7-Code-uncensored-3BIT-REAP
Hunyuan-4-Preview-uncensored-W4A4
Laguna-S-2.1-uncensored-W4A16-AUTOROUND-REAP
GLM-5.1-uncensored-3BIT-REAP
gpt-oss-120b-uncensored-W4A16-AUTOROUND-REAP
Kimi-K2.5-uncensored-3BIT-REAP
Qwen3.5-397B-uncensored-W4A4
Nex-N2.5-Pro-uncensored-W4A4
Motif-3-uncensored-W4A4
DeepSeek-R1-0528-uncensored-3BIT-REAP
Step-3.7-Flash-uncensored-W4A4
Hy3-uncensored-W4A4
Command-A-Plus-uncensored-W4A4
MiMo-V2.5-uncensored-W4A4
GLM-4.7-uncensored-W4A4
Kimi-K2.6-uncensored-W4A16-AUTOROUND-REAP
LongCat-2.0-uncensored-W4A4
MiMo-V2.5-Pro-uncensored-W4A4
Kimi-K3.1-Pro-uncensored-NVFP4
GLM-5.3-uncensored-FP8
DeepSeek-V4.1-Flash-1214-uncensored-FP8
Kimi-K3-uncensored-NVFP4
MiMo-V2.6-Pro-uncensored-NVFP4
Qwen3.8-2.4T-uncensored-NVFP4{
  "object": "list",
  "data": [
    {
      "id": "shannon-3",
      "object": "model",
      "created": 1700000000,
      "owned_by": "shannon-ai",
      "display_name": "Shannon 3",
      "context_window": 196608,
      "max_output_tokens": 65536,
      "pricing": {
        "input_per_million_usd": 2.51,
        "output_per_million_usd": 2.51,
        "currency": "USD"
      },
      "capabilities": {
        "tools": true,
        "vision": true,
        "reasoning": true,
        "reasoning_effort": false,
        "streaming": true,
        "json_schema": true
      },
      "endpoints": [
        "/v1/chat/completions",
        "/v1/messages",
        "/v1/responses"
      ]
    },
    {
      "id": "MiniMax-M3-uncensored-3BIT-REAP",
      "object": "model",
      "created": 1700000000,
      "owned_by": "shannon-ai",
      "display_name": "MiniMax-M3 Uncensored · 3BIT-REAP",
      "context_window": 225280,
      "max_output_tokens": 225280,
      "pricing": {
        "input_per_million_usd": 0.62,
        "cached_input_per_million_usd": 0.155,
        "output_per_million_usd": 2.57,
        "currency": "USD"
      },
      "tokenizer": "original",
      "capabilities": {
        "tools": true,
        "vision": true,
        "reasoning": true,
        "reasoning_effort": true,
        "streaming": true,
        "response_format": true,
        "json_schema": true,
        "prompt_caching": true
      },
      "endpoints": [
        "/v1/chat/completions",
        "/v1/messages",
        "/v1/responses",
        "/v1/messages/count_tokens",
        "/v1/tokenize"
      ]
    }
  ]
}
LongCat-2.0-uncensored-NVFP4
