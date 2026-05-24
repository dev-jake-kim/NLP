import json
import random
from collections import Counter
from datetime import datetime
from pathlib import Path

# ── 충남대 실제 학과 ────────────────────────────────────────────────────────────
COLLEGE_TO_MAJORS = {
    "공과대학": [
        "기계공학부", "전기공학과", "전자공학과", "컴퓨터융합학부",
        "신소재공학과", "화학공학과", "건설환경공학부", "건축학과",
    ],
    "자연과학대학": [
        "수학과", "통계학과", "물리학과", "화학과", "생명과학과", "지구환경과학과",
    ],
    "인문대학": [
        "국어국문학과", "영어영문학과", "독어독문학과", "불어불문학과",
        "중어중문학과", "일어일문학과", "한문학과", "철학과", "사학과",
    ],
    "사회과학대학": [
        "사회학과", "심리학과", "문헌정보학과", "사회복지학과", "언론정보학과", "행정학부",
    ],
    "경영대학": ["경영학부", "경제학과", "무역학과"],
    "농업생명과학대학": [
        "식물자원학과", "동물자원과학부", "응용생물학과",
        "식품공학과", "바이오시스템기계공학과", "산림환경자원학과",
    ],
    "수의과대학": ["수의학과"],
    "의과대학": ["의학과"],
    "약학대학": ["약학부"],
    "간호대학": ["간호학과"],
    "사범대학": [
        "교육학과", "윤리교육과", "국어교육과", "영어교육과",
        "수학교육과", "과학교육과", "체육교육과", "컴퓨터교육과", "유아교육과",
    ],
    "예술대학": ["음악학과", "미술학과", "국악학과"],
    "스포츠과학대학": ["스포츠과학과"],
    "생활과학대학": ["식품영양학과", "의류학과", "소비자학과"],
}

# 단과대학 분포 (합계 100)
COLLEGE_POOL = (
    ["공과대학"] * 22 + ["자연과학대학"] * 8 + ["인문대학"] * 10 +
    ["사회과학대학"] * 8 + ["경영대학"] * 10 + ["농업생명과학대학"] * 8 +
    ["수의과대학"] * 3 + ["의과대학"] * 5 + ["약학대학"] * 3 +
    ["간호대학"] * 5 + ["사범대학"] * 10 + ["예술대학"] * 3 +
    ["스포츠과학대학"] * 2 + ["생활과학대학"] * 3
)

# ── 기타 속성 풀 ─────────────────────────────────────────────────────────────
YEAR_POOL = ["1학년"] * 25 + ["2학년"] * 20 + ["3학년"] * 20 + ["4학년"] * 20 + ["편입·복학"] * 15

RESIDENCE_POOL = ["기숙사"] * 35 + ["자취"] * 35 + ["통학"] * 30

ECONOMIC_POOL = ["장학금수혜"] * 25 + ["학자금대출"] * 25 + ["아르바이트병행"] * 30 + ["자비"] * 20

SPECIAL_POOL = (
    ["없음"] * 40 + ["복수전공_준비"] * 15 + ["졸업예정"] * 12 +
    ["휴학예정"] * 8 + ["복학"] * 8 + ["군전역"] * 8 + ["외국인유학생"] * 9
)

CAREER_POOL = (
    ["취업"] * 30 + ["대학원"] * 20 + ["공무원"] * 15 +
    ["유학"] * 10 + ["창업"] * 10 + ["미정"] * 15
)

SOCIAL_POOL = (
    ["공부위주"] * 30 + ["동아리활동"] * 25 + ["아르바이트병행"] * 20 +
    ["노는거좋아함"] * 15 + ["연애중"] * 10
)

# ── MBTI 16유형 (한국어 풀어쓰기) — 합계 100 ──────────────────────────────────
_MBTI = [
    "내향형·직관형·사고형·판단형",  # INTJ
    "내향형·직관형·사고형·인식형",  # INTP
    "외향형·직관형·사고형·판단형",  # ENTJ
    "외향형·직관형·사고형·인식형",  # ENTP
    "내향형·직관형·감정형·판단형",  # INFJ
    "내향형·직관형·감정형·인식형",  # INFP
    "외향형·직관형·감정형·판단형",  # ENFJ
    "외향형·직관형·감정형·인식형",  # ENFP
    "내향형·감각형·사고형·판단형",  # ISTJ
    "내향형·감각형·사고형·인식형",  # ISTP
    "외향형·감각형·사고형·판단형",  # ESTJ
    "외향형·감각형·사고형·인식형",  # ESTP
    "내향형·감각형·감정형·판단형",  # ISFJ
    "내향형·감각형·감정형·인식형",  # ISFP
    "외향형·감각형·감정형·판단형",  # ESFJ
    "외향형·감각형·감정형·인식형",  # ESFP
]
PERSONALITY_POOL = _MBTI * 6 + [
    "내향형·감각형·감정형·판단형",  # ISFJ  (한국에서 흔함)
    "내향형·감각형·사고형·판단형",  # ISTJ
    "내향형·직관형·감정형·인식형",  # INFP
    "외향형·직관형·감정형·인식형",  # ENFP
]  # 96 + 4 = 100

