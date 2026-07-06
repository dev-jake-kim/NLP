"""
eval/generate_train_data.py
train.json 생성: 카테고리당 TARGET개 질문 (기본 200개, 총 1,000개)

흐름:
  while 부족한 카테고리 있음:
    label    = 랜덤 선택
    persona  = 카테고리별 즉석 생성
    question = LLM 생성 (few-shot 3개 랜덤 샘플 포함)
    validated = LLM 검증 (카테고리명 반환)
    일치하면 저장, 불일치하면 폐기
"""

import argparse
import json
import os
import random
import sys
import threading
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).parent.parent))
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
except ImportError:
    pass

# ── 카테고리 ──────────────────────────────────────────────────────────────────

CATEGORIES = [
    (0, "졸업요건",        "졸업학점, 전공/교양 이수 요건, 학위 취득 조건"),
    (1, "학교 공지사항",   "학교·학과 공지사항, 긴급 알림, 행사 안내"),
    (2, "학사일정",        "수강신청·정정 기간, 시험 일정, 학기 캘린더"),
    (3, "식단 안내",       "교내 식당 메뉴, 주간·일일 식단표"),
    (4, "통학/셔틀 버스",  "버스 시간표, 정류장 위치, 운행 여부"),
]
LABEL_TO_NAME = {label: name for label, name, _ in CATEGORIES}
NAME_TO_LABEL = {name: label for label, name, _ in CATEGORIES}

# ── Few-shot 풀: 카테고리별 10개 (쉬운 3 / 중간 4 / 어려운 3) ────────────────

FEW_SHOT_POOL: dict[str, list[str]] = {
    "졸업요건": [
        # 쉬운
        "졸업까지 몇 학점 필요해?",
        "전공필수 다 들어야 졸업돼?",
        "교양 몇 학점 채워야 해?",
        # 중간
        "복수전공하면 졸업학점이 더 늘어나?",
        "군 휴학 기간도 재학 연한에 포함돼?",
        "학사경고 받으면 졸업 못 하는 거야?",
        "4학년인데 졸업요건 충족 여부 어디서 확인해?",
        # 어려운
        "편입생은 취득학점 인정 기준이 달라?",
        "조기졸업 신청 조건이랑 절차 알려줘.",
        "복수전공 이수 완료 후 학위 수여는 어떻게 신청해?",
    ],
    "학교 공지사항": [
        # 쉬운
        "이번에 올라온 공지 어디서 봐?",
        "학과 공지사항 보는 방법 알려줘.",
        "긴급 공지 있으면 어떻게 알 수 있어?",
        # 중간
        "포털에서 전체 공지랑 학과 공지 어떻게 구분해?",
        "공지사항 앱 알림 설정하는 방법 있어?",
        "행사 참가 신청 공지는 어느 게시판에 올라와?",
        "등록금 고지서 나왔다는 공지 못 봤는데 어디서 확인해?",
        # 어려운
        "지난 학기 공지사항도 검색해서 볼 수 있어?",
        "학생처에서 올린 생활관 규정 변경 공지 찾는 법 알려줘.",
        "교내 채용설명회 공고가 어느 부서 공지판에 올라오는지 알 수 있어?",
    ],
    "학사일정": [
        # 쉬운
        "이번 학기 수강신청 언제야?",
        "기말고사 기간 알려줘.",
        "개강일이 언제야?",
        # 중간
        "수강정정 기간은 수강신청이랑 달라?",
        "중간고사 이후 수강취소 가능해?",
        "계절학기 신청 일정 언제야?",
        "졸업예비심사 신청 기간 알려줘.",
        # 어려운
        "2학기 수강신청이랑 등록금 납부 일정이 겹치는지 확인하고 싶어.",
        "편입생 수강신청 일정이 재학생이랑 같아?",
        "학점포기제 신청 기간이 성적 확인 이후인지 알려줘.",
    ],
    "식단 안내": [
        # 쉬운
        "오늘 학식 뭐 나와?",
        "내일 점심 메뉴 알려줘.",
        "학생식당 운영 시간 어떻게 돼?",
        # 중간
        "이번 주 저녁 식단 미리 볼 수 있어?",
        "학식 가격이 얼마야?",
        "방학 중에도 학식 운영해?",
        "본관 식당이랑 공대 식당 메뉴 달라?",
        # 어려운
        "알레르기 있는데 학식 성분표 어디서 확인해?",
        "교직원 식당이랑 학생 식당 메뉴 같아?",
        "특식 나오는 날 따로 공지가 있어? 어디서 확인해?",
    ],
    "통학/셔틀 버스": [
        # 쉬운
        "셔틀버스 시간표 어디서 봐?",
        "다음 주에 셔틀버스 정상 운행해?",
        "셔틀버스 정류장이 어디야?",
        # 중간
        "방학 중 셔틀버스 운행하는지 알려줘.",
        "등교 첫차가 몇 시야?",
        "셔틀버스 노선이 여러 개야? 차이가 뭐야?",
        "셔틀버스 놓치면 다음 차 얼마나 기다려?",
        # 어려운
        "시험 기간에 셔틀버스 연장 운행하는지 확인하고 싶어.",
        "세종 방향 셔틀이랑 유성 방향 셔틀 둘 다 있어? 시간 알려줘.",
        "외부 행사 때문에 셔틀버스 노선이 바뀐다는데 변경된 정류장 알 수 있어?",
    ],
}

