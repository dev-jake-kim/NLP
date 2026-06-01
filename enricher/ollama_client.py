import json
import queue
import threading
import time

import requests

_NETWORK_ERRORS = (
    requests.exceptions.Timeout,
    requests.exceptions.ConnectionError,
    requests.exceptions.ReadTimeout,
)
_HEALTH_CHECK_INTERVAL = 30   # 죽은 서버 재확인 주기 (초)
_SLOT_DRAIN_TIMEOUT   = 10   # pool.get() 대기 한계 (초)


class VllmClient:
    """vllm OpenAI 호환 API 클라이언트."""

    def __init__(
        self,
        base_url: str = "http://localhost:8000",
        model: str = "LGAI-EXAONE/EXAONE-Deep-32B",
        timeout: int = 300,
        num_workers: int = 16,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout
        self.total_workers = num_workers

    def is_available(self) -> bool:
        try:
            resp = requests.get(f"{self.base_url}/v1/models", timeout=5)
            return resp.status_code == 200
        except Exception:
            return False

    def generate_json(self, prompt: str) -> dict:
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"},
            "max_tokens": 2048,
            "temperature": 0.1,
            "chat_template_kwargs": {"enable_thinking": False},
        }
        last_exc: Exception = RuntimeError("unreachable")
        for _ in range(3):
            resp = requests.post(
                f"{self.base_url}/v1/chat/completions",
                json=payload,
                timeout=self.timeout,
            )
            resp.raise_for_status()
            raw = resp.json()["choices"][0]["message"]["content"]
            if raw is None:
                last_exc = ValueError("LLM returned null content (thinking mode leak)")
                continue
            try:
                return json.loads(raw)
            except json.JSONDecodeError as e:
                last_exc = e
        raise last_exc


class OllamaClient:
    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "exaone-deep:32b",
        timeout: int = 600,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    @property
    def total_workers(self) -> int:
        return 1

    def is_available(self) -> bool:
        try:
            resp = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return resp.status_code == 200
        except Exception:
            return False

    def generate_json(self, prompt: str) -> dict:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "format": "json",
            "stream": False,
        }
        last_exc: Exception = RuntimeError("unreachable")
        for _ in range(3):
            resp = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout,
            )
            resp.raise_for_status()
            raw = resp.json()["response"]
            try:
                return json.loads(raw)
            except json.JSONDecodeError as e:
                last_exc = e
        raise last_exc


class OllamaPool:
    """여러 Ollama 서버에 요청을 분산하는 fault-tolerant 클라이언트 풀.

    - 시작 시 각 서버 가용 여부 확인, 오프라인이면 제외
    - 요청 timeout(10분) 또는 연결 오류 시 해당 서버를 자동 제외 + 재시도
    - 백그라운드 헬스체커가 30초마다 죽은 서버를 ping, 복구되면 재추가
    servers: {base_url: num_parallel}
    """

    def __init__(
        self,
        servers: dict[str, int],
        model: str = "exaone-deep:32b",
        timeout: int = 600,
    ):
        self.model = model
        self._timeout = timeout
        self._servers_config: dict[str, int] = dict(servers)

        self._pool: queue.Queue[OllamaClient] = queue.Queue()
        self._clients: dict[str, OllamaClient] = {}
        self._dead_urls: set[str] = set()
        self._lock = threading.Lock()
        self.total_workers = 0

        for url, n in servers.items():
            client = OllamaClient(base_url=url, model=model, timeout=timeout)
            self._clients[url] = client
            if client.is_available():
                for _ in range(n):
                    self._pool.put(client)
                self.total_workers += n
                print(f"  ✓ {url}  ({n} 슬롯)")
            else:
                self._dead_urls.add(url)
                print(f"  ✗ {url}  오프라인, 건너뜀")

        threading.Thread(target=self._health_loop, daemon=True, name="ollama-health").start()

    def is_available(self) -> bool:
        return self.total_workers > 0

    def generate_json(self, prompt: str) -> dict:
        """슬롯을 할당받아 요청 실행. 서버 장애 시 다른 서버로 재시도."""
        while True:
            # 슬롯 대기 (짧은 타임아웃으로 all-dead 감지)
            try:
                client = self._pool.get(timeout=_SLOT_DRAIN_TIMEOUT)
            except queue.Empty:
                with self._lock:
                    all_dead = all(u in self._dead_urls for u in self._servers_config)
                if all_dead:
                    raise RuntimeError("사용 가능한 Ollama 서버가 없습니다")
                continue  # 헬스체커가 복구할 때까지 대기

            # 죽은 서버의 잔여 슬롯이면 버리고 다시 뽑기
            with self._lock:
                is_dead = client.base_url in self._dead_urls
            if is_dead:
                continue

            # 실제 요청
            try:
                result = client.generate_json(prompt)
                self._pool.put(client)
                return result
            except _NETWORK_ERRORS as e:
                self._mark_dead(client.base_url, reason=str(e)[:80])
                # 슬롯을 풀에 돌려주지 않음 → 재시도는 다른 서버로
            except Exception:
                self._pool.put(client)
                raise

    def _mark_dead(self, url: str, reason: str = "") -> None:
        with self._lock:
            if url in self._dead_urls:
                return
            self._dead_urls.add(url)
            n = self._servers_config.get(url, 1)
            self.total_workers = max(0, self.total_workers - n)
        msg = f"  ✗ {url}  응답 없음 → 제외"
        if reason:
            msg += f"  ({reason})"
        print(f"\n{msg}")

    def _health_loop(self) -> None:
        """죽은 서버를 주기적으로 ping하고 복구되면 슬롯 재추가."""
        while True:
            time.sleep(_HEALTH_CHECK_INTERVAL)
            with self._lock:
                dead_snapshot = set(self._dead_urls)

            for url in dead_snapshot:
                client = self._clients.get(url)
                if client is None:
                    continue
                try:
                    resp = requests.get(f"{url}/api/tags", timeout=5)
                    alive = resp.status_code == 200
                except Exception:
                    alive = False

                if alive:
                    n = self._servers_config[url]
                    with self._lock:
                        self._dead_urls.discard(url)
                        self.total_workers += n
                    for _ in range(n):
                        self._pool.put(client)
                    print(f"\n  ↑ {url}  복구됨 ({n} 슬롯 재추가)")
