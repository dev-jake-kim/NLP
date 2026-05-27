"""
targets.py 재구성:
- cem.cnu.ac.kr/{biz,economic,cnueconomics,trade,asia}/... 낡은 항목 제거
  (경영학부, 경제학과, 무역학과, 아시아비즈니스국제학과 → 독립 서브도메인으로 교체)
- human.cnu.ac.kr 의 학과별 하위 항목 제거
  (국어국문학과 전용 → korean.cnu.ac.kr 로 교체)
- edu.cnu.ac.kr 의 국어교육과 전용 항목 제거
  (→ koreanedu.cnu.ac.kr 로 교체)
- 신규 학과 서브도메인 공지 340개 추가
"""

# ── 제거할 URL 패턴 ─────────────────────────────────────────────────────────
REMOVE_URL_PREFIXES = [
    # 경영학부 → biz.cnu.ac.kr 로 이전
    "https://cem.cnu.ac.kr/biz/",
    "https://cem.cnu.ac.kr/grad/",       # 경영학부 일반대학원
    # 경제학과 → economics.cnu.ac.kr 로 이전
    "https://cem.cnu.ac.kr/economic/",
    "https://cem.cnu.ac.kr/cnueconomics/",
    # 무역학과 → trade.cnu.ac.kr 로 이전
    "https://cem.cnu.ac.kr/trade/",
    # 아시아비즈니스국제학과 → abis.cnu.ac.kr 로 이전
    "https://cem.cnu.ac.kr/asia/",
    # 국어국문학과 전용 human.cnu.ac.kr 하위 경로 → korean.cnu.ac.kr 로 이전
    "https://human.cnu.ac.kr/human/forum/",
    "https://human.cnu.ac.kr/human/intro/council/",
    "https://human.cnu.ac.kr/human/entrance/",
    # 국어교육과 전용 edu.cnu.ac.kr 경로 → koreanedu.cnu.ac.kr 로 이전
    "https://edu.cnu.ac.kr/edu/intro/scholarship.do",
    "https://edu.cnu.ac.kr/edu/board/qna.do",
    "https://edu.cnu.ac.kr/edu/edufair-3.do",
    "https://edu.cnu.ac.kr/edu/board/reservation-info.do",
]

def should_remove(url: str) -> bool:
    for prefix in REMOVE_URL_PREFIXES:
        if url.startswith(prefix) or url == prefix.rstrip("/"):
            return True
    return False