# ── 페르소나 풀 ───────────────────────────────────────────────────────────────

DEPT_POOL = [
    "건축공학과", "건축학과", "경영학부", "경제학과", "고고학과", "교육학과",
    "국가안보융합학부", "국사학과", "국어국문학과", "국제학부", "기계공학부",
    "기술경영건설학부", "농업경제학과", "도시자치융합학과", "독어독문학과",
    "동물바이오시스템과학과", "동물자원생명과학과", "디자인창의학과",
    "메카트로닉스공학과", "무역학과", "무용학과", "문헌정보학과", "물리학과",
    "미생물분자생명과학과", "반도체융합학과", "불어불문학과", "사학과",
    "사회복지학과", "사회학과", "산림환경자원학과", "생명정보융합학과",
    "생물과학과", "생물환경화학과", "생화학과", "선박해양공학과", "소비자학과",
    "수학과", "스마트농업시스템기계공학과", "스마트시티건축공학과", "스포츠과학과",
    "식물자원학과", "식품공학과", "식품영양학과", "신소재공학과", "심리학과",
    "아시아비즈니스국제학과", "언론정보학과", "언어학과", "에너지공학과",
    "영어영문학과", "원예학과", "유기재료공학과", "응용생물학과", "응용화학공학과",
    "의류학과", "일어일문학과", "자율운항시스템공학과", "전기공학과", "전자공학과",
    "전파정보통신공학과", "정보통계학과", "정보통신융합학부", "정치외교학과",
    "중어중문학과", "지식융합학부", "지역환경토목학과", "지질환경과학과",
    "천문우주과학과", "철학과", "컴퓨터인공지능학부", "토목공학과", "한문학과",
    "항공우주공학과", "해양환경과학과", "행정학부", "화학과", "환경공학과",
    "환경소재공학과",
]
YEAR_POOL      = ["1학년", "2학년", "3학년", "4학년", "편입생", "복학생", "졸업예정"]
RESIDENCE_POOL = ["기숙사", "자취", "통학"]
ECONOMIC_POOL  = ["장학금수혜", "학자금대출", "아르바이트병행", "자비"]

SITUATION_POOL = [
    "없음",
    "복수전공 준비중", "부전공 이수중", "졸업예정(이번 학기)", "휴학 후 복학",
    "군 전역 후 복학", "편입 첫 학기", "조기졸업 준비", "학사경고 위기",
    "유급 경험있음", "재수강 중",
    "저소득층 가정", "기초생활수급자 자녀", "차상위계층",
    "국가보훈대상자 후손", "독립유공자 후손", "5·18 민주화운동 유공자 후손",
    "다자녀 가정(3자녀 이상)", "한부모 가정", "조손 가정",
    "장애인 본인", "장애인 부모 자녀", "농어촌 출신", "지역인재 전형 입학",
    "외국인 유학생", "재외국민 자녀", "다문화 가정 자녀",
    "성적우수 장학 수혜중", "근로장학생", "교내 봉사장학 참여중",
    "국가장학금 수혜중", "기업 후원 장학금 수혜중", "대학원 진학 예정으로 성적 관리 중",
    "기숙사 입사 신청 예정", "해외 교환학생 준비중", "해외 교환학생 다녀옴",
    "취업 준비(공채 시즌)", "공무원 시험 준비중", "창업 동아리 운영중",
    "학생회 임원", "대학원 진학 준비", "인턴십 병행중", "논문 작성중",
    "자격증 시험 준비중", "어학연수 다녀온 후 복학", "사회적배려대상자 전형 입학",
    "야간 수업 수강중", "계절학기 수강중", "타 대학 교류학점 이수중",
    "온라인 강의 수강중", "학점은행제 병행", "전과 준비중", "수강취소 후 재신청 준비중",
]
SITUATION_WEIGHTS = [20.0] + [1.6] * (len(SITUATION_POOL) - 1)

