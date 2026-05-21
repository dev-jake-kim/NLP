# vllm API 사용 가이드

서버 주소: `http://168.188.125.29:8000`  
모델: `LGAI-EXAONE/EXAONE-Deep-32B`  
형식: OpenAI Chat Completions API 호환

---

## 빠른 시작

### curl

```bash
curl http://168.188.125.29:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "LGAI-EXAONE/EXAONE-Deep-32B",
    "messages": [{"role": "user", "content": "안녕하세요"}]
  }'
```

### Python (openai 패키지)

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://168.188.125.29:8000/v1",
    api_key="none",
)

response = client.chat.completions.create(
    model="LGAI-EXAONE/EXAONE-Deep-32B",
    messages=[
        {"role": "user", "content": "안녕하세요"},
    ],
)
print(response.choices[0].message.content)
```

### Python (requests)

```python
import requests

resp = requests.post(
    "http://168.188.125.29:8000/v1/chat/completions",
    json={
        "model": "LGAI-EXAONE/EXAONE-Deep-32B",
        "messages": [{"role": "user", "content": "안녕하세요"}],
    },
)
print(resp.json()["choices"][0]["message"]["content"])
```

---

## 엔드포인트

### `GET /v1/models` — 사용 가능한 모델 목록

```bash
curl http://168.188.125.29:8000/v1/models
```

```json
{
  "data": [
    {"id": "LGAI-EXAONE/EXAONE-Deep-32B", "object": "model"}
  ]
}
```

---

### `POST /v1/chat/completions` — 텍스트 생성

**요청 본문**

| 필드 | 타입 | 필수 | 설명 |
|------|------|------|------|
| `model` | string | ✓ | `"LGAI-EXAONE/EXAONE-Deep-32B"` |
| `messages` | array | ✓ | `[{"role": "user"/"assistant"/"system", "content": "..."}]` |
| `max_tokens` | int | | 최대 생성 토큰 수 (기본: 서버 설정, 최대 8192) |
| `temperature` | float | | 0.0 ~ 2.0, 낮을수록 결정적 (기본: 1.0) |
| `top_p` | float | | nucleus sampling (기본: 1.0) |
| `stream` | bool | | `true`로 설정 시 SSE 스트리밍 |
| `response_format` | object | | `{"type": "json_object"}` 로 설정 시 JSON 출력 강제 |

**예시 — 시스템 프롬프트 포함**

```python
response = client.chat.completions.create(
    model="LGAI-EXAONE/EXAONE-Deep-32B",
    messages=[
        {"role": "system", "content": "당신은 친절한 한국어 어시스턴트입니다."},
        {"role": "user", "content": "파이썬에서 리스트 정렬하는 방법은?"},
    ],
    max_tokens=1024,
    temperature=0.7,
)
```

**예시 — JSON 출력 강제**

```python
response = client.chat.completions.create(
    model="LGAI-EXAONE/EXAONE-Deep-32B",
    messages=[
        {"role": "user", "content": "사과의 특징을 JSON으로 알려줘. 키: name, color, taste"},
    ],
    response_format={"type": "json_object"},
    temperature=0.1,
)
import json
data = json.loads(response.choices[0].message.content)
```

**예시 — 스트리밍**

```python
stream = client.chat.completions.create(
    model="LGAI-EXAONE/EXAONE-Deep-32B",
    messages=[{"role": "user", "content": "긴 글을 써줘"}],
    stream=True,
)
for chunk in stream:
    delta = chunk.choices[0].delta.content
    if delta:
        print(delta, end="", flush=True)
```

**응답 형식**

```json
{
  "id": "chatcmpl-xxx",
  "object": "chat.completion",
  "model": "LGAI-EXAONE/EXAONE-Deep-32B",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "안녕하세요! 무엇을 도와드릴까요?"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 10,
    "completion_tokens": 15,
    "total_tokens": 25
  }
}
```

---

## 병렬 처리

vllm은 **continuous batching**을 내장하고 있어 여러 요청이 동시에 들어오면 GPU에서 자동으로 묶어 처리한다.  
클라이언트에서 동시 요청 수를 늘릴수록 GPU 활용률이 올라간다.

### ThreadPoolExecutor (권장)

```python
from concurrent.futures import ThreadPoolExecutor, as_completed
from openai import OpenAI

client = OpenAI(base_url="http://168.188.125.29:8000/v1", api_key="none")

prompts = ["질문1", "질문2", "질문3", ...]  # 처리할 항목 목록

def call(prompt):
    resp = client.chat.completions.create(
        model="LGAI-EXAONE/EXAONE-Deep-32B",
        messages=[{"role": "user", "content": prompt}],
    )
    return resp.choices[0].message.content

N_WORKERS = 8  # 동시 요청 수 — GPU 활용률 보며 조절
results = [None] * len(prompts)

with ThreadPoolExecutor(max_workers=N_WORKERS) as executor:
    futures = {executor.submit(call, p): i for i, p in enumerate(prompts)}
    for future in as_completed(futures):
        idx = futures[future]
        results[idx] = future.result()
```

### asyncio + httpx (비동기)

```python
import asyncio
import httpx

API = "http://168.188.125.29:8000/v1/chat/completions"
MODEL = "LGAI-EXAONE/EXAONE-Deep-32B"

async def call(client: httpx.AsyncClient, prompt: str) -> str:
    resp = await client.post(
        API,
        json={"model": MODEL, "messages": [{"role": "user", "content": prompt}]},
        timeout=300,
    )
    return resp.json()["choices"][0]["message"]["content"]

async def main(prompts: list[str], concurrency: int = 8):
    semaphore = asyncio.Semaphore(concurrency)
    async with httpx.AsyncClient() as client:
        async def limited(p):
            async with semaphore:
                return await call(client, p)
        return await asyncio.gather(*[limited(p) for p in prompts])

results = asyncio.run(main(["질문1", "질문2", "질문3"]))
```

### 동시 요청 수 가이드

| 요청 수 | 설명 |
|---------|------|
| 1 | 순차 처리 — GPU 활용률 낮음 |
| 4 ~ 8 | 일반적으로 최적 구간 |
| 16+ | 짧은 요청이 많을 때 유리; 긴 요청은 큐 지연 발생 가능 |

> 요청이 길거나 `max_tokens`가 클수록 배치 크기를 줄이는 것이 안정적이다.

---

## 서버 제한

| 항목 | 값 |
|------|-----|
| 최대 컨텍스트 길이 | 8,192 토큰 |
| GPU 메모리 | 97 GB (RTX PRO 6000 Blackwell) |
| 동시 요청 | 제한 없음 (vllm continuous batching) |

---

## 서버 상태 확인

```bash
# 모델 로드 확인
curl http://168.188.125.29:8000/v1/models

# 간단한 생성 테스트
curl http://168.188.125.29:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "LGAI-EXAONE/EXAONE-Deep-32B", "messages": [{"role": "user", "content": "hi"}], "max_tokens": 5}'
```