# ── 신규 학과 서브도메인 공지 ──────────────────────────────────────────────
NEW_DEPT_NOTICES = [
    # 건축공학과
    ("건축공학과_career",          "http://archi-eng.cnu.ac.kr/archi/community/career.do"),
    ("건축공학과_grad",            "http://archi-eng.cnu.ac.kr/archi/community/grad.do"),
    ("건축공학과_notice",          "http://archi-eng.cnu.ac.kr/archi/competition/notice.do"),
    # 경영학부
    ("경영학부_board01",           "https://biz.cnu.ac.kr/biz/community/board01.do"),
    ("경영학부_employment",        "https://biz.cnu.ac.kr/biz/community/employment.do"),
    ("경영학부_form",              "https://biz.cnu.ac.kr/biz/community/form.do"),
    ("경영학부_gallery",           "https://biz.cnu.ac.kr/biz/community/gallery.do"),
    ("경영학부_notice-grad",       "https://biz.cnu.ac.kr/biz/community/notice-grad.do"),
    ("경영학부_notice",            "https://biz.cnu.ac.kr/biz/community/notice.do"),
    ("경영학부_promotion",         "https://biz.cnu.ac.kr/biz/community/promotion.do"),
    ("경영학부_notice-grad-02",    "https://biz.cnu.ac.kr/biz/community/notice-grad-02.do"),
    ("경영학부_notice-02",         "https://biz.cnu.ac.kr/biz/community/notice-02.do"),
    # 경제학과
    ("경제학과_council",           "https://economics.cnu.ac.kr/economic/community/council.do"),
    ("경제학과_qna",               "https://economics.cnu.ac.kr/economic/community/qna.do"),
    ("경제학과_form",              "https://economics.cnu.ac.kr/economic/data/form.do"),
    ("경제학과_gallery",           "https://economics.cnu.ac.kr/economic/data/gallery.do"),
    ("경제학과_major",             "https://economics.cnu.ac.kr/economic/data/major.do"),
    ("경제학과_job",               "https://economics.cnu.ac.kr/economic/notice/job.do"),
    ("경제학과_notice-grad",       "https://economics.cnu.ac.kr/economic/notice/notice-grad.do"),
    ("경제학과_notice",            "https://economics.cnu.ac.kr/economic/notice/notice.do"),
    # 교육학과
    ("교육학과_news",              "http://education.cnu.ac.kr/education/news/news.do"),
    ("교육학과_story",             "http://education.cnu.ac.kr/education/news/story.do"),
    ("교육학과_edu",               "http://education.cnu.ac.kr/education/notice/edu.do"),
    ("교육학과_notice-grad-edu",   "http://education.cnu.ac.kr/education/notice/notice-grad-edu.do"),
    ("교육학과_notice-grad",       "http://education.cnu.ac.kr/education/notice/notice-grad.do"),
    ("교육학과_notice",            "http://education.cnu.ac.kr/education/notice/notice.do"),
    # 국사학과
    ("국사학과_form",              "https://koreanhistory.cnu.ac.kr/koreanhistory/bachelor/form.do"),
    ("국사학과_gallery",           "https://koreanhistory.cnu.ac.kr/koreanhistory/board/gallery.do"),
    ("국사학과_notice-grad",       "https://koreanhistory.cnu.ac.kr/koreanhistory/board/notice-grad.do"),
    ("국사학과_notice",            "https://koreanhistory.cnu.ac.kr/koreanhistory/board/notice.do"),
    ("국사학과_research",          "https://koreanhistory.cnu.ac.kr/koreanhistory/board/research.do"),
    ("국사학과_scholarship",       "https://koreanhistory.cnu.ac.kr/koreanhistory/board/scholarship.do"),
    # 국어교육과
    ("국어교육과_notice",          "http://koreanedu.cnu.ac.kr/koreanedu/notice/notice.do"),
    ("국어교육과_learning",        "http://koreanedu.cnu.ac.kr/koreanedu/notice/learning.do"),
    # 국어국문학과
    ("국어국문학과_council",       "http://korean.cnu.ac.kr/korean/notice/council.do"),
    ("국어국문학과_grad-edu",      "http://korean.cnu.ac.kr/korean/notice/grad-edu.do"),
    ("국어국문학과_grad",          "http://korean.cnu.ac.kr/korean/notice/grad.do"),
    ("국어국문학과_job",           "http://korean.cnu.ac.kr/korean/notice/job.do"),
    ("국어국문학과_undergrad",     "http://korean.cnu.ac.kr/korean/notice/undergrad.do"),
    # 기계공학교육과
    ("기계공학교육과_bachelor",    "https://mmee.cnu.ac.kr/mmee/notice/bachelor.do"),
    ("기계공학교육과_lecture",     "https://mmee.cnu.ac.kr/mmee/notice/lecture.do"),
    ("기계공학교육과_notice-edu",  "https://mmee.cnu.ac.kr/mmee/notice/notice-edu.do"),
    ("기계공학교육과_notice-grad", "https://mmee.cnu.ac.kr/mmee/notice/notice-grad.do"),
    ("기계공학교육과_notice",      "https://mmee.cnu.ac.kr/mmee/notice/notice.do"),
    ("기계공학교육과_scholarship", "https://mmee.cnu.ac.kr/mmee/notice/scholarship.do"),
    # 기계공학부
    ("기계공학부_data",            "http://me.cnu.ac.kr/me/data/data.do"),
    ("기계공학부_career",          "http://me.cnu.ac.kr/me/notice/career.do"),
    ("기계공학부_grad-notice",     "http://me.cnu.ac.kr/me/notice/grad-notice.do"),
    ("기계공학부_notice",          "http://me.cnu.ac.kr/me/notice/notice.do"),
    ("기계공학부_scholarship",     "http://me.cnu.ac.kr/me/notice/scholarship.do"),
    ("기계공학부_undergrad-notice","http://me.cnu.ac.kr/me/notice/undergrad-notice.do"),
    # 기술교육과
    ("기술교육과_forum",           "http://techedu.cnu.ac.kr/techedu/community/forum.do"),
    ("기술교육과_gallery",         "http://techedu.cnu.ac.kr/techedu/community/gallery.do"),
    ("기술교육과_notice-grad",     "http://techedu.cnu.ac.kr/techedu/community/notice-grad.do"),
    ("기술교육과_notice",          "http://techedu.cnu.ac.kr/techedu/community/notice.do"),
    ("기술교육과_qna",             "http://techedu.cnu.ac.kr/techedu/community/qna.do"),
    ("기술교육과_scholarship",     "http://techedu.cnu.ac.kr/techedu/curriculum/scholarship.do"),
    # 도시자치융합학과
    ("도시자치융합학과_newsletter", "https://autonomy.cnu.ac.kr/autonomy/board/newsletter.do"),
    ("도시자치융합학과_news",      "https://autonomy.cnu.ac.kr/autonomy/board/news.do"),
    ("도시자치융합학과_notice",    "https://autonomy.cnu.ac.kr/autonomy/board/notice.do"),
    ("도시자치융합학과_freeboard", "https://autonomy.cnu.ac.kr/autonomy/community/freeboard.do"),
    ("도시자치융합학과_job",       "https://autonomy.cnu.ac.kr/autonomy/community/job.do"),
    ("도시자치융합학과_notice-grad","https://autonomy.cnu.ac.kr/autonomy/community/notice-grad.do"),
    ("도시자치융합학과_scholarship","https://autonomy.cnu.ac.kr/autonomy/community/scholarship.do"),
    ("도시자치융합학과_seminar",   "https://autonomy.cnu.ac.kr/autonomy/community/seminar.do"),
    # 독어독문학과
    ("독어독문학과_board",         "https://german.cnu.ac.kr/german/council/board.do"),
    ("독어독문학과_data-grad",     "https://german.cnu.ac.kr/german/data/grad.do"),
    ("독어독문학과_data-under",    "https://german.cnu.ac.kr/german/data/under.do"),
    ("독어독문학과_notice-grad",   "https://german.cnu.ac.kr/german/notice/notice-grad.do"),
    ("독어독문학과_notice-under",  "https://german.cnu.ac.kr/german/notice/notice-under.do"),
    ("독어독문학과_freeboard",     "https://german.cnu.ac.kr/german/open/freeboard.do"),
    # 동물바이오시스템과학과
    ("동물바이오시스템과학과_dataroom", "https://asbt.cnu.ac.kr/asbt/board/dataroom.do"),
    ("동물바이오시스템과학과_gallery",  "https://asbt.cnu.ac.kr/asbt/board/gallery.do"),
    ("동물바이오시스템과학과_job",      "https://asbt.cnu.ac.kr/asbt/board/job.do"),
    ("동물바이오시스템과학과_news",     "https://asbt.cnu.ac.kr/asbt/board/news.do"),
    ("동물바이오시스템과학과_notice",   "https://asbt.cnu.ac.kr/asbt/board/notice.do"),
    ("동물바이오시스템과학과_notice_grad","https://asbt.cnu.ac.kr/asbt/board/notice_grad.do"),
    # 동물자원생명과학과
    ("동물자원생명과학과_dataroom","https://animal.cnu.ac.kr/animal/board/dataroom.do"),
    ("동물자원생명과학과_gallery", "https://animal.cnu.ac.kr/animal/board/gallery.do"),
    ("동물자원생명과학과_job",     "https://animal.cnu.ac.kr/animal/board/job.do"),
    ("동물자원생명과학과_news",    "https://animal.cnu.ac.kr/animal/board/news.do"),
    ("동물자원생명과학과_notice",  "https://animal.cnu.ac.kr/animal/board/notice.do"),
    ("동물자원생명과학과_notice_grad","https://animal.cnu.ac.kr/animal/board/notice_grad.do"),
    ("동물자원생명과학과_seminar", "https://animal.cnu.ac.kr/animal/board/seminar.do"),
    # 메카트로닉스공학과
    ("메카트로닉스공학과_freeboard","http://mec.cnu.ac.kr/mec/board/freeboard.do"),
    ("메카트로닉스공학과_gallery", "http://mec.cnu.ac.kr/mec/board/gallery.do"),
    ("메카트로닉스공학과_notice-grad","http://mec.cnu.ac.kr/mec/board/notice-grad.do"),
    ("메카트로닉스공학과_notice",  "http://mec.cnu.ac.kr/mec/board/notice.do"),
    ("메카트로닉스공학과_scholarship","http://mec.cnu.ac.kr/mec/board/scholarship.do"),
    ("메카트로닉스공학과_career",  "http://mec.cnu.ac.kr/mec/community/career.do"),
    ("메카트로닉스공학과_certif",  "http://mec.cnu.ac.kr/mec/community/certif.do"),
    ("메카트로닉스공학과_seminar", "http://mec.cnu.ac.kr/mec/community/seminar.do"),
    # 무역학과
    ("무역학과_careers",           "https://trade.cnu.ac.kr/trade/community/careers.do"),
    ("무역학과_company",           "https://trade.cnu.ac.kr/trade/community/company.do"),
    ("무역학과_edu",               "https://trade.cnu.ac.kr/trade/community/edu.do"),
    ("무역학과_notice-grad",       "https://trade.cnu.ac.kr/trade/community/notice-grad.do"),
    ("무역학과_notice",            "https://trade.cnu.ac.kr/trade/community/notice.do"),
    ("무역학과_data",              "https://trade.cnu.ac.kr/trade/data/data.do"),
    # 무용학과
    ("무용학과_freeboard",         "http://dance.cnu.ac.kr/dance/board/freeboard.do"),
    ("무용학과_gallery",           "http://dance.cnu.ac.kr/dance/board/gallery.do"),
    ("무용학과_notice-grad",       "http://dance.cnu.ac.kr/dance/board/notice-grad.do"),
    ("무용학과_notice",            "http://dance.cnu.ac.kr/dance/board/notice.do"),
    ("무용학과_scholarship",       "http://dance.cnu.ac.kr/dance/board/scholarship.do"),
    # 문헌정보학과
    ("문헌정보학과_employment",    "https://lis.cnu.ac.kr/lis/notice/employment.do"),
    ("문헌정보학과_gallery",       "https://lis.cnu.ac.kr/lis/notice/gallery.do"),
    ("문헌정보학과_grad-notice",   "https://lis.cnu.ac.kr/lis/notice/grad-notice.do"),
    ("문헌정보학과_news",          "https://lis.cnu.ac.kr/lis/notice/news.do"),
    ("문헌정보학과_notice",        "https://lis.cnu.ac.kr/lis/notice/notice.do"),
    ("문헌정보학과_scholarship",   "https://lis.cnu.ac.kr/lis/notice/scholarship.do"),
    ("문헌정보학과_seminar",       "https://lis.cnu.ac.kr/lis/notice/seminar.do"),
    # 물리학과
    ("물리학과_career",            "http://physics.cnu.ac.kr/physics/bbs/career.do"),
    ("물리학과_freeboard",         "http://physics.cnu.ac.kr/physics/bbs/freeboard.do"),
    ("물리학과_gallery",           "http://physics.cnu.ac.kr/physics/bbs/gallery.do"),
    ("물리학과_notice-grad",       "http://physics.cnu.ac.kr/physics/bbs/notice-grad.do"),
    ("물리학과_notice",            "http://physics.cnu.ac.kr/physics/bbs/notice.do"),
    ("물리학과_scholarship",       "http://physics.cnu.ac.kr/physics/bbs/scholarship.do"),
    # 불어불문학과
    ("불어불문학과_freeboard",     "https://french.cnu.ac.kr/french/community/freeboard.do"),
    ("불어불문학과_job",           "https://french.cnu.ac.kr/french/community/job.do"),
    ("불어불문학과_notice-grad",   "https://french.cnu.ac.kr/french/community/notice-grad.do"),
    ("불어불문학과_notice",        "https://french.cnu.ac.kr/french/community/notice.do"),
    ("불어불문학과_seminar",       "https://french.cnu.ac.kr/french/community/seminar.do"),
    ("불어불문학과_data",          "https://french.cnu.ac.kr/french/data/data.do"),
    # 사학과
    ("사학과_data-edu",            "https://history.cnu.ac.kr/history/data/edu.do"),
    ("사학과_data-form",           "https://history.cnu.ac.kr/history/data/form.do"),
    ("사학과_freeboard",           "https://history.cnu.ac.kr/history/notice/freeboard.do"),
    ("사학과_notice",              "https://history.cnu.ac.kr/history/notice/notice.do"),
    ("사학과_qna",                 "https://history.cnu.ac.kr/history/notice/qna.do"),
    # 사회복지학과
    ("사회복지학과_career",        "https://welfare.cnu.ac.kr/welfare/board/career.do"),
    ("사회복지학과_data",          "https://welfare.cnu.ac.kr/welfare/board/data.do"),
    ("사회복지학과_news",          "https://welfare.cnu.ac.kr/welfare/board/news.do"),
    ("사회복지학과_notice-grad",   "https://welfare.cnu.ac.kr/welfare/board/notice-grad.do"),
    ("사회복지학과_notice",        "https://welfare.cnu.ac.kr/welfare/board/notice.do"),
    ("사회복지학과_scholarship",   "https://welfare.cnu.ac.kr/welfare/board/scholarship.do"),
    # 산림환경자원학과
    ("산림환경자원학과_career",    "https://forestry.cnu.ac.kr/forestry/board/career.do"),
    ("산림환경자원학과_gallery",   "https://forestry.cnu.ac.kr/forestry/board/gallery.do"),
    ("산림환경자원학과_notice",    "https://forestry.cnu.ac.kr/forestry/board/notice.do"),
    ("산림환경자원학과_seminar",   "https://forestry.cnu.ac.kr/forestry/board/seminar.do"),
    # 생물환경화학과
    ("생물환경화학과_career",      "https://bec.cnu.ac.kr/bec/board/career.do"),
    ("생물환경화학과_dataroom",    "https://bec.cnu.ac.kr/bec/board/dataroom.do"),
    ("생물환경화학과_gallery",     "https://bec.cnu.ac.kr/bec/board/gallery.do"),
    ("생물환경화학과_job",         "https://bec.cnu.ac.kr/bec/board/job.do"),
    ("생물환경화학과_news",        "https://bec.cnu.ac.kr/bec/board/news.do"),
    ("생물환경화학과_notice",      "https://bec.cnu.ac.kr/bec/board/notice.do"),
    ("생물환경화학과_notice_grad", "https://bec.cnu.ac.kr/bec/board/notice_grad.do"),
    ("생물환경화학과_seminar",     "https://bec.cnu.ac.kr/bec/board/seminar.do"),
    # 생화학과
    ("생화학과_freeboard",         "http://biochemistry.cnu.ac.kr/biochemistry/board/freeboard.do"),
    ("생화학과_gallery",           "http://biochemistry.cnu.ac.kr/biochemistry/board/gallery.do"),
    ("생화학과_news",              "http://biochemistry.cnu.ac.kr/biochemistry/board/news.do"),
    ("생화학과_notice-grad",       "http://biochemistry.cnu.ac.kr/biochemistry/board/notice-grad.do"),
    ("생화학과_notice",            "http://biochemistry.cnu.ac.kr/biochemistry/board/notice.do"),
    ("생화학과_scholarship",       "http://biochemistry.cnu.ac.kr/biochemistry/board/scholarship.do"),
    # 선박해양공학과
    ("선박해양공학과_career",      "http://ship.cnu.ac.kr/ship/board/career.do"),
    ("선박해양공학과_freeboard",   "http://ship.cnu.ac.kr/ship/board/freeboard.do"),
    ("선박해양공학과_notice-grad", "http://ship.cnu.ac.kr/ship/board/notice-grad.do"),
    ("선박해양공학과_notice",      "http://ship.cnu.ac.kr/ship/board/notice.do"),
    ("선박해양공학과_scholarship", "http://ship.cnu.ac.kr/ship/board/scholarship.do"),
    # 수학과
    ("수학과_event",               "http://math.cnu.ac.kr/math/board/event.do"),
    ("수학과_freeboard",           "http://math.cnu.ac.kr/math/board/freeboard.do"),
    ("수학과_job",                 "http://math.cnu.ac.kr/math/board/job.do"),
    ("수학과_news",                "http://math.cnu.ac.kr/math/board/news.do"),
    ("수학과_notice-grad",         "http://math.cnu.ac.kr/math/board/notice-grad.do"),
    ("수학과_notice",              "http://math.cnu.ac.kr/math/board/notice.do"),
    ("수학과_seminar",             "http://math.cnu.ac.kr/math/board/seminar.do"),
    # 수학교육과
    ("수학교육과_employment",      "https://mathedu.cnu.ac.kr/mathedu/community/employment.do"),
    ("수학교육과_gallery",         "https://mathedu.cnu.ac.kr/mathedu/community/gallery.do"),
    ("수학교육과_news",            "https://mathedu.cnu.ac.kr/mathedu/community/news.do"),
    ("수학교육과_notice",          "https://mathedu.cnu.ac.kr/mathedu/community/notice.do"),
    ("수학교육과_qna",             "https://mathedu.cnu.ac.kr/mathedu/community/qna.do"),
    ("수학교육과_scholarship",     "https://mathedu.cnu.ac.kr/mathedu/community/scholarship.do"),
    # 스마트농업시스템기계공학과
    ("스마트농업시스템기계공학과_career", "https://bme.cnu.ac.kr/bme/board/career.do"),
    ("스마트농업시스템기계공학과_gallery","https://bme.cnu.ac.kr/bme/board/gallery.do"),
    ("스마트농업시스템기계공학과_news",   "https://bme.cnu.ac.kr/bme/board/news.do"),
    ("스마트농업시스템기계공학과_notice", "https://bme.cnu.ac.kr/bme/board/notice.do"),
    ("스마트농업시스템기계공학과_notice_grad","https://bme.cnu.ac.kr/bme/board/notice_grad.do"),
    # 스포츠과학과
    ("스포츠과학과_career",        "http://sports.cnu.ac.kr/sport/board/career.do"),
    ("스포츠과학과_data",          "http://sports.cnu.ac.kr/sport/board/data.do"),
    ("스포츠과학과_freeboard",     "http://sports.cnu.ac.kr/sport/board/freeboard.do"),
    ("스포츠과학과_gallery",       "http://sports.cnu.ac.kr/sport/board/gallery.do"),
    ("스포츠과학과_job",           "http://sports.cnu.ac.kr/sport/board/job.do"),
    ("스포츠과학과_notice-grad",   "http://sports.cnu.ac.kr/sport/board/notice-grad.do"),
    ("스포츠과학과_notice",        "http://sports.cnu.ac.kr/sport/board/notice.do"),
    ("스포츠과학과_scholarship",   "http://sports.cnu.ac.kr/sport/board/scholarship.do"),
    # 신소재공학과
    ("신소재공학과_freeboard",     "http://mse.cnu.ac.kr/mse/board/freeboard.do"),
    ("신소재공학과_notice-grad",   "http://mse.cnu.ac.kr/mse/board/notice-grad.do"),
    ("신소재공학과_notice",        "http://mse.cnu.ac.kr/mse/board/notice.do"),
    ("신소재공학과_scholarship",   "http://mse.cnu.ac.kr/mse/board/scholarship.do"),
    # 아시아비즈니스국제학과
    ("아시아비즈니스국제학과_Forms",  "https://abis.cnu.ac.kr/abis/notice/Forms.do"),
    ("아시아비즈니스국제학과_Scholarship","https://abis.cnu.ac.kr/abis/notice/Scholarship.do"),
    ("아시아비즈니스국제학과_career", "https://abis.cnu.ac.kr/abis/notice/career.do"),
    ("아시아비즈니스국제학과_notice", "https://abis.cnu.ac.kr/abis/notice/notice.do"),
    # 에너지공학과
    ("에너지공학과_news",          "https://energy.cnu.ac.kr/energy/board/news.do"),
    ("에너지공학과_notice-grad",   "https://energy.cnu.ac.kr/energy/board/notice-grad.do"),
    ("에너지공학과_notice",        "https://energy.cnu.ac.kr/energy/board/notice.do"),
    ("에너지공학과_scholarship",   "https://energy.cnu.ac.kr/energy/board/scholarship.do"),
    # 영어교육과
    ("영어교육과_graduate",        "http://enedu.cnu.ac.kr/enedu/community/graduate.do"),
    ("영어교육과_job",             "http://enedu.cnu.ac.kr/enedu/community/job.do"),
    ("영어교육과_news",            "http://enedu.cnu.ac.kr/enedu/community/news.do"),
    ("영어교육과_notice",          "http://enedu.cnu.ac.kr/enedu/community/notice.do"),
    ("영어교육과_scholarship",     "http://enedu.cnu.ac.kr/enedu/community/scholarship.do"),
    # 영어영문학과
    ("영어영문학과_freeboard",     "https://english.cnu.ac.kr/english/board/freeboard.do"),
    ("영어영문학과_gallery",       "https://english.cnu.ac.kr/english/board/gallery.do"),
    ("영어영문학과_notice-grad",   "https://english.cnu.ac.kr/english/board/notice-grad.do"),
    ("영어영문학과_notice",        "https://english.cnu.ac.kr/english/board/notice.do"),
    ("영어영문학과_scholarship",   "https://english.cnu.ac.kr/english/board/scholarship.do"),
    ("영어영문학과_seminar",       "https://english.cnu.ac.kr/english/board/seminar.do"),
    ("영어영문학과_data",          "https://english.cnu.ac.kr/english/data/data.do"),
    # 원예학과
    ("원예학과_career",            "https://horti.cnu.ac.kr/horti/board/career.do"),
    ("원예학과_dataroom",          "https://horti.cnu.ac.kr/horti/board/dataroom.do"),
    ("원예학과_gallery",           "https://horti.cnu.ac.kr/horti/board/gallery.do"),
    ("원예학과_notice",            "https://horti.cnu.ac.kr/horti/board/notice.do"),
    ("원예학과_notice_grad",       "https://horti.cnu.ac.kr/horti/board/notice_grad.do"),
    # 응용생물학과
    ("응용생물학과_notice",        "https://abio.cnu.ac.kr/abio/board/notice.do"),
    ("응용생물학과_notice_grad",   "https://abio.cnu.ac.kr/abio/board/notice_grad.do"),
    ("응용생물학과_seminar",       "https://abio.cnu.ac.kr/abio/board/seminar.do"),
    # 응용화학공학과
    ("응용화학공학과_career",      "https://ceac.cnu.ac.kr/ceac/board/career.do"),
    ("응용화학공학과_data",        "https://ceac.cnu.ac.kr/ceac/board/data.do"),
    ("응용화학공학과_freeboard",   "https://ceac.cnu.ac.kr/ceac/board/freeboard.do"),
    ("응용화학공학과_gallery",     "https://ceac.cnu.ac.kr/ceac/board/gallery.do"),
    ("응용화학공학과_notice-grad", "https://ceac.cnu.ac.kr/ceac/board/notice-grad.do"),
    ("응용화학공학과_notice",      "https://ceac.cnu.ac.kr/ceac/board/notice.do"),
    ("응용화학공학과_scholarship", "https://ceac.cnu.ac.kr/ceac/board/scholarship.do"),
    # 자율운항시스템공학과
    ("자율운항시스템공학과_career",   "https://avse.cnu.ac.kr/avse1/board/career.do"),
    ("자율운항시스템공학과_freeboard","https://avse.cnu.ac.kr/avse1/board/freeboard.do"),
    ("자율운항시스템공학과_notice-grad","https://avse.cnu.ac.kr/avse1/board/notice-grad.do"),
    ("자율운항시스템공학과_notice",   "https://avse.cnu.ac.kr/avse1/board/notice.do"),
    ("자율운항시스템공학과_scholarship","https://avse.cnu.ac.kr/avse1/board/scholarship.do"),
    # 지역환경토목학과
    ("지역환경토목학과_notice",    "https://are.cnu.ac.kr/are/board/notice.do"),
    ("지역환경토목학과_notice_grad","https://are.cnu.ac.kr/are/board/notice_grad.do"),
    # 전기공학과
    ("전기공학과_freeboard",       "http://elec.cnu.ac.kr/elec/board/freeboard.do"),
    ("전기공학과_gallery",         "http://elec.cnu.ac.kr/elec/board/gallery.do"),
    ("전기공학과_notice-grad",     "http://elec.cnu.ac.kr/elec/board/notice-grad.do"),
    ("전기공학과_notice",          "http://elec.cnu.ac.kr/elec/board/notice.do"),
    ("전기공학과_scholarship",     "http://elec.cnu.ac.kr/elec/board/scholarship.do"),
    # 전자공학과
    ("전자공학과_career",          "http://ee.cnu.ac.kr/ee/board/career.do"),
    ("전자공학과_freeboard",       "http://ee.cnu.ac.kr/ee/board/freeboard.do"),
    ("전자공학과_gallery",         "http://ee.cnu.ac.kr/ee/board/gallery.do"),
    ("전자공학과_notice-grad",     "http://ee.cnu.ac.kr/ee/board/notice-grad.do"),
    ("전자공학과_notice",          "http://ee.cnu.ac.kr/ee/board/notice.do"),
    ("전자공학과_scholarship",     "http://ee.cnu.ac.kr/ee/board/scholarship.do"),
    # 전파정보통신공학과
    ("전파정보통신공학과_career",  "https://rice.cnu.ac.kr/rice/board/career.do"),
    ("전파정보통신공학과_freeboard","https://rice.cnu.ac.kr/rice/board/freeboard.do"),
    ("전파정보통신공학과_gallery", "https://rice.cnu.ac.kr/rice/board/gallery.do"),
    ("전파정보통신공학과_notice-grad","https://rice.cnu.ac.kr/rice/board/notice-grad.do"),
    ("전파정보통신공학과_notice",  "https://rice.cnu.ac.kr/rice/board/notice.do"),
    ("전파정보통신공학과_scholarship","https://rice.cnu.ac.kr/rice/board/scholarship.do"),
    # 정보통계학과
    ("정보통계학과_career",        "http://stat.cnu.ac.kr/stat/board/career.do"),
    ("정보통계학과_event",         "http://stat.cnu.ac.kr/stat/board/event.do"),
    ("정보통계학과_freeboard",     "http://stat.cnu.ac.kr/stat/board/freeboard.do"),
    ("정보통계학과_gallery",       "http://stat.cnu.ac.kr/stat/board/gallery.do"),
    ("정보통계학과_news",          "http://stat.cnu.ac.kr/stat/board/news.do"),
    ("정보통계학과_notice-grad",   "http://stat.cnu.ac.kr/stat/board/notice-grad.do"),
    ("정보통계학과_notice",        "http://stat.cnu.ac.kr/stat/board/notice.do"),
    ("정보통계학과_scholarship",   "http://stat.cnu.ac.kr/stat/board/scholarship.do"),
    ("정보통계학과_seminar",       "http://stat.cnu.ac.kr/stat/board/seminar.do"),
    # 정치외교학과
    ("정치외교학과_news",          "https://politics.cnu.ac.kr/politics/board/news.do"),
    ("정치외교학과_notice-grad",   "https://politics.cnu.ac.kr/politics/board/notice-grad.do"),
    ("정치외교학과_notice",        "https://politics.cnu.ac.kr/politics/board/notice.do"),
    ("정치외교학과_qna",           "https://politics.cnu.ac.kr/politics/board/qna.do"),
    ("정치외교학과_scholarship",   "https://politics.cnu.ac.kr/politics/board/scholarship.do"),
    # 철학과
    ("철학과_gallery",             "https://philosophy.cnu.ac.kr/phil/board/gallery.do"),
    ("철학과_job",                 "https://philosophy.cnu.ac.kr/phil/board/job.do"),
    ("철학과_news",                "https://philosophy.cnu.ac.kr/phil/board/news.do"),
    ("철학과_notice-grad",         "https://philosophy.cnu.ac.kr/phil/board/notice-grad.do"),
    ("철학과_notice",              "https://philosophy.cnu.ac.kr/phil/board/notice.do"),
    ("철학과_scholarship",         "https://philosophy.cnu.ac.kr/phil/board/scholarship.do"),
    ("철학과_seminar",             "https://philosophy.cnu.ac.kr/phil/board/seminar.do"),
    ("철학과_data",                "https://philosophy.cnu.ac.kr/phil/data/data.do"),
    ("철학과_form",                "https://philosophy.cnu.ac.kr/phil/data/form.do"),
    ("철학과_freeboard",           "https://philosophy.cnu.ac.kr/phil/data/freeboard.do"),
    # 천문우주과학과
    ("천문우주과학과_career",      "http://astro1.cnu.ac.kr/astro/board/career.do"),
    ("천문우주과학과_freeboard",   "http://astro1.cnu.ac.kr/astro/board/freeboard.do"),
    ("천문우주과학과_gallery",     "http://astro1.cnu.ac.kr/astro/board/gallery.do"),
    ("천문우주과학과_news",        "http://astro1.cnu.ac.kr/astro/board/news.do"),
    ("천문우주과학과_notice-grad", "http://astro1.cnu.ac.kr/astro/board/notice-grad.do"),
    ("천문우주과학과_notice",      "http://astro1.cnu.ac.kr/astro/board/notice.do"),
    ("천문우주과학과_scholarship", "http://astro1.cnu.ac.kr/astro/board/scholarship.do"),
    # 토목공학과
    ("토목공학과_career",          "http://civileng.cnu.ac.kr/civil/board/career.do"),
    ("토목공학과_freeboard",       "http://civileng.cnu.ac.kr/civil/board/freeboard.do"),
    ("토목공학과_gallery",         "http://civileng.cnu.ac.kr/civil/board/gallery.do"),
    ("토목공학과_notice-grad",     "http://civileng.cnu.ac.kr/civil/board/notice-grad.do"),
    ("토목공학과_notice",          "http://civileng.cnu.ac.kr/civil/board/notice.do"),
    ("토목공학과_scholarship",     "http://civileng.cnu.ac.kr/civil/board/scholarship.do"),
    # 행정학부
    ("행정학부_freeboard",         "https://cnupa.cnu.ac.kr/pa/board/freeboard.do"),
    ("행정학부_gallery",           "https://cnupa.cnu.ac.kr/pa/board/gallery.do"),
    ("행정학부_news",              "https://cnupa.cnu.ac.kr/pa/board/news.do"),
    ("행정학부_notice-grad",       "https://cnupa.cnu.ac.kr/pa/board/notice-grad.do"),
    ("행정학부_notice",            "https://cnupa.cnu.ac.kr/pa/board/notice.do"),
    ("행정학부_qna",               "https://cnupa.cnu.ac.kr/pa/board/qna.do"),
    ("행정학부_scholarship",       "https://cnupa.cnu.ac.kr/pa/board/scholarship.do"),
    # 해양환경과학과
    ("해양환경과학과_career",      "https://ocean.cnu.ac.kr/ocean/board/career.do"),
    ("해양환경과학과_freeboard",   "https://ocean.cnu.ac.kr/ocean/board/freeboard.do"),
    ("해양환경과학과_gallery",     "https://ocean.cnu.ac.kr/ocean/board/gallery.do"),
    ("해양환경과학과_notice-grad", "https://ocean.cnu.ac.kr/ocean/board/notice-grad.do"),
    ("해양환경과학과_notice",      "https://ocean.cnu.ac.kr/ocean/board/notice.do"),
    ("해양환경과학과_scholarship", "https://ocean.cnu.ac.kr/ocean/board/scholarship.do"),
    # 화학과
    ("화학과_career",              "http://chem.cnu.ac.kr/chem/board/career.do"),
    ("화학과_freeboard",           "http://chem.cnu.ac.kr/chem/board/freeboard.do"),
    ("화학과_gallery",             "http://chem.cnu.ac.kr/chem/board/gallery.do"),
    ("화학과_notice-grad",         "http://chem.cnu.ac.kr/chem/board/notice-grad.do"),
    ("화학과_notice",              "http://chem.cnu.ac.kr/chem/board/notice.do"),
    ("화학과_scholarship",         "http://chem.cnu.ac.kr/chem/board/scholarship.do"),
    # 화학공학교육과
    ("화학공학교육과_career",      "http://cnucee.cnu.ac.kr/cnucee/community/career.do"),
    ("화학공학교육과_notice-grad", "http://cnucee.cnu.ac.kr/cnucee/community/notice-grad.do"),
    ("화학공학교육과_notice",      "http://cnucee.cnu.ac.kr/cnucee/community/notice.do"),
    ("화학공학교육과_scholarship", "http://cnucee.cnu.ac.kr/cnucee/community/scholarship.do"),
    # 환경공학과
    ("환경공학과_career",          "http://envi.cnu.ac.kr/envi/board/career.do"),
    ("환경공학과_freeboard",       "http://envi.cnu.ac.kr/envi/board/freeboard.do"),
    ("환경공학과_gallery",         "http://envi.cnu.ac.kr/envi/board/gallery.do"),
    ("환경공학과_notice-grad",     "http://envi.cnu.ac.kr/envi/board/notice-grad.do"),
    ("환경공학과_notice",          "http://envi.cnu.ac.kr/envi/board/notice.do"),
    ("환경공학과_scholarship",     "http://envi.cnu.ac.kr/envi/board/scholarship.do"),
    # 환경소재공학과
    ("환경소재공학과_career",      "https://wood.cnu.ac.kr/wood/board/career.do"),
    ("환경소재공학과_gallery",     "https://wood.cnu.ac.kr/wood/board/gallery.do"),
    ("환경소재공학과_notice",      "https://wood.cnu.ac.kr/wood/board/notice.do"),
    ("환경소재공학과_notice_grad", "https://wood.cnu.ac.kr/wood/board/notice_grad.do"),
    # 심리학과
    ("심리학과_freeboard",         "https://psychology.cnu.ac.kr/cnupsy/board/freeboard.do"),
    ("심리학과_gallery",           "https://psychology.cnu.ac.kr/cnupsy/board/gallery.do"),
    ("심리학과_notice-grad",       "https://psychology.cnu.ac.kr/cnupsy/board/notice-grad.do"),
    ("심리학과_notice",            "https://psychology.cnu.ac.kr/cnupsy/board/notice.do"),
    ("심리학과_scholarship",       "https://psychology.cnu.ac.kr/cnupsy/board/scholarship.do"),
    # 언론정보학과
    ("언론정보학과_freeboard",     "https://comm.cnu.ac.kr/comm/board/freeboard.do"),
    ("언론정보학과_gallery",       "https://comm.cnu.ac.kr/comm/board/gallery.do"),
    ("언론정보학과_notice-grad",   "https://comm.cnu.ac.kr/comm/board/notice-grad.do"),
    ("언론정보학과_notice",        "https://comm.cnu.ac.kr/comm/board/notice.do"),
    ("언론정보학과_scholarship",   "https://comm.cnu.ac.kr/comm/board/scholarship.do"),
    # 전기전자통신공학교육과
    ("전기전자통신공학교육과_career",   "https://eedu.cnu.ac.kr/eedu/board/career.do"),
    ("전기전자통신공학교육과_freeboard","https://eedu.cnu.ac.kr/eedu/board/freeboard.do"),
    ("전기전자통신공학교육과_notice-grad","https://eedu.cnu.ac.kr/eedu/board/notice-grad.do"),
    ("전기전자통신공학교육과_notice",   "https://eedu.cnu.ac.kr/eedu/board/notice.do"),
    ("전기전자통신공학교육과_scholarship","https://eedu.cnu.ac.kr/eedu/board/scholarship.do"),
    # 체육교육과
    ("체육교육과_employment",      "http://sportsedu.cnu.ac.kr/sportsedu/community/employment.do"),
    ("체육교육과_gallery",         "http://sportsedu.cnu.ac.kr/sportsedu/community/gallery.do"),
    ("체육교육과_news",            "http://sportsedu.cnu.ac.kr/sportsedu/community/news.do"),
    ("체육교육과_notice",          "http://sportsedu.cnu.ac.kr/sportsedu/community/notice.do"),
    ("체육교육과_qna",             "http://sportsedu.cnu.ac.kr/sportsedu/community/qna.do"),
    ("체육교육과_scholarship",     "http://sportsedu.cnu.ac.kr/sportsedu/community/scholarship.do"),
    # 항공우주공학과
    ("항공우주공학과_career",      "http://aero.cnu.ac.kr/aero/board/career.do"),
    ("항공우주공학과_freeboard",   "http://aero.cnu.ac.kr/aero/board/freeboard.do"),
    ("항공우주공학과_gallery",     "http://aero.cnu.ac.kr/aero/board/gallery.do"),
    ("항공우주공학과_notice-grad", "http://aero.cnu.ac.kr/aero/board/notice-grad.do"),
    ("항공우주공학과_notice",      "http://aero.cnu.ac.kr/aero/board/notice.do"),
    ("항공우주공학과_scholarship", "http://aero.cnu.ac.kr/aero/board/scholarship.do"),
    # 식물자원학과
    ("식물자원학과_notice",        "https://crop.cnu.ac.kr/crop/board/notice.do"),
    ("식물자원학과_notice_grad",   "https://crop.cnu.ac.kr/crop/board/notice_grad.do"),
    # 식품공학과
    ("식품공학과_career",          "http://fst.cnu.ac.kr/fst/board/career.do"),
    ("식품공학과_dataroom",        "http://fst.cnu.ac.kr/fst/board/dataroom.do"),
    ("식품공학과_gallery",         "http://fst.cnu.ac.kr/fst/board/gallery.do"),
    ("식품공학과_job",             "http://fst.cnu.ac.kr/fst/board/job.do"),
    ("식품공학과_notice",          "http://fst.cnu.ac.kr/fst/board/notice.do"),
    ("식품공학과_notice_grad",     "http://fst.cnu.ac.kr/fst/board/notice_grad.do"),
    ("식품공학과_seminar",         "http://fst.cnu.ac.kr/fst/board/seminar.do"),
    # 농업경제학과
    ("농업경제학과_news",          "https://agrieco.cnu.ac.kr/agrieco/board/news.do"),
    ("농업경제학과_notice",        "https://agrieco.cnu.ac.kr/agrieco/board/notice.do"),
    ("농업경제학과_notice_grad",   "https://agrieco.cnu.ac.kr/agrieco/board/notice_grad.do"),
    # 컴퓨터인공지능학부
    ("컴퓨터인공지능학부_bachelor","https://computer.cnu.ac.kr/computer/notice/bachelor.do"),
    ("컴퓨터인공지능학부_notice",  "https://computer.cnu.ac.kr/computer/notice/notice.do"),
    ("컴퓨터인공지능학부_job",     "https://computer.cnu.ac.kr/computer/notice/job.do"),
    ("컴퓨터인공지능학부_cse",     "https://computer.cnu.ac.kr/computer/community/cse.do"),
    ("컴퓨터인공지능학부_career",  "https://computer.cnu.ac.kr/computer/community/career.do"),
    ("컴퓨터인공지능학부_project", "https://computer.cnu.ac.kr/computer/community/project.do"),
]