# 카테고리별 추가 페르소나 풀
MEAL_PATTERN_POOL  = ["매일 학식", "가끔 학식", "학식 잘 안 먹음", "도시락 싸옴", "편의점 위주"]
COMMUTE_POOL       = ["버스", "도보", "자전거", "셔틀버스", "자가용"]
COMMUTE_AREA_POOL  = ["대전 도심", "세종", "충남 외곽", "캠퍼스 근처 자취", "기숙사"]
INFO_CHANNEL_POOL  = ["포털 자주 확인", "학과 카톡방 위주", "공지 잘 안 봄", "앱 알림 설정"]


# ── 페르소나 생성 ─────────────────────────────────────────────────────────────

def _random_persona(category_name: str) -> dict:
    persona: dict = {
        "year":      random.choice(YEAR_POOL),
        "major":     random.choice(DEPT_POOL),
        "residence": random.choice(RESIDENCE_POOL),
        "economic":  random.choice(ECONOMIC_POOL),
        "situation": random.choices(SITUATION_POOL, weights=SITUATION_WEIGHTS, k=1)[0],
    }
    if category_name == "식단 안내":
        persona["meal_pattern"] = random.choice(MEAL_PATTERN_POOL)
    elif category_name == "통학/셔틀 버스":
        persona["commute"]      = random.choice(COMMUTE_POOL)
        persona["commute_area"] = random.choice(COMMUTE_AREA_POOL)
    elif category_name == "학교 공지사항":
        persona["info_channel"] = random.choice(INFO_CHANNEL_POOL)
    return persona


def _persona_block(persona: dict) -> str:
    base = (
        f"학년: {persona['year']}, 전공: {persona['major']}, "
        f"거주: {persona['residence']}, 경제: {persona['economic']}, "
        f"특이사항: {persona['situation']}"
    )
    extras = []
    if "meal_pattern" in persona:
        extras.append(f"식사패턴: {persona['meal_pattern']}")
    if "commute" in persona:
        extras.append(f"통학수단: {persona['commute']}, 거주지: {persona['commute_area']}")
    if "info_channel" in persona:
        extras.append(f"정보채널: {persona['info_channel']}")
    return base + (", " + ", ".join(extras) if extras else "")


# ── 프롬프트 ──────────────────────────────────────────────────────────────────

def _gen_prompt(persona: dict, category_name: str) -> str:
    samples = random.sample(FEW_SHOT_POOL[category_name], 3)
    few_shot = "\n".join(f'- "{q}"' for q in samples)
    persona_hint = (
        "- 학생의 특징(학년, 전공, 거주, 특이사항 등)을 질문에 자연스럽게 반영해\n"
        if random.random() < 0.5 else ""
    )
    return (
        f"[{category_name} 질문 예시]\n{few_shot}\n\n"
        f"[학생 정보]\n{_persona_block(persona)}\n\n"
        f'위 학생이 충남대학교 챗봇에게 "{category_name}"에 관해 물어볼 법한 질문 1개를 만드세요.\n'
        "- 위 예시와 다른 새로운 질문이어야 함\n"
        "- 괄호 사용 금지\n"
        "- 구어체 자연스럽게\n"
        f"{persona_hint}"
        f'JSON으로만 응답: {{"question": "질문 내용"}}'
    )


def _validate_prompt(question: str) -> str:
    return (
        "다음 질문을 두 가지 기준으로 평가하세요.\n\n"
        "[기준 1] 자연스러운 질문인가?\n"
        "- 실제 학생이 챗봇에게 물어볼 만한 자연스러운 한국어 문장인가?\n"
        "- 문장이 논리적으로 말이 되는가? (예: '인턴십 일정 때문에 빨릴 수 있는 학식' 같은 문장은 is_natural: false)\n\n"
        "[기준 2] 카테고리 분류\n"
        "- 졸업요건: 졸업학점, 전공/교양 이수 요건, 학위 취득\n"
        "- 학교 공지사항: 학교·학과 공지, 행사 안내\n"
        "- 학사일정: 수강신청·정정 기간, 시험 일정, 학기 캘린더\n"
        "- 식단 안내: 교내 식당 메뉴, 식단표\n"
        "- 통학/셔틀 버스: 버스 시간표, 정류장, 운행 여부\n\n"
        f'질문: "{question}"\n\n'
        'JSON으로만 응답: {"is_natural": true 또는 false, "category": "카테고리 이름"}'
    )


