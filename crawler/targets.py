DEFAULT_MAX_PAGES = 500
COLLEGE_MAX_PAGES = 50
DEPARTMENT_MAX_PAGES = 10

# (name, url, max_pages)
# max_pages: -1 → DEFAULT_MAX_PAGES 사용
CRAWL_TARGETS = [
    # ── 포털 ─────────────────────────────────────────────────────────────────
    {"name": "포털메인",            "url": "https://plus.cnu.ac.kr/html/kr/",                                                "max_pages": -1},

    # ── 단과대학 ─────────────────────────────────────────────────────────────
    {"name": "인문대학",            "url": "https://human.cnu.ac.kr/",                                                       "max_pages": COLLEGE_MAX_PAGES},
    {"name": "사회과학대학",         "url": "https://socialscience.cnu.ac.kr/",                                               "max_pages": COLLEGE_MAX_PAGES},
    {"name": "자연과학대학",         "url": "https://cns.cnu.ac.kr/",                                                         "max_pages": COLLEGE_MAX_PAGES},
    {"name": "경상대학",            "url": "https://cem.cnu.ac.kr/",                                                         "max_pages": COLLEGE_MAX_PAGES},
    {"name": "공과대학",            "url": "https://eng.cnu.ac.kr/",                                                         "max_pages": COLLEGE_MAX_PAGES},
    {"name": "농업생명과학대학",      "url": "https://cals.cnu.ac.kr/",                                                        "max_pages": COLLEGE_MAX_PAGES},
    {"name": "약학대학",            "url": "https://pharm.cnu.ac.kr/",                                                       "max_pages": COLLEGE_MAX_PAGES},
    {"name": "의과대학",            "url": "https://medicine.cnu.ac.kr/",                                                    "max_pages": COLLEGE_MAX_PAGES},
    {"name": "생활과학대학",         "url": "https://homeco.cnu.ac.kr/",                                                      "max_pages": COLLEGE_MAX_PAGES},
    {"name": "예술대학",            "url": "https://art.cnu.ac.kr/",                                                         "max_pages": COLLEGE_MAX_PAGES},
    {"name": "수의과대학",           "url": "https://vetmed.cnu.ac.kr/",                                                      "max_pages": COLLEGE_MAX_PAGES},
    {"name": "사범대학",            "url": "https://edu.cnu.ac.kr/",                                                         "max_pages": COLLEGE_MAX_PAGES},
    {"name": "간호대학",            "url": "https://nursing.cnu.ac.kr/",                                                     "max_pages": COLLEGE_MAX_PAGES},
    {"name": "생명시스템과학대학",    "url": "https://cbb.cnu.ac.kr/",                                                         "max_pages": COLLEGE_MAX_PAGES},
    {"name": "창의융합대학",         "url": "https://creative.cnu.ac.kr/",                                                    "max_pages": COLLEGE_MAX_PAGES},
    {"name": "지식융합학부",         "url": "https://liberalarts.cnu.ac.kr/",                                                 "max_pages": COLLEGE_MAX_PAGES},
    {"name": "국가안보융합학부",      "url": "https://soins.cnu.ac.kr/",                                                       "max_pages": COLLEGE_MAX_PAGES},
    {"name": "국제학부",            "url": "https://cnusis.cnu.ac.kr/",                                                      "max_pages": COLLEGE_MAX_PAGES},
    {"name": "기술경영건설학부",      "url": "https://stmc.cnu.ac.kr/",                                                        "max_pages": COLLEGE_MAX_PAGES},

    # ── 인문대학 학과 ─────────────────────────────────────────────────────────
    {"name": "국어국문학과",         "url": "https://human.cnu.ac.kr/human/major/kor01.do",                                   "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "영어영문학과",         "url": "https://human.cnu.ac.kr/human/major/eng01.do",                                   "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "독어독문학과",         "url": "https://human.cnu.ac.kr/human/major/ger01.do",                                   "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "불어불문학과",         "url": "https://human.cnu.ac.kr/human/major/fre01.do",                                   "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "중어중문학과",         "url": "https://human.cnu.ac.kr/human/major/chi01.do",                                   "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "일어일문학과",         "url": "https://human.cnu.ac.kr/human/major/jpn01.do",                                   "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "한문학과",            "url": "https://human.cnu.ac.kr/human/major/chinese01.do",                               "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "사학과",              "url": "https://human.cnu.ac.kr/human/major/history01.do",                               "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "국사학과",            "url": "https://human.cnu.ac.kr/human/major/kor_history01.do",                           "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "철학과",              "url": "https://human.cnu.ac.kr/human/major/philosophy01.do",                            "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "고고학과",            "url": "https://human.cnu.ac.kr/human/major/archeology01.do",                            "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "언어학과",            "url": "https://human.cnu.ac.kr/human/major/lang01.do",                                  "max_pages": DEPARTMENT_MAX_PAGES},

    # ── 사회과학대학 학과 ─────────────────────────────────────────────────────
    {"name": "사회학과",            "url": "https://socialscience.cnu.ac.kr/socsci/department/socio.do",                     "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "문헌정보학과",         "url": "https://socialscience.cnu.ac.kr/socsci/department/munhun.do",                    "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "심리학과",            "url": "https://socialscience.cnu.ac.kr/socsci/department/cnupsy.do",                    "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "언론정보학과",         "url": "https://socialscience.cnu.ac.kr/socsci/department/comm.do",                      "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "사회복지학과",         "url": "https://socialscience.cnu.ac.kr/socsci/department/welfare.do",                   "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "행정학부",            "url": "https://socialscience.cnu.ac.kr/socsci/department/cnupa.do",                     "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "정치외교학과",         "url": "https://socialscience.cnu.ac.kr/socsci/department/politics.do",                  "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "도시자치융합학과",      "url": "https://socialscience.cnu.ac.kr/socsci/department/autonomy.do",                  "max_pages": DEPARTMENT_MAX_PAGES},

    # ── 자연과학대학 학과 ─────────────────────────────────────────────────────
    {"name": "수학과",              "url": "https://cns.cnu.ac.kr/cns/department/les01.do",                                  "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "정보통계학과",         "url": "https://cns.cnu.ac.kr/cns/department/les02.do",                                  "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "물리학과",            "url": "https://cns.cnu.ac.kr/cns/department/les03.do",                                  "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "천문우주과학과",        "url": "https://cns.cnu.ac.kr/cns/department/les04.do",                                  "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "화학과",              "url": "https://cns.cnu.ac.kr/cns/department/les05.do",                                  "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "생화학과",            "url": "https://cns.cnu.ac.kr/cns/department/les06.do",                                  "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "지질환경과학과",        "url": "https://cns.cnu.ac.kr/cns/department/les07.do",                                  "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "해양환경과학과",        "url": "https://cns.cnu.ac.kr/cns/department/les08.do",                                  "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "스포츠과학과",         "url": "https://cns.cnu.ac.kr/cns/department/les09.do",                                  "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "무용학과",            "url": "https://cns.cnu.ac.kr/cns/department/les10.do",                                  "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "반도체융합학과",        "url": "https://cns.cnu.ac.kr/cns/department/les11.do",                                  "max_pages": DEPARTMENT_MAX_PAGES},

    # ── 경상대학 학과 ─────────────────────────────────────────────────────────
    {"name": "경제학과",            "url": "https://cem.cnu.ac.kr/economic",                                                 "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "경영학부",            "url": "https://cem.cnu.ac.kr/biz",                                                      "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "무역학과",            "url": "https://cem.cnu.ac.kr/trade",                                                    "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "아시아비즈니스국제학과", "url": "https://cem.cnu.ac.kr/asia",                                                     "max_pages": DEPARTMENT_MAX_PAGES},

    # ── 공과대학 학과 ─────────────────────────────────────────────────────────
    {"name": "건축학과",            "url": "https://eng.cnu.ac.kr/eng/department/archi.do",                                  "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "건축공학과",           "url": "https://eng.cnu.ac.kr/eng/department/archieng.do",                               "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "토목공학과",           "url": "https://eng.cnu.ac.kr/eng/department/civil.do",                                  "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "환경공학과",           "url": "https://eng.cnu.ac.kr/eng/department/envior.do",                                 "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "기계공학부",           "url": "https://eng.cnu.ac.kr/eng/department/mechanical.do",                             "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "메카트로닉스공학과",    "url": "https://eng.cnu.ac.kr/eng/department/mechatronics.do",                           "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "선박해양공학과",        "url": "https://eng.cnu.ac.kr/eng/department/oceanarchi.do",                             "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "항공우주공학과",        "url": "https://eng.cnu.ac.kr/eng/department/aerospace.do",                              "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "신소재공학과",         "url": "https://eng.cnu.ac.kr/eng/department/materials.do",                              "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "유기재료공학과",        "url": "https://eng.cnu.ac.kr/eng/department/organmaterials.do",                         "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "응용화학공학과",        "url": "https://eng.cnu.ac.kr/eng/department/appchemistry.do",                           "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "전기공학과",           "url": "https://eng.cnu.ac.kr/eng/department/electrical.do",                             "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "전자공학과",           "url": "https://eng.cnu.ac.kr/eng/department/electronics.do",                            "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "전파정보통신공학과",    "url": "https://eng.cnu.ac.kr/eng/department/radioinfo.do",                              "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "컴퓨터인공지능학부",    "url": "https://eng.cnu.ac.kr/eng/department/computerconverge.do",                       "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "스마트시티건축공학과",  "url": "https://eng.cnu.ac.kr/eng/department/smartcity.do",                              "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "자율운항시스템공학과",  "url": "https://eng.cnu.ac.kr/eng/department/autovehicle.do",                            "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "에너지공학과",         "url": "https://eng.cnu.ac.kr/eng/department/energy.do",                                 "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "정보통신융합학부",      "url": "https://eng.cnu.ac.kr/eng/department/info.do",                                   "max_pages": DEPARTMENT_MAX_PAGES},

    # ── 농업생명과학대학 학과 ─────────────────────────────────────────────────
    {"name": "식물자원학과",         "url": "https://cals.cnu.ac.kr/cals/part/crop.do",                                      "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "원예학과",            "url": "https://cals.cnu.ac.kr/cals/part/horti.do",                                     "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "산림환경자원학과",      "url": "https://cals.cnu.ac.kr/cals/part/forest.do",                                    "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "환경소재공학과",        "url": "https://cals.cnu.ac.kr/cals/part/wood.do",                                      "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "동물자원생명과학과",    "url": "https://cals.cnu.ac.kr/cals/part/ani-res.do",                                   "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "동물바이오시스템과학과", "url": "https://cals.cnu.ac.kr/cals/part/ani-bio.do",                                   "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "응용생물학과",         "url": "https://cals.cnu.ac.kr/cals/part/abio.do",                                      "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "생물환경화학과",        "url": "https://cals.cnu.ac.kr/cals/part/bec.do",                                       "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "식품공학과",           "url": "https://cals.cnu.ac.kr/cals/part/fst.do",                                       "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "지역환경토목학과",      "url": "https://cals.cnu.ac.kr/cals/part/are.do",                                       "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "스마트농업시스템기계공학과", "url": "https://cals.cnu.ac.kr/cals/part/bme.do",                                  "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "농업경제학과",         "url": "https://cals.cnu.ac.kr/cals/part/agrieco.do",                                   "max_pages": DEPARTMENT_MAX_PAGES},

    # ── 생활과학대학 학과 (독립 서브도메인) ──────────────────────────────────
    {"name": "소비자학과",           "url": "https://cli.cnu.ac.kr/",                                                        "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "식품영양학과",         "url": "http://fdnutri.cnu.ac.kr/",                                                     "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "의류학과",            "url": "http://cloth.cnu.ac.kr/",                                                       "max_pages": DEPARTMENT_MAX_PAGES},

    # ── 예술대학 학과 (독립 서브도메인) ──────────────────────────────────────
    {"name": "음악과",              "url": "https://music.cnu.ac.kr/",                                                      "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "관현악과",            "url": "https://orch.cnu.ac.kr/",                                                       "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "회화과",              "url": "https://fineart.cnu.ac.kr/",                                                    "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "조소과",              "url": "https://sculpture.cnu.ac.kr/",                                                  "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "디자인창의학과",        "url": "https://design.cnu.ac.kr/",                                                     "max_pages": DEPARTMENT_MAX_PAGES},

    # ── 사범대학 학과 ─────────────────────────────────────────────────────────
    {"name": "국어교육과",           "url": "https://edu.cnu.ac.kr/edu/edu/korean.do",                                       "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "영어교육과",           "url": "https://edu.cnu.ac.kr/edu/edu/english.do",                                      "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "교육학과",            "url": "https://edu.cnu.ac.kr/edu/edu/education.do",                                    "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "체육교육과",           "url": "https://edu.cnu.ac.kr/edu/edu/sportsedu.do",                                    "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "수학교육과",           "url": "https://edu.cnu.ac.kr/edu/edu/mathedu.do",                                      "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "기술교육과",           "url": "https://edu.cnu.ac.kr/edu/edu/techedu.do",                                      "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "건설공학교육과",        "url": "https://edu.cnu.ac.kr/edu/edu/conedu.do",                                       "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "기계공학교육과",        "url": "https://edu.cnu.ac.kr/edu/edu/mmee.do",                                         "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "전기전자통신공학교육과", "url": "https://edu.cnu.ac.kr/edu/edu/eedu.do",                                         "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "화학공학교육과",        "url": "https://edu.cnu.ac.kr/edu/edu/cnucee.do",                                       "max_pages": DEPARTMENT_MAX_PAGES},

    # ── 생명시스템과학대학 학과 ───────────────────────────────────────────────
    {"name": "생물과학과",           "url": "https://cbb.cnu.ac.kr/biology",                                                 "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "미생물분자생명과학과",  "url": "https://cbb.cnu.ac.kr/micro",                                                   "max_pages": DEPARTMENT_MAX_PAGES},
    {"name": "생명정보융합학과",      "url": "https://dcbi.cnu.ac.kr/",                                                       "max_pages": DEPARTMENT_MAX_PAGES},
]