# ── targets.py 파일 읽기 ─────────────────────────────────────────────────────
with open("crawler/targets.py", encoding="utf-8") as f:
    content = f.read()

import ast, re

# 기존 CRAWL_TARGETS 파싱
exec_globals = {}
exec(content, exec_globals)
old_targets = exec_globals["CRAWL_TARGETS"]

# 제거 대상 필터링
kept = [t for t in old_targets if not should_remove(t["url"])]

# 신규 항목 중 이미 있는 URL 제외
existing_urls = {t["url"] for t in kept}
new_entries = [
    {"name": name, "url": url, "max_pages": exec_globals["DEPARTMENT_MAX_PAGES"]}
    for name, url in NEW_DEPT_NOTICES
    if url not in existing_urls
]

print(f"기존: {len(old_targets)}개")
print(f"제거: {len(old_targets) - len(kept)}개 (낡은 cem.cnu.ac.kr 등)")
print(f"유지: {len(kept)}개")
print(f"신규: {len(new_entries)}개")
print(f"합계: {len(kept) + len(new_entries)}개")

# ── 새 파일 생성 ─────────────────────────────────────────────────────────────
# 기존 "발견된 공지"와 "학과별 공지사항" 섹션 외 항목들 파악
# → 마지막 나무위키 섹션 앞에 새 섹션 삽입