# ── API 호출 ──────────────────────────────────────────────────────────────────

def _call_api(base_url: str, model: str, prompt: str, temperature: float = 1.1, timeout: int = 120) -> dict:
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "response_format": {"type": "json_object"},
        "max_tokens": 256,
        "temperature": temperature,
        "chat_template_kwargs": {"enable_thinking": False},
    }
    last_exc: Exception = RuntimeError("unreachable")
    for _ in range(3):
        resp = requests.post(f"{base_url}/v1/chat/completions", json=payload, timeout=timeout)
        resp.raise_for_status()
        raw = resp.json()["choices"][0]["message"]["content"]
        if raw is None:
            last_exc = ValueError("null content")
            continue
        try:
            return json.loads(raw)
        except json.JSONDecodeError as e:
            last_exc = e
    raise last_exc


# ── 메인 ─────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target",   type=int, default=200, help="카테고리당 목표 질문 수")
    parser.add_argument("--base-url", default=os.environ.get("VLLM_URL", "http://localhost:8000"))
    parser.add_argument("--model",    default=os.environ.get("VLLM_MODEL", "LGAI-EXAONE/EXAONE-4.5-33B"))
    parser.add_argument("--workers",  type=int, default=8)
    args = parser.parse_args()

    data_dir = Path(__file__).parent.parent / "data"
    data_dir.mkdir(exist_ok=True)
    out_path = data_dir / "train.json"

    results: list[dict] = []
    if out_path.exists():
        try:
            results = json.loads(out_path.read_text(encoding="utf-8"))
        except Exception:
            pass

    counts: dict[int, int] = dict(Counter(r["label"] for r in results))

    print(f"목표: 카테고리당 {args.target}개 (총 {args.target * len(CATEGORIES)}개)")
    for label, name, _ in CATEGORIES:
        print(f"  {name}({label}): {counts.get(label, 0)}/{args.target}")

    lock = threading.Lock()
    saved_n = [0]
    discarded_n = [0]

    def _flush() -> None:
        out_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    def worker() -> tuple | None:
        with lock:
            needed = [l for l, _, _ in CATEGORIES if counts.get(l, 0) < args.target]
            if not needed:
                return None
            label = random.choice(needed)
            cat_name = LABEL_TO_NAME[label]

        persona = _random_persona(cat_name)
        try:
            gen = _call_api(args.base_url, args.model, _gen_prompt(persona, cat_name))
            question = gen.get("question", "").strip()
            if not question:
                return None

            val = _call_api(args.base_url, args.model, _validate_prompt(question), temperature=0.1)
            validated = val.get("category", "").strip()
            is_natural = val.get("is_natural", True)

            if is_natural and validated == cat_name:
                with lock:
                    if counts.get(label, 0) < args.target:
                        counts[label] = counts.get(label, 0) + 1
                        results.append({"question": question, "label": label})
                        saved_n[0] += 1
                        if saved_n[0] % 20 == 0:
                            _flush()
                        return (label, cat_name, question)
            else:
                with lock:
                    discarded_n[0] += 1
        except Exception:
            pass
        return None

    print("\n생성 시작...\n")

    executor = ThreadPoolExecutor(max_workers=args.workers)
    futures: set = set()
    for _ in range(args.workers * 2):
        futures.add(executor.submit(worker))

    while futures:
        done, futures = wait(futures, return_when=FIRST_COMPLETED)
        for f in done:
            result = f.result()
            if result:
                label, cat_name, question = result
                with lock:
                    cnt = counts.get(label, 0)
                print(f"  ✓ [{cat_name}] ({cnt}/{args.target}) {question[:55]}")

        with lock:
            still_needed = [l for l, _, _ in CATEGORIES if counts.get(l, 0) < args.target]
        if still_needed:
            to_add = max(0, args.workers - len(futures))
            for _ in range(to_add):
                futures.add(executor.submit(worker))

    executor.shutdown()
    _flush()

    print(f"\n완료: 저장 {saved_n[0]}개 / 폐기 {discarded_n[0]}개")
    print(f"결과: {out_path}  (총 {len(results)}개)")
    dist = Counter(r["label"] for r in results)
    for label, name, _ in CATEGORIES:
        print(f"  {name}: {dist.get(label, 0)}개")


if __name__ == "__main__":
    main()