# ── 취미 풀 (~100개) ──────────────────────────────────────────────────────────
HOBBY_POOL = [
    # 디지털·게임
    "PC게임", "모바일게임", "콘솔게임", "보드게임", "VR게임",
    # 영상·콘텐츠
    "유튜브시청", "넷플릭스", "유튜브제작", "영상편집", "스트리밍방송",
    "웹툰", "만화", "애니메이션",
    # 독서·글쓰기
    "독서", "소설쓰기", "시쓰기", "일기쓰기", "블로그운영", "독서모임",
    # 음악
    "음악감상", "기타", "피아노", "드럼", "우쿨렐레", "베이스기타",
    "노래방", "보컬연습", "작곡", "DJ",
    # 운동·스포츠
    "헬스·웨이트", "러닝", "수영", "자전거", "요가", "필라테스",
    "등산", "클라이밍", "배드민턴", "테니스", "농구", "축구",
    "야구", "탁구", "볼링", "스쿼시", "배구",
    "스케이트보드", "인라인스케이트", "스키·스노보드", "서핑",
    "아이스스케이팅", "홈트레이닝",
    # 댄스
    "K팝댄스", "방송댄스", "힙합댄스", "댄스스포츠", "발레",
    # 음식
    "요리", "베이킹", "맛집탐방", "카페탐방", "커피", "홈카페",
    # 예술·공예
    "그림", "수채화", "디지털아트", "사진", "필름사진",
    "수공예", "뜨개질", "도예", "캘리그라피", "레고", "네일아트",
    # 야외·여행
    "여행", "국내여행", "드라이브", "캠핑", "피크닉", "천체관측",
    # 문화
    "공연관람", "뮤지컬", "연극", "영화", "미술관·전시회",
    # 자기계발·기타
    "코딩", "앱개발", "외국어공부", "자격증공부",
    "주식·재테크", "봉사활동", "반려동물", "식물키우기",
    "퍼즐", "쇼핑", "패션·코디", "명상", "방탈출",
]

# ── 이름 (~100개) ────────────────────────────────────────────────────────────
NAMES = [
    "김지수", "이준서", "박서연", "최도윤", "정하늘", "강시우", "조민지", "윤우진",
    "임소연", "황재원", "홍다은", "신재현", "권나연", "장민혁", "양소희", "오성진",
    "노민서", "백승현", "전아름", "허지민", "문보미", "손동현", "한채원", "고우진",
    "유지영", "남건우", "심나영", "구자훈", "방지수", "선민호", "이수빈", "박태준",
    "최예원", "정재현", "강다연", "조현우", "윤서영", "임준혁", "황수아", "홍민준",
    "신채린", "권성민", "장예나", "양진우", "오하은", "노재원", "백지현", "전승우",
    "허다영", "문준호", "손서현", "한민재", "고은지", "유승현", "남지원", "심태현",
    "구보람", "방성진", "선예나", "이재현", "박수영", "최원준", "정나영", "강준서",
    "조은별", "윤태현", "임지은", "황준영", "홍서연", "신지환", "권보미", "장현우",
    "양혜원", "오준혁", "노아름", "백지유", "전다빈", "허원준", "문가은", "손준혁",
    "한다연", "고민준", "유하은", "남태현", "심지원", "구승민", "방예원", "선준혁",
    "이나영", "박현수", "최지연", "정승현", "강예린", "조지우", "윤민지", "임현준",
    "황나은", "홍주원", "신승현", "권지은",
]

AGE_BY_YEAR = {
    "1학년": (19, 20), "2학년": (20, 22), "3학년": (21, 23),
    "4학년": (22, 25), "편입·복학": (22, 27),
}


def generate() -> list[dict]:
    random.seed(42)
    pools = {
        "year": YEAR_POOL[:],
        "college": COLLEGE_POOL[:],
        "residence": RESIDENCE_POOL[:],
        "economic_status": ECONOMIC_POOL[:],
        "special_situation": SPECIAL_POOL[:],
        "career_interest": CAREER_POOL[:],
        "personality": PERSONALITY_POOL[:],
        "social_life": SOCIAL_POOL[:],
    }
    for k in pools:
        random.shuffle(pools[k])

    names = NAMES[:]
    random.shuffle(names)

    personas = []
    for i in range(100):
        year = pools["year"][i]
        college = pools["college"][i]
        lo, hi = AGE_BY_YEAR[year]
        personas.append({
            "id": i + 1,
            "name": names[i],
            "age": random.randint(lo, hi),
            "year": year,
            "major_category": college,
            "major": random.choice(COLLEGE_TO_MAJORS[college]),
            "residence": pools["residence"][i],
            "economic_status": pools["economic_status"][i],
            "special_situation": pools["special_situation"][i],
            "career_interest": pools["career_interest"][i],
            "personality": pools["personality"][i],
            "social_life": pools["social_life"][i],
            "hobbies": random.sample(HOBBY_POOL, k=random.randint(2, 4)),
        })
    return personas


def main():
    eval_dir = Path(__file__).parent
    out_dir = eval_dir / "output"
    out_dir.mkdir(exist_ok=True)
    log_path = out_dir / "process_log.md"

    personas = generate()
    out_path = out_dir / "personas.jsonl"
    with open(out_path, "w", encoding="utf-8") as f:
        for p in personas:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    print(f"저장 완료: {out_path} ({len(personas)}개)")

    keys = ["year", "major_category", "residence", "economic_status",
            "special_situation", "career_interest", "personality", "social_life"]
    stat_lines = []
    for key in keys:
        cnt = Counter(p[key] for p in personas)
        items = "  /  ".join(f"{k}: {v}" for k, v in sorted(cnt.items(), key=lambda x: -x[1]))
        stat_lines.append(f"- **{key}**: {items}")

    samples_json = json.dumps(random.sample(personas, 5), ensure_ascii=False, indent=2)
    log_entry = (
        f"## Step 1: 페르소나 생성 ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})\n\n"
        f"**총 {len(personas)}개 생성** → `eval/personas.jsonl`\n\n"
        f"### 분포 통계\n\n"
        + "\n".join(stat_lines) +
        f"\n\n### 대표 예시 5개\n\n```json\n{samples_json}\n```\n\n---\n"
    )
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(log_entry)
    print("process_log.md 업데이트 완료")


if __name__ == "__main__":
    main()