lines_out = []
lines_out.append("DEFAULT_MAX_PAGES = 500")
lines_out.append("COLLEGE_MAX_PAGES = 200")
lines_out.append("DEPARTMENT_MAX_PAGES = 50")
lines_out.append("")
lines_out.append("# (name, url, max_pages)")
lines_out.append("# max_pages: -1 → DEFAULT_MAX_PAGES 사용")
lines_out.append("CRAWL_TARGETS = [")

# 섹션 구분을 위해 원본 파일 구조 파악
# kept 항목을 원본 순서대로 섹션별로 출력
# 원본 파일에서 섹션 주석 추출
section_pattern = re.compile(r'^\s+# ── .+')
target_sections: list[tuple[str | None, list]] = []  # (section_comment, [entries])

# 원본 targets를 섹션별로 그룹화
current_section = None
current_entries = []
orig_lines = content.splitlines()

url_to_entry = {t["url"]: t for t in old_targets}
kept_urls = {t["url"] for t in kept}

i = 0
for line in orig_lines:
    if section_pattern.match(line):
        if current_entries or current_section:
            target_sections.append((current_section, current_entries))
        current_section = line
        current_entries = []
    elif '{"name":' in line and '"url":' in line:
        # URL 추출
        m = re.search(r'"url":\s*"([^"]+)"', line)
        if m:
            url = m.group(1)
            if url in kept_urls:
                current_entries.append(url)

if current_section or current_entries:
    target_sections.append((current_section, current_entries))

# 섹션 출력
for section_comment, entry_urls in target_sections:
    if not entry_urls and section_comment and "발견된 공지" in section_comment:
        continue  # 빈 섹션 스킵
    if section_comment:
        lines_out.append(section_comment)
    for url in entry_urls:
        t = url_to_entry[url]
        name = t["name"]
        mp = t["max_pages"]
        if isinstance(mp, int):
            mp_str = str(mp)
        else:
            mp_str = str(mp)
        # max_pages 값을 상수명으로 복원
        if mp_str == "200":
            mp_str = "COLLEGE_MAX_PAGES"
        elif mp_str == "50":
            mp_str = "DEPARTMENT_MAX_PAGES"
        elif mp_str == "-1":
            mp_str = "-1"
        elif mp_str == "1":
            mp_str = "1"
        elif mp_str == "500":
            mp_str = "DEFAULT_MAX_PAGES"
        lines_out.append(f'    {{"name": "{name}", "url": "{url}", "max_pages": {mp_str}}},')

# 신규 섹션
lines_out.append("")
lines_out.append("    # ── 신규 학과 공지사항 (독립 서브도메인) ────────────────────────────────")
prev_dept = None
for entry in new_entries:
    dept = entry["name"].split("_")[0]
    if dept != prev_dept:
        lines_out.append(f"    # {dept}")
        prev_dept = dept
    lines_out.append(f'    {{"name": "{entry["name"]}", "url": "{entry["url"]}", "max_pages": DEPARTMENT_MAX_PAGES}},')

lines_out.append("]")

new_content = "\n".join(lines_out) + "\n"

with open("crawler/targets.py", "w", encoding="utf-8") as f:
    f.write(new_content)

print("\ncrawler/targets.py 업데이트 완료")
