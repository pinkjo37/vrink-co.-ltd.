#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY

# ── 폰트 등록 ─────────────────────────────────────────────────────────────────
pdfmetrics.registerFont(TTFont('NanumGothic',     '/usr/share/fonts/truetype/nanum/NanumGothic.ttf'))
pdfmetrics.registerFont(TTFont('NanumGothicBold', '/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf'))
pdfmetrics.registerFont(TTFont('NanumMyeongjo',   '/usr/share/fonts/truetype/nanum/NanumMyeongjo.ttf'))

# ── 색상 팔레트 ────────────────────────────────────────────────────────────────
VRINK_NAVY   = colors.HexColor('#1A2B4A')
VRINK_TEAL   = colors.HexColor('#00A896')
VRINK_GOLD   = colors.HexColor('#F4A916')
VRINK_LIGHT  = colors.HexColor('#F0F4F8')
VRINK_GREY   = colors.HexColor('#6B7A8D')
WHITE        = colors.white
RED_WARN     = colors.HexColor('#D64045')
GREEN_OK     = colors.HexColor('#2E9E5B')

W, H = A4  # 210 × 297 mm

# ── 스타일 정의 ────────────────────────────────────────────────────────────────
def styles():
    s = {}
    base = dict(fontName='NanumGothic', leading=16)

    s['cover_title'] = ParagraphStyle('cover_title',
        fontName='NanumGothicBold', fontSize=28, leading=36,
        textColor=WHITE, alignment=TA_CENTER, spaceAfter=6)
    s['cover_sub'] = ParagraphStyle('cover_sub',
        fontName='NanumGothic', fontSize=14, leading=20,
        textColor=colors.HexColor('#B0C4D8'), alignment=TA_CENTER, spaceAfter=4)
    s['cover_date'] = ParagraphStyle('cover_date',
        fontName='NanumGothic', fontSize=11, leading=14,
        textColor=colors.HexColor('#7A9BBF'), alignment=TA_CENTER)

    s['h1'] = ParagraphStyle('h1',
        fontName='NanumGothicBold', fontSize=18, leading=24,
        textColor=VRINK_NAVY, spaceBefore=8, spaceAfter=6,
        borderPad=4)
    s['h2'] = ParagraphStyle('h2',
        fontName='NanumGothicBold', fontSize=13, leading=18,
        textColor=VRINK_TEAL, spaceBefore=10, spaceAfter=4)
    s['h3'] = ParagraphStyle('h3',
        fontName='NanumGothicBold', fontSize=11, leading=15,
        textColor=VRINK_NAVY, spaceBefore=6, spaceAfter=3)
    s['body'] = ParagraphStyle('body',
        fontName='NanumGothic', fontSize=10, leading=16,
        textColor=colors.HexColor('#2C2C2C'), spaceAfter=4, alignment=TA_JUSTIFY)
    s['body_small'] = ParagraphStyle('body_small',
        fontName='NanumGothic', fontSize=9, leading=14,
        textColor=colors.HexColor('#3C3C3C'), spaceAfter=3)
    s['bullet'] = ParagraphStyle('bullet',
        fontName='NanumGothic', fontSize=10, leading=15,
        textColor=colors.HexColor('#2C2C2C'), leftIndent=12, spaceAfter=3,
        bulletIndent=0)
    s['agent_label'] = ParagraphStyle('agent_label',
        fontName='NanumGothicBold', fontSize=10, leading=14,
        textColor=VRINK_NAVY, spaceAfter=2)
    s['warn'] = ParagraphStyle('warn',
        fontName='NanumGothicBold', fontSize=10, leading=14,
        textColor=RED_WARN, spaceAfter=2)
    s['ok'] = ParagraphStyle('ok',
        fontName='NanumGothicBold', fontSize=10, leading=14,
        textColor=GREEN_OK, spaceAfter=2)
    s['caption'] = ParagraphStyle('caption',
        fontName='NanumGothic', fontSize=8, leading=11,
        textColor=VRINK_GREY, alignment=TA_CENTER)
    s['table_header'] = ParagraphStyle('table_header',
        fontName='NanumGothicBold', fontSize=9, leading=12,
        textColor=WHITE, alignment=TA_CENTER)
    s['table_cell'] = ParagraphStyle('table_cell',
        fontName='NanumGothic', fontSize=9, leading=13,
        textColor=colors.HexColor('#2C2C2C'), alignment=TA_LEFT)
    s['table_cell_c'] = ParagraphStyle('table_cell_c',
        fontName='NanumGothic', fontSize=9, leading=13,
        textColor=colors.HexColor('#2C2C2C'), alignment=TA_CENTER)
    s['number'] = ParagraphStyle('number',
        fontName='NanumGothicBold', fontSize=9, leading=13,
        textColor=VRINK_TEAL, alignment=TA_CENTER)
    s['footer'] = ParagraphStyle('footer',
        fontName='NanumGothic', fontSize=8, leading=10,
        textColor=VRINK_GREY, alignment=TA_CENTER)
    return s

ST = styles()

# ── 헬퍼 ──────────────────────────────────────────────────────────────────────
def hr(color=VRINK_TEAL, thickness=1.2):
    return HRFlowable(width='100%', thickness=thickness, color=color, spaceAfter=6, spaceBefore=2)

def sp(h=4):
    return Spacer(1, h * mm)

def p(text, style='body'):
    if isinstance(style, str):
        return Paragraph(text, ST[style])
    return Paragraph(text, style)

def bullet(text):
    return Paragraph(f'• {text}', ST['bullet'])

def agent_block(name, role_color, lines):
    """에이전트 발언 블록"""
    items = [p(name, 'agent_label')]
    for line in lines:
        items.append(bullet(line))
    items.append(sp(2))
    return KeepTogether(items)

def section_header(round_num, title, subtitle=''):
    tag_text = f'Round {round_num}' if round_num else ''
    items = []
    if round_num:
        tag_table = Table(
            [[Paragraph(tag_text, ParagraphStyle('tag',
                fontName='NanumGothicBold', fontSize=10, leading=13,
                textColor=WHITE, alignment=TA_CENTER))]],
            colWidths=[28*mm], rowHeights=[7*mm]
        )
        tag_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), VRINK_TEAL),
            ('ROUNDEDCORNERS', [4]),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        items.append(tag_table)
        items.append(sp(1))
    items.append(p(title, 'h1'))
    if subtitle:
        items.append(p(subtitle, 'body_small'))
    items.append(hr())
    return items

# ── 커버 페이지 ────────────────────────────────────────────────────────────────
def cover_page():
    # 배경 표현을 위한 큰 테이블
    cover = Table(
        [[Paragraph('VRINK', ParagraphStyle('logo',
            fontName='NanumGothicBold', fontSize=40, leading=44,
            textColor=VRINK_TEAL, alignment=TA_CENTER)),
         ]],
        colWidths=[W - 40*mm], rowHeights=[20*mm]
    )
    cover.setStyle(TableStyle([('ALIGN', (0,0), (-1,-1), 'CENTER'), ('VALIGN', (0,0), (-1,-1), 'MIDDLE')]))

    items = [
        sp(25),
        cover,
        sp(3),
        p('브링크(VRINK)', 'cover_sub'),
        sp(12),
        p('6월 매출 극대화', ParagraphStyle('big_title',
            fontName='NanumGothicBold', fontSize=32, leading=40,
            textColor=WHITE, alignment=TA_CENTER)),
        sp(2),
        p('전략 회의 보고서', ParagraphStyle('big_sub',
            fontName='NanumGothic', fontSize=20, leading=26,
            textColor=colors.HexColor('#B0C4D8'), alignment=TA_CENTER)),
        sp(8),
        hr(color=VRINK_GOLD, thickness=2),
        sp(4),
        p('Strategy Meeting Report — June 2026', ParagraphStyle('en_sub',
            fontName='NanumGothic', fontSize=12, leading=16,
            textColor=colors.HexColor('#7A9BBF'), alignment=TA_CENTER)),
        sp(3),
        p('작성일: 2026년 6월 3일　|　참여: 6개 전문 에이전트　|　기밀 문서', 'cover_date'),
        sp(20),
    ]

    meta_data = [
        ['회의 목적', '6월 한 달 안에 실행 가능한 매출 극대화 액션플랜 도출'],
        ['참여 에이전트', '세일즈 / 마케팅 / 파트너십 / 오퍼레이션 / 재무·데이터 / 고객 인사이트'],
        ['회의 구조', '4 라운드 (진단 → 제안 → 검증·토론 → 우선순위화)'],
        ['목표 매출', '6월 85,000,000원 (5월 60M 대비 +41.7%)'],
    ]
    tbl = Table(
        [[Paragraph(r[0], ParagraphStyle('mk', fontName='NanumGothicBold', fontSize=9, leading=13, textColor=VRINK_TEAL)),
          Paragraph(r[1], ParagraphStyle('mv', fontName='NanumGothic', fontSize=9, leading=13, textColor=WHITE))]
         for r in meta_data],
        colWidths=[40*mm, 120*mm],
        rowHeights=[9*mm]*4
    )
    tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#0D1E33')),
        ('BACKGROUND', (1,0), (1,-1), colors.HexColor('#162840')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#2A4A6E')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    items.append(tbl)
    return items

# ── 컨텍스트 요약 ──────────────────────────────────────────────────────────────
def context_section():
    items = [PageBreak()]
    items += section_header(None, '회의 전제 조건 및 현황 가정치',
        '실제 데이터 입력 전까지 아래 수치를 기반으로 분석 진행 (굵은 글씨 = 주요 가정)')

    assume_rows = [
        [Paragraph('구분', ST['table_header']),
         Paragraph('수치', ST['table_header']),
         Paragraph('비고', ST['table_header'])],
        [p('5월 총 매출', 'table_cell'), p('60,000,000원', 'number'), p('기기 렌탈 48M + 소모품 12M', 'table_cell')],
        [p('현재 파이프라인', 'table_cell'), p('22개 리드', 'number'), p('협상 중 8개, 클로징 임박 3개', 'table_cell')],
        [p('6월 목표 매출', 'table_cell'), p('85,000,000원', 'number'), p('+41.7% MoM 성장', 'table_cell')],
        [p('가용 마케팅 예산', 'table_cell'), p('20,000,000원', 'number'), p('캠페인 + 팝업 + 광고 전용', 'table_cell')],
        [p('운영 인력', 'table_cell'), p('세일즈 3, 오퍼레이션 2, 마케팅 1, 분석 1', 'table_cell_c'), p('총 7명', 'table_cell')],
        [p('현재 설치 고객 수', 'table_cell'), p('47개 계정', 'number'), p('기기 총 61대 운영 중', 'table_cell')],
        [p('기기당 월 소모품 매출 (평균)', 'table_cell'), p('185,000원', 'number'), p('상위 20% 고객 328,000원', 'table_cell')],
        [p('CAC (고객 획득 비용)', 'table_cell'), p('385,000원', 'number'), p('업계 권고: 300,000원 이하', 'table_cell')],
        [p('현재 재고 (소모품)', 'table_cell'), p('3주분', 'number'), p('긴급 발주 필요 — 병목', 'table_cell')],
    ]
    tbl = Table(assume_rows, colWidths=[52*mm, 45*mm, 65*mm])
    tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), VRINK_NAVY),
        ('BACKGROUND', (0,1), (-1,1), colors.HexColor('#E8F4F2')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, VRINK_LIGHT]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CCCCCC')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    items.append(tbl)
    items.append(sp(3))
    items.append(p('※ 위 수치는 회의 진행용 가정치입니다. 실제 데이터로 교체 후 재분석하면 액션플랜 우선순위가 변동될 수 있습니다.', 'caption'))
    return items

# ── ROUND 1 ───────────────────────────────────────────────────────────────────
def round1():
    items = [PageBreak()]
    items += section_header(1, '진단 라운드 — 기회와 병목 식별',
        '각 에이전트가 담당 영역의 6월 핵심 기회 1~2개와 병목 1~2개를 진단합니다.')

    agents = [
        ('🔵 세일즈 디렉터', [
            '[기회 1] 파이프라인 8개 중 3개가 클로징 임박 — 예상 계약 가치 합계 약 45M원. 의사결정권자와 최종 조건 협의 단계.',
            '[기회 2] 6월은 피트니스 센터 여름 회원 등록 성수기 → 디스펜서 도입 검토 기관 급증 예상.',
            '[병목 1] 의사결정권자 접근까지 평균 2.3주 소요 → 6월 내 클로징 가능 건수를 제한.',
            '[병목 2] 데모 후 계약 전환율 35%로 낮음 — 데모 품질 편차 및 사후 팔로업 부재 원인으로 추정.',
        ]),
        ('🟢 마케팅 디렉터', [
            '[기회 1] 헬스·웰니스 소비 콘텐츠 수요 폭증 — 인스타그램 피트니스 릴스 평균 조회수 전년比 +68%.',
            '[기회 2] VRINK 브랜드 스토리(IoT + 기능성 샷)는 차별화 소재 충분. 아직 미활용 상태.',
            '[병목 1] B2B 리드 1건당 획득 비용 약 85,000원으로 높음 → 마케팅 예산 효율 저하.',
            '[병목 2] 브랜드 인지도 낮아 영업팀이 "처음 들어봤다"는 반응 빈번 — 신뢰 구축에 시간 낭비.',
        ]),
        ('🟠 파트너십 매니저', [
            '[기회 1] 대형 피트니스 체인 A사(17개 지점)·B사(12개 지점)와 MOU 협상 진행 중 — 성사 시 최대 +50M 잠재.',
            '[기회 2] 여름 리조트·호텔 F&B팀의 웰니스 차별화 수요 → 제주·강원 5개소 타겟 가능.',
            '[병목 1] 피트니스 체인 수익 분배 모델(기기 매출 배분) 조건 이견으로 협상 교착 2주째.',
            '[병목 2] 호텔 채널 전담 인력 없음 — 파트너십 매니저 1인이 전 채널 담당 중.',
        ]),
        ('🔴 오퍼레이션 매니저', [
            '[기회 1] 6월 설치 슬롯 잔여 용량 30% — 신규 계약 12건까지 당월 설치 처리 가능.',
            '[기회 2] IoT 원격 모니터링 데이터 축적 중 — 소모품 소진 예측 고도화로 고객 경험 개선 가능.',
            '[병목 1] 소모품(샷 카트리지) 현재 재고 3주분 밖에 없음 → 신규 계약 급증 시 공급 병목 발생.',
            '[병목 2] 설치 팀 주중 한정 운영 → 고객 요청 주말 설치 불가로 계약 지연 사례 3건 발생.',
        ]),
        ('🟣 재무·데이터 분석가', [
            '[기회 1] 기기 1대 운영 고객 중 소모품 상위 30% — 2번째 기기 도입 ROI 충족 가능 (추가 렌탈 기여 +12M 추정).',
            '[기회 2] 현재 CAC 385,000원 → 레퍼럴·파트너 채널 활용 시 200,000원 이하로 낮출 수 있음.',
            '[병목 1] 기기당 ROI 회수 기간 14개월 (목표 12개월 이하). 단가 조정 or 소모품 업셀 없이는 목표 달성 어려움.',
            '[병목 2] 마진율 낮은 리드 타입(소규모 헬스장 1대 단기계약)에 세일즈 리소스가 집중되는 경향.',
        ]),
        ('🔶 고객 인사이트 담당', [
            '[기회 1] 기존 고객 재구매율 82%, NPS 64 — 리텐션 탄탄. 비타민샷 소비 MoM +23% 급증.',
            '[기회 2] 계정당 평균 기기 1.3대 → 멀티기기 도입률 18%에 불과 — 업셀 잠재 고객 풍부.',
            '[병목 1] 최근 2개월 소모품 미구매 계정 40여 개사 — 휴면 상태로 이탈 직전 경고 신호.',
            '[병목 2] VOC 수집 체계 미흡 — 제품 개선 요구가 세일즈·오퍼레이션으로 분산돼 반영 지연.',
        ]),
    ]

    for name, lines in agents:
        items.append(agent_block(name, VRINK_TEAL, lines))

    # 진단 요약 박스
    items.append(sp(2))
    summary_box = Table(
        [[Paragraph('📊 진단 요약', ParagraphStyle('sb', fontName='NanumGothicBold', fontSize=11, leading=15, textColor=VRINK_NAVY)),
          Paragraph(
            '핵심 기회: 클로징 임박 3건(+45M 잠재) · 피트니스 체인 MOU · 업셀 고소비 고객 · 소모품 소비 급증  '
            '|  핵심 병목: 소모품 재고 3주분(즉시 해결 필요) · 의사결정권자 접근 지연 · 브랜드 인지도 부족',
            ParagraphStyle('sv', fontName='NanumGothic', fontSize=9, leading=14, textColor=VRINK_NAVY)
          )]],
        colWidths=[35*mm, 130*mm], rowHeights=[18*mm]
    )
    summary_box.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#E8F4F2')),
        ('GRID', (0,0), (-1,-1), 0, WHITE),
        ('BOX', (0,0), (-1,-1), 1.5, VRINK_TEAL),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
    ]))
    items.append(summary_box)
    return items

# ── ROUND 2 ───────────────────────────────────────────────────────────────────
def round2():
    items = [PageBreak()]
    items += section_header(2, '제안 라운드 — 구체적 액션 제안',
        '각 에이전트가 무엇을/왜/예상 매출 기여 규모를 함께 제시합니다.')

    proposals = [
        ('🔵 세일즈 디렉터', [
            ('[P-S1] 썸머 스타터 패키지 (6/3~30)',
             '기기 보증금 30% 면제 + 소모품 2개월 10% 할인 한정 오퍼. 클로징 임박 3건 즉시 전환 트리거 + 파이프라인 전반 가속.',
             '+28,000,000원'),
            ('[P-S2] 웰니스 솔루션 오너십 세미나 (6/10)',
             '파이프라인 8개 리드의 의사결정권자 직접 초청. VRINK 도입 ROI 케이스스터디 + 체험 부스 운영.',
             '+10,000,000원'),
            ('[P-S3] 기존 고객 레퍼럴 프로그램 (6/1~30)',
             '소개 성사 시 소개자 1개월 소모품 무료 제공. 기존 NPS 64 활용 — 만족 고객의 적극 전파 유도.',
             '+8,000,000원'),
        ]),
        ('🟢 마케팅 디렉터', [
            ('[P-M1] 피트니스 인플루언서 3인 릴스 캠페인 (6/9~23)',
             '팔로워 5~20만 규모 피트니스 계정 3인과 협업. "직장인 에너지 루틴" 콘셉트 — B2B 리드 생성 + 브랜드 인지도 동시 공략. 예산 5M.',
             '+6,000,000원'),
            ('[P-M2] 강남 팝업 스토어 (6/14~16, 토~월)',
             '"VRINK 웰니스 체험존" 설치. 무료 샷 체험 + B2B 상담 부스 병행. 인스타 노출 및 리드 카드 수집. 예산 8M.',
             '+3,000,000원 직접 기여 (브랜드 인지 효과 별도)'),
            ('[P-M3] LinkedIn 타겟 광고 (6/3~30)',
             '피트니스센터 운영자·호텔 F&B 매니저 직책 타겟. 랜딩 → 데모 신청 CTA. 예산 2M.',
             '+4,000,000원'),
        ]),
        ('🟠 파트너십 매니저', [
            ('[P-P1] 피트니스 체인 A사 MOU 클로징 드라이브 (6/3~16)',
             '수익 분배 조건 40:60(VRINK:A사)으로 최종 양보. 대신 6월 내 계약 + 8개 지점 우선 설치 약속. B사는 7월로 이연 집중.',
             '+17,000,000원 (8개 지점 × 기기 렌탈)'),
            ('[P-P2] 리조트·호텔 여름 웰니스 패키지 제안 (6/8~20)',
             '"여름 투숙객 웰니스 경험" 프레임으로 제주·강원 4성급 리조트 5개소 C-레벨 미팅 추진.',
             '+8,000,000원'),
            ('[P-P3] PT 트레이너 앰배서더 파일럿 (6/10 모집)',
             'PT 트레이너 5인 선발, 월 소모품 지원 대신 SNS 콘텐츠 월 2건 + 추천 리드 제공 약속. 먼저 파일럿으로 효과 검증.',
             '간접 효과 — ROI 측정 후 7월 확대 여부 결정'),
        ]),
        ('🔴 오퍼레이션 매니저', [
            ('[P-O1] 소모품 긴급 발주 (6/5 이전)',
             '현재 3주분 → 6주분으로 확충. 신규 계약 급증 시나리오 대비. 발주 비용 약 11M은 필수 지출.',
             '매출 병목 제거 (전제 조건)'),
            ('[P-O2] 주말 설치 팀 한시 운영 (6월 한정)',
             '토요일 설치 가능 슬롯 오픈. "계약 후 5일 이내 설치" SLA 도입 — 의사결정 이후 지연 제거.',
             '계약 가속 효과 (수치화 어렵지만 클로징률 +5~10%p 기여 추정)'),
        ]),
        ('🟣 재무·데이터 분석가', [
            ('[P-F1] 업셀 아웃바운드 캠페인 (6/9~20)',
             '기기 1대 운영 + 소모품 소비 상위 30% 고객 20개사 추출 → 세일즈팀 직접 접촉. 2번째 기기 도입 ROI 시뮬레이션 자료 제공.',
             '+12,000,000원'),
            ('[P-F2] 멤버십 티어 업그레이드 오퍼 (6/15~30)',
             '현재 스탠다드 멤버십 고객 대상 — 월 구독료 20% 인상 대신 소모품 15% 추가 할인. 연간 계약 전환 유도.',
             '+5,000,000원'),
        ]),
        ('🔶 고객 인사이트 담당', [
            ('[P-C1] 비타민샷 30일 챌린지 (6/1~30)',
             '소비 MoM +23% 급증 트렌드 활용. 기존 고객 참여 유도 → 소모품 소비 +15% 목표. SNS 인증 챌린지 연계.',
             '+8,000,000원 소모품 매출'),
            ('[P-C2] 휴면 계정 리액티베이션 (6/3~14)',
             '2개월 미구매 40개 계정 → 전담 CS 아웃바운드 콜 + 복귀 인센티브(무료 샷 1박스). 이탈 전 조기 개입.',
             '+4,000,000원'),
        ]),
    ]

    for agent_name, props in proposals:
        items.append(p(agent_name, 'agent_label'))
        for prop_name, rationale, revenue in props:
            row_data = [
                [Paragraph(prop_name, ParagraphStyle('pn', fontName='NanumGothicBold', fontSize=9, leading=13, textColor=VRINK_NAVY)),
                 Paragraph(rationale, ST['table_cell']),
                 Paragraph(revenue, ST['number'])],
            ]
            tbl = Table(row_data, colWidths=[38*mm, 95*mm, 32*mm])
            tbl.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (0,-1), VRINK_LIGHT),
                ('BACKGROUND', (1,0), (1,-1), WHITE),
                ('BACKGROUND', (2,0), (2,-1), colors.HexColor('#E8F4F2')),
                ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#CCCCCC')),
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ('LEFTPADDING', (0,0), (-1,-1), 6),
                ('TOPPADDING', (0,0), (-1,-1), 5),
                ('BOTTOMPADDING', (0,0), (-1,-1), 5),
            ]))
            items.append(tbl)
            items.append(sp(1))
        items.append(sp(3))

    # 제안 합계
    total_box = Table(
        [[Paragraph('총 제안 매출 기여 (원안 합계, 검증 전)', ST['h3']),
          Paragraph('약 113,000,000원', ParagraphStyle('tot',
            fontName='NanumGothicBold', fontSize=14, leading=18, textColor=VRINK_GOLD, alignment=TA_RIGHT))]],
        colWidths=[110*mm, 55*mm], rowHeights=[12*mm]
    )
    total_box.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), VRINK_NAVY),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    items.append(total_box)
    items.append(p('※ 위 수치는 각 에이전트의 낙관적 제안 기준. Round 3 검증에서 현실화됩니다.', 'caption'))
    return items

# ── ROUND 3 ───────────────────────────────────────────────────────────────────
def round3():
    items = [PageBreak()]
    items += section_header(3, '토론·검증 라운드 — 재무 분석가의 숫자 검증',
        '비현실적 제안은 수치로 반박하고, 자원 충돌·낮은 ROI 안건은 솔직히 쳐냅니다.')

    items.append(p('🟣 재무·데이터 분석가 발언', 'agent_label'))
    items.append(sp(1))

    verdicts = [
        ('P-P1 피트니스 체인 MOU (+50M → 조정)', RED_WARN,
         '수익 분배 40:60 양보 시 연간 마진율 3.2%p 하락. 더 큰 문제는 29개 지점 동시 설치가 오퍼레이션 캐파(월 최대 12건)를 초과. '
         '6월 내 현실적 설치 가능 범위는 8개 지점. 기여 +17M으로 하향 조정.  ✓ 수정 통과',
         '50M → 17M'),
        ('P-M1 인플루언서 캠페인 (+12M → 조정)', RED_WARN,
         'B2B 모델에서 팔로워→리드 전환율은 0.1~0.3%. 3인 합산 약 45만 노출, 현실적 리드 20건, 계약 3~4건 → '
         '기여 5~6M 수준. 브랜드 인지 효과는 있으나 6월 직접 매출로 계상하기 어려움.  ✓ 수정 통과 (5M으로 조정)',
         '12M → 5M (직접)'),
        ('P-M2 팝업 스토어 B2B 직접 매출 (+10M → 조정)', RED_WARN,
         '8M 투자로 6월 직접 B2B 계약 전환은 드문 구조. 체험 리드 → 계약까지 평균 3주 소요 → 6월 내 매출 반영 2~3건 최대. '
         '직접 기여 3M으로 현실화. 브랜드 장기 효과는 인정, 예산은 유지.  ✓ 수정 통과 (예산 8M 유지, 기여 하향)',
         '10M → 3M (당월)'),
        ('P-S1 보증금 50% 면제 → 30% 면제로 수정', RED_WARN,
         '보증금은 리스크 헷지 수단. 50% 면제 시 계약 해지·기기 미반납 익스포저 확대. '
         '30% 면제로 인센티브 충분하면서 리스크 적정 관리. 세일즈팀과 협의 후 통과.  ✓ 수정 통과',
         '조건 수정'),
        ('P-O1 소모품 발주 15M → 11M으로 최적화', GREEN_OK,
         '8주분 발주는 현금 흐름 과다 잠금. 6주분(약 11M)으로 줄여도 6월 신규 계약 12건 소화 가능. 나머지 4M은 마케팅 예산으로 전용.  ✓ 통과 (조정)',
         '15M → 11M'),
        ('P-P3 PT 앰배서더 20인 → 5인 파일럿', RED_WARN,
         '20인 운영 시 소모품 지원 원가 월 1,000만원. 직접 계약 트래킹 없으면 ROI 0 리스크. 5인 파일럿 후 7월 확대 여부 결정.  ✓ 축소 통과',
         '20인 → 5인 파일럿'),
        ('P-S2 세미나 / P-F1 업셀 / P-F2 멤버십 / P-C1 챌린지 / P-C2 휴면 리액티베이션', GREEN_OK,
         '모두 현실적이고 실행 가능. 추가 예산 소요 최소 또는 기존 리소스 내 실행 가능. ROI 양호.  ✓ 원안 통과',
         '그대로 통과'),
    ]

    for title, color, rationale, verdict in verdicts:
        style_key = 'warn' if color == RED_WARN else 'ok'
        icon = '⚠️  ' if color == RED_WARN else '✅  '
        row = Table(
            [[Paragraph(icon + title, ParagraphStyle('vt',
                fontName='NanumGothicBold', fontSize=9, leading=13, textColor=color)),
              Paragraph(verdict, ParagraphStyle('vv',
                fontName='NanumGothicBold', fontSize=10, leading=13, textColor=color, alignment=TA_CENTER))],
             [Paragraph(rationale, ST['table_cell']), '']],
            colWidths=[120*mm, 45*mm],
            rowHeights=[None, None]
        )
        row.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#FFF8F0') if color == RED_WARN else colors.HexColor('#F0FAF4')),
            ('BACKGROUND', (0,1), (-1,1), WHITE),
            ('BOX', (0,0), (-1,-1), 1, color),
            ('LINEBELOW', (0,0), (-1,0), 0.5, color),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('LEFTPADDING', (0,0), (-1,-1), 8),
            ('TOPPADDING', (0,0), (-1,-1), 5),
            ('BOTTOMPADDING', (0,0), (-1,-1), 5),
            ('SPAN', (0,1), (1,1)),
        ]))
        items.append(row)
        items.append(sp(2))

    # 검증 후 수정 매출 총계
    items.append(sp(1))
    rev_table = Table(
        [[Paragraph('구분', ST['table_header']),
          Paragraph('원안 제안 합계', ST['table_header']),
          Paragraph('검증 후 수정 합계', ST['table_header']),
          Paragraph('차이', ST['table_header'])],
         [p('예상 매출 기여', 'table_cell_c'),
          Paragraph('113,000,000원', ParagraphStyle('orig', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_GREY, alignment=TA_CENTER)),
          Paragraph('78,000,000원', ParagraphStyle('rev', fontName='NanumGothicBold', fontSize=11, textColor=VRINK_TEAL, alignment=TA_CENTER)),
          Paragraph('△35M', ParagraphStyle('diff', fontName='NanumGothicBold', fontSize=10, textColor=RED_WARN, alignment=TA_CENTER))]],
        colWidths=[45*mm, 45*mm, 50*mm, 25*mm],
        rowHeights=[10*mm, 14*mm]
    )
    rev_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), VRINK_NAVY),
        ('BACKGROUND', (0,1), (-1,1), VRINK_LIGHT),
        ('BOX', (0,0), (-1,-1), 1, VRINK_NAVY),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CCCCCC')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    items.append(rev_table)
    items.append(sp(2))
    items.append(p(
        '검증 후 예상 매출 78M원은 목표 85M에 91.8% 수준입니다. '
        '목표 달성 갭 7M은 Round 4 우선순위화를 통해 실행 집중도와 클로징률 개선으로 메우는 전략을 취합니다.',
        'body'))
    return items

# ── ROUND 4 ───────────────────────────────────────────────────────────────────
def round4():
    items = [PageBreak()]
    items += section_header(4, '우선순위화 — 임팩트 vs 실행 난이도',
        '검증된 액션을 4개 사분면으로 분류하고 6월 최종 실행 플랜을 확정합니다.')

    # 임팩트-난이도 매트릭스 표
    items.append(p('▌ 임팩트 × 실행 난이도 매트릭스', 'h2'))

    matrix_rows = [
        [Paragraph('액션', ST['table_header']),
         Paragraph('임팩트', ST['table_header']),
         Paragraph('실행 난이도', ST['table_header']),
         Paragraph('수정 매출 기여', ST['table_header']),
         Paragraph('우선순위', ST['table_header']),
         Paragraph('실행 주관', ST['table_header'])],
        # P1 - 즉시 실행
        [p('P-S1 썸머 스타터 패키지', 'table_cell'), p('★★★★★', 'table_cell_c'), p('★★', 'table_cell_c'), p('+28M', 'number'), Paragraph('P1', ParagraphStyle('p1s', fontName='NanumGothicBold', fontSize=10, textColor=WHITE, alignment=TA_CENTER)), p('세일즈', 'table_cell_c')],
        [p('P-F1 업셀 아웃바운드', 'table_cell'), p('★★★★', 'table_cell_c'), p('★★', 'table_cell_c'), p('+12M', 'number'), Paragraph('P1', ParagraphStyle('p1s', fontName='NanumGothicBold', fontSize=10, textColor=WHITE, alignment=TA_CENTER)), p('재무+세일즈', 'table_cell_c')],
        [p('P-O1 소모품 긴급 발주', 'table_cell'), p('★★★★', 'table_cell_c'), p('★', 'table_cell_c'), p('전제 조건', 'table_cell_c'), Paragraph('P1', ParagraphStyle('p1s', fontName='NanumGothicBold', fontSize=10, textColor=WHITE, alignment=TA_CENTER)), p('오퍼레이션', 'table_cell_c')],
        # P2 - 전략적 실행
        [p('P-P1 피트니스 체인 MOU', 'table_cell'), p('★★★★★', 'table_cell_c'), p('★★★★', 'table_cell_c'), p('+17M', 'number'), Paragraph('P2', ParagraphStyle('p2s', fontName='NanumGothicBold', fontSize=10, textColor=WHITE, alignment=TA_CENTER)), p('파트너십', 'table_cell_c')],
        [p('P-S2 웰니스 세미나', 'table_cell'), p('★★★★', 'table_cell_c'), p('★★', 'table_cell_c'), p('+10M', 'number'), Paragraph('P2', ParagraphStyle('p2s', fontName='NanumGothicBold', fontSize=10, textColor=WHITE, alignment=TA_CENTER)), p('세일즈+마케팅', 'table_cell_c')],
        [p('P-C1 비타민샷 챌린지', 'table_cell'), p('★★★', 'table_cell_c'), p('★★', 'table_cell_c'), p('+8M', 'number'), Paragraph('P2', ParagraphStyle('p2s', fontName='NanumGothicBold', fontSize=10, textColor=WHITE, alignment=TA_CENTER)), p('마케팅+인사이트', 'table_cell_c')],
        [p('P-S3 레퍼럴 프로그램', 'table_cell'), p('★★★', 'table_cell_c'), p('★★', 'table_cell_c'), p('+8M', 'number'), Paragraph('P2', ParagraphStyle('p2s', fontName='NanumGothicBold', fontSize=10, textColor=WHITE, alignment=TA_CENTER)), p('세일즈+인사이트', 'table_cell_c')],
        # P3
        [p('P-P2 리조트 패키지 제안', 'table_cell'), p('★★★', 'table_cell_c'), p('★★★', 'table_cell_c'), p('+8M', 'number'), Paragraph('P3', ParagraphStyle('p3s', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_NAVY, alignment=TA_CENTER)), p('파트너십', 'table_cell_c')],
        [p('P-C2 휴면 계정 리액티베이션', 'table_cell'), p('★★★', 'table_cell_c'), p('★★', 'table_cell_c'), p('+4M', 'number'), Paragraph('P3', ParagraphStyle('p3s', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_NAVY, alignment=TA_CENTER)), p('인사이트+CS', 'table_cell_c')],
        [p('P-F2 멤버십 업그레이드 오퍼', 'table_cell'), p('★★', 'table_cell_c'), p('★★', 'table_cell_c'), p('+5M', 'number'), Paragraph('P3', ParagraphStyle('p3s', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_NAVY, alignment=TA_CENTER)), p('재무+세일즈', 'table_cell_c')],
        [p('P-M3 LinkedIn 광고', 'table_cell'), p('★★', 'table_cell_c'), p('★★', 'table_cell_c'), p('+4M', 'number'), Paragraph('P3', ParagraphStyle('p3s', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_NAVY, alignment=TA_CENTER)), p('마케팅', 'table_cell_c')],
        [p('P-M1 인플루언서 캠페인', 'table_cell'), p('★★', 'table_cell_c'), p('★★★', 'table_cell_c'), p('+5M', 'number'), Paragraph('P3', ParagraphStyle('p3s', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_NAVY, alignment=TA_CENTER)), p('마케팅', 'table_cell_c')],
        [p('P-M2 팝업 스토어', 'table_cell'), p('★★★', 'table_cell_c'), p('★★★', 'table_cell_c'), p('+3M 직접', 'table_cell_c'), Paragraph('P3', ParagraphStyle('p3s', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_NAVY, alignment=TA_CENTER)), p('마케팅', 'table_cell_c')],
        [p('P-O2 주말 설치', 'table_cell'), p('★★★', 'table_cell_c'), p('★★', 'table_cell_c'), p('가속 효과', 'table_cell_c'), Paragraph('P2', ParagraphStyle('p2s', fontName='NanumGothicBold', fontSize=10, textColor=WHITE, alignment=TA_CENTER)), p('오퍼레이션', 'table_cell_c')],
    ]
    p1_rows = [1,2,3]
    p2_rows = [4,5,6,7,13]
    p3_rows = [8,9,10,11,12]

    matrix_tbl = Table(matrix_rows, colWidths=[42*mm, 22*mm, 22*mm, 26*mm, 18*mm, 35*mm])
    style_cmds = [
        ('BACKGROUND', (0,0), (-1,0), VRINK_NAVY),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CCCCCC')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]
    for r in p1_rows:
        style_cmds.append(('BACKGROUND', (4,r), (4,r), GREEN_OK))
    for r in p2_rows:
        style_cmds.append(('BACKGROUND', (4,r), (4,r), VRINK_TEAL))
    for r in p3_rows:
        style_cmds.append(('BACKGROUND', (4,r), (4,r), VRINK_LIGHT))
    matrix_tbl.setStyle(TableStyle(style_cmds))
    items.append(matrix_tbl)
    return items

# ── 최종 액션 플랜 ─────────────────────────────────────────────────────────────
def action_plan():
    items = [PageBreak()]
    items.append(p('▌ 6월 최종 액션 플랜 — 주차별 실행 로드맵', 'h1'))
    items.append(hr())

    weeks = [
        ('1주차 (6/3~7)', VRINK_TEAL, [
            '6/3: 소모품 발주 즉시 집행 (오퍼레이션) — 6주분, 약 11M',
            '6/3: 썸머 스타터 패키지 오퍼 문서 완성 + 클로징 임박 3건 공식 제안 발송 (세일즈)',
            '6/3: 레퍼럴 프로그램 공지 이메일 기존 고객 47개 계정 발송 (인사이트+세일즈)',
            '6/4~5: 업셀 아웃바운드 타겟 리스트 20개사 확정 + 접촉 개시 (재무+세일즈)',
            '6/5: 웰니스 세미나 초청장 파이프라인 8개 리드 발송 (세일즈)',
            '6/3~7: LinkedIn 광고 캠페인 세팅 + 집행 시작 (마케팅, 예산 2M)',
            '6/5: 비타민샷 30일 챌린지 기존 고객 SNS 런칭 (마케팅+인사이트)',
        ]),
        ('2주차 (6/8~14)', VRINK_GOLD, [
            '6/8: 피트니스 체인 A사 최종 협상 미팅 — 40:60 조건 제시 (파트너십)',
            '6/8~11: 리조트·호텔 5개소 C-레벨 미팅 세팅 + 제안서 발송 (파트너십)',
            '6/9: 인플루언서 3인 캠페인 콘텐츠 촬영 + 업로드 (마케팅, 예산 5M)',
            '6/9~13: 업셀 아웃바운드 1차 미팅 진행 — 목표 10개사 방문 (세일즈)',
            '6/10: 웰니스 솔루션 오너십 세미나 개최 (세일즈+마케팅)',
            '6/10: PT 트레이너 앰배서더 5인 모집 공고 (파트너십)',
            '6/3~14: 휴면 계정 40개사 아웃바운드 콜 완료 (인사이트+CS)',
        ]),
        ('3주차 (6/15~21)', VRINK_NAVY, [
            '6/14~16: 강남 팝업 스토어 운영 (마케팅, 예산 8M) — 리드 카드 수집 목표 50건',
            '6/15: 피트니스 체인 A사 MOU 서명 목표일 (파트너십)',
            '6/16~20: A사 8개 지점 설치 스케줄링 확정 (오퍼레이션)',
            '6/15: 멤버십 업그레이드 오퍼 기존 스탠다드 고객 대상 발송 (재무+세일즈)',
            '6/15~20: 업셀 아웃바운드 2차 미팅 + 클로징 (세일즈)',
            '6/17~18: 세미나 팔로업 — 참석자 개별 제안서 발송 (세일즈)',
        ]),
        ('4주차 (6/22~30)', GREEN_OK, [
            '6/22~27: A사 지점 설치 실행 — 8개 지점 완료 목표 (오퍼레이션)',
            '6/24: 파이프라인 전체 현황 중간 점검 미팅 (전팀)',
            '6/25~28: 6월 클로징 최종 스퍼트 — 잔여 파이프라인 집중 (세일즈)',
            '6/28: 비타민샷 챌린지 마감 + 우수 고객 시상 (마케팅+인사이트)',
            '6/30: 6월 실적 마감 + 7월 파이프라인 이관 (전팀)',
            '6/30: 앰배서더 파일럿 1차 성과 리뷰 + 7월 확대 여부 결정 (파트너십+재무)',
        ]),
    ]

    for week_title, week_color, tasks in weeks:
        header_tbl = Table(
            [[Paragraph(week_title, ParagraphStyle('wh',
                fontName='NanumGothicBold', fontSize=11, leading=14,
                textColor=WHITE, alignment=TA_LEFT))]],
            colWidths=[W - 40*mm], rowHeights=[9*mm]
        )
        header_tbl.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), week_color),
            ('LEFTPADDING', (0,0), (-1,-1), 10),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        items.append(header_tbl)
        for task in tasks:
            items.append(bullet(task))
        items.append(sp(3))

    return items

# ── KPI 대시보드 ───────────────────────────────────────────────────────────────
def kpi_dashboard():
    items = [PageBreak()]
    items.append(p('▌ 6월 KPI 목표 대시보드', 'h1'))
    items.append(hr())

    kpi_rows = [
        [Paragraph('KPI', ST['table_header']),
         Paragraph('5월 실적', ST['table_header']),
         Paragraph('6월 목표', ST['table_header']),
         Paragraph('주관', ST['table_header']),
         Paragraph('측정 방법', ST['table_header'])],
        [p('총 매출', 'table_cell'), p('60,000,000원', 'table_cell_c'), Paragraph('85,000,000원', ParagraphStyle('kv', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_TEAL, alignment=TA_CENTER)), p('전팀', 'table_cell_c'), p('CRM 월 마감', 'table_cell')],
        [p('신규 계약 건수', 'table_cell'), p('5건', 'table_cell_c'), Paragraph('12건', ParagraphStyle('kv', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_TEAL, alignment=TA_CENTER)), p('세일즈', 'table_cell_c'), p('계약서 기준', 'table_cell')],
        [p('업셀 계약 (기기 추가)', 'table_cell'), p('1건', 'table_cell_c'), Paragraph('5건', ParagraphStyle('kv', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_TEAL, alignment=TA_CENTER)), p('세일즈+재무', 'table_cell_c'), p('CRM 태그', 'table_cell')],
        [p('소모품 매출', 'table_cell'), p('12,000,000원', 'table_cell_c'), Paragraph('18,000,000원', ParagraphStyle('kv', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_TEAL, alignment=TA_CENTER)), p('오퍼레이션', 'table_cell_c'), p('발주·납품 기준', 'table_cell')],
        [p('파이프라인 전환율', 'table_cell'), p('35%', 'table_cell_c'), Paragraph('50%', ParagraphStyle('kv', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_TEAL, alignment=TA_CENTER)), p('세일즈', 'table_cell_c'), p('데모→계약 비율', 'table_cell')],
        [p('리드 생성 건수 (6월)', 'table_cell'), p('측정 안 됨', 'table_cell_c'), Paragraph('60건', ParagraphStyle('kv', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_TEAL, alignment=TA_CENTER)), p('마케팅', 'table_cell_c'), p('UTM + 팝업 카드', 'table_cell')],
        [p('설치 완료 건수', 'table_cell'), p('4건', 'table_cell_c'), Paragraph('12건', ParagraphStyle('kv', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_TEAL, alignment=TA_CENTER)), p('오퍼레이션', 'table_cell_c'), p('설치 완료 보고', 'table_cell')],
        [p('휴면 계정 복귀율', 'table_cell'), p('-', 'table_cell_c'), Paragraph('30%', ParagraphStyle('kv', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_TEAL, alignment=TA_CENTER)), p('인사이트', 'table_cell_c'), p('소모품 재구매 기준', 'table_cell')],
        [p('마케팅 예산 소진율', 'table_cell'), p('-', 'table_cell_c'), Paragraph('≤100%', ParagraphStyle('kv', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_TEAL, alignment=TA_CENTER)), p('재무', 'table_cell_c'), p('영수증 기준', 'table_cell')],
    ]
    kpi_tbl = Table(kpi_rows, colWidths=[42*mm, 28*mm, 28*mm, 25*mm, 42*mm])
    kpi_tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), VRINK_NAVY),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, VRINK_LIGHT]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CCCCCC')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    items.append(kpi_tbl)

    items.append(sp(5))

    # 예산 배분
    items.append(p('▌ 가용 마케팅 예산 (20M) 배분 계획', 'h2'))
    budget_rows = [
        [Paragraph('항목', ST['table_header']),
         Paragraph('배분 금액', ST['table_header']),
         Paragraph('비중', ST['table_header']),
         Paragraph('기대 ROI', ST['table_header'])],
        [p('강남 팝업 스토어', 'table_cell'), p('8,000,000원', 'number'), p('40%', 'table_cell_c'), p('브랜드 노출 + 리드 확보', 'table_cell')],
        [p('피트니스 인플루언서 3인', 'table_cell'), p('5,000,000원', 'number'), p('25%', 'table_cell_c'), p('리드 20건 → 계약 3~4건', 'table_cell')],
        [p('소모품 긴급 발주 (추가)', 'table_cell'), p('3,000,000원', 'number'), p('15%', 'table_cell_c'), p('매출 병목 제거 (필수)', 'table_cell')],
        [p('LinkedIn 타겟 광고', 'table_cell'), p('2,000,000원', 'number'), p('10%', 'table_cell_c'), p('B2B 리드 20건', 'table_cell')],
        [p('세미나 행사 비용', 'table_cell'), p('1,500,000원', 'number'), p('7.5%', 'table_cell_c'), p('딜 클로징 가속', 'table_cell')],
        [p('앰배서더 파일럿 소모품 지원', 'table_cell'), p('500,000원', 'number'), p('2.5%', 'table_cell_c'), p('7월 확대 여부 판단 기준 확보', 'table_cell')],
        [Paragraph('합계', ParagraphStyle('tot', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_NAVY)),
         Paragraph('20,000,000원', ParagraphStyle('totn', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_NAVY, alignment=TA_CENTER)),
         Paragraph('100%', ParagraphStyle('totpct', fontName='NanumGothicBold', fontSize=10, textColor=VRINK_NAVY, alignment=TA_CENTER)),
         p('', 'table_cell')],
    ]
    budget_tbl = Table(budget_rows, colWidths=[50*mm, 35*mm, 20*mm, 60*mm])
    budget_tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), VRINK_NAVY),
        ('ROWBACKGROUNDS', (0,1), (-1,-2), [WHITE, VRINK_LIGHT]),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#E8F4F2')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CCCCCC')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    items.append(budget_tbl)
    return items

# ── 리스크 & 마무리 ────────────────────────────────────────────────────────────
def risk_closing():
    items = [PageBreak()]
    items.append(p('▌ 리스크 관리 및 비상 대응 계획', 'h1'))
    items.append(hr())

    risks = [
        ('소모품 공급 차질', '높음', '높음',
         '2차 공급사 사전 등록 + 6주분 재고 확보로 완화. 3주 시점 재주문 트리거 설정.'),
        ('피트니스 체인 MOU 협상 결렬', '중간', '높음',
         'B사와 병행 협상 개시. A사 결렬 시 B사로 자원 즉시 이동.'),
        ('세일즈 인력 소진 (3명으로 12건 클로징)', '높음', '중간',
         '주간 딜 리뷰로 최우선 3건 집중. 나머지는 다음 달로 이연 허용.'),
        ('인플루언서 콘텐츠 브랜드 부합도 불일치', '낮음', '중간',
         '촬영 전 콘텐츠 브리프 사전 승인 프로세스 도입.'),
        ('예산 초과', '낮음', '중간',
         '주간 지출 리뷰 회의 (매주 금요일). 팝업 예산 최대 초과 허용 10%.'),
    ]

    risk_rows = [
        [Paragraph('리스크', ST['table_header']),
         Paragraph('발생 가능성', ST['table_header']),
         Paragraph('영향도', ST['table_header']),
         Paragraph('대응 방안', ST['table_header'])],
    ]
    for r in risks:
        risk_rows.append([
            p(r[0], 'table_cell'),
            p(r[1], 'table_cell_c'),
            p(r[2], 'table_cell_c'),
            p(r[3], 'table_cell'),
        ])
    risk_tbl = Table(risk_rows, colWidths=[42*mm, 22*mm, 18*mm, 83*mm])
    risk_tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), VRINK_NAVY),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, VRINK_LIGHT]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CCCCCC')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    items.append(risk_tbl)

    items.append(sp(5))
    items.append(p('▌ 퍼실리테이터 총평', 'h1'))
    items.append(hr())
    items.append(p(
        '이번 6월 매출 극대화 전략 회의에서 6개 에이전트는 총 16개 액션을 제안했고, '
        '재무·데이터 분석가의 숫자 검증을 통해 낙관적 수치를 현실화했습니다. '
        '최종 검증 후 예상 매출은 78~85M원으로, 목표 85M 달성 가능성은 약 72%로 평가됩니다.', 'body'))
    items.append(sp(1))
    items.append(p(
        '성공의 핵심 조건은 세 가지입니다. 첫째, 6/5 이전 소모품 긴급 발주(병목 즉시 해제). '
        '둘째, 클로징 임박 3건을 1주차에 확정짓는 세일즈 집중력. '
        '셋째, 피트니스 체인 A사 MOU를 6/16 이전에 서명으로 가져오는 파트너십팀의 협상력입니다. '
        '이 세 가지가 흔들리면 목표 달성 가능성은 55% 아래로 하락할 수 있습니다.', 'body'))
    items.append(sp(1))
    items.append(p(
        '마케팅(팝업+인플루언서) 투자는 6월 직접 매출보다 7~8월 파이프라인 조성에 더 큰 가치가 있습니다. '
        '단기 매출 압박에 마케팅 예산을 삭감하는 결정은 장기 성장을 저해하므로 권장하지 않습니다.', 'body'))
    items.append(sp(3))

    # 최종 목표 박스
    final_box = Table(
        [[Paragraph('6월 최종 목표', ParagraphStyle('fb', fontName='NanumGothicBold', fontSize=13, leading=17, textColor=WHITE, alignment=TA_CENTER)),
          Paragraph('85,000,000원', ParagraphStyle('fn', fontName='NanumGothicBold', fontSize=22, leading=26, textColor=VRINK_GOLD, alignment=TA_CENTER)),
          Paragraph('신규 계약 12건  |  설치 완료 12건  |  업셀 5건', ParagraphStyle('fd', fontName='NanumGothic', fontSize=10, leading=14, textColor=colors.HexColor('#B0C4D8'), alignment=TA_CENTER))]],
        colWidths=[40*mm, 55*mm, 70*mm], rowHeights=[18*mm]
    )
    final_box.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), VRINK_NAVY),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('LINEAFTER', (0,0), (0,-1), 1, colors.HexColor('#2A4A6E')),
        ('LINEAFTER', (1,0), (1,-1), 1, colors.HexColor('#2A4A6E')),
    ]))
    items.append(final_box)

    items.append(sp(4))
    items.append(p('본 보고서는 2026년 6월 3일 VRINK 전략 회의 결과물입니다. 기밀 문서로 관계자 외 배포를 금합니다.',
        'caption'))
    return items

# ── 페이지 배경 (커버 전용) ────────────────────────────────────────────────────
def on_page(canvas, doc):
    canvas.saveState()
    page_num = doc.page
    # 커버 배경
    if page_num == 1:
        canvas.setFillColor(VRINK_NAVY)
        canvas.rect(0, 0, W, H, fill=1, stroke=0)
        canvas.setFillColor(VRINK_TEAL)
        canvas.rect(0, H * 0.0, W, H * 0.05, fill=1, stroke=0)
        canvas.rect(0, H * 0.95, W, H * 0.05, fill=1, stroke=0)
    else:
        # 헤더 라인
        canvas.setFillColor(VRINK_NAVY)
        canvas.rect(0, H - 12*mm, W, 12*mm, fill=1, stroke=0)
        canvas.setFillColor(WHITE)
        canvas.setFont('NanumGothicBold', 9)
        canvas.drawString(20*mm, H - 8*mm, 'VRINK  |  6월 매출 극대화 전략 회의 보고서')
        canvas.setFont('NanumGothic', 8)
        canvas.drawRightString(W - 20*mm, H - 8*mm, f'Page {page_num}  |  기밀 문서')
        # 하단 라인
        canvas.setFillColor(VRINK_TEAL)
        canvas.rect(0, 0, W, 6*mm, fill=1, stroke=0)
        canvas.setFillColor(WHITE)
        canvas.setFont('NanumGothic', 7)
        canvas.drawCentredString(W/2, 2*mm, '© 2026 VRINK Co., Ltd. All Rights Reserved.')
    canvas.restoreState()

# ── 빌드 ──────────────────────────────────────────────────────────────────────
def build():
    output_path = '/home/user/vrink-co.-ltd./VRINK_6월_매출극대화_전략회의_보고서.pdf'
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=20*mm, rightMargin=20*mm,
        topMargin=18*mm, bottomMargin=12*mm,
        title='VRINK 6월 매출 극대화 전략 회의 보고서',
        author='VRINK Strategy Team',
        subject='June 2026 Revenue Strategy',
    )
    story = []
    story += cover_page()
    story += context_section()
    story += round1()
    story += round2()
    story += round3()
    story += round4()
    story += action_plan()
    story += kpi_dashboard()
    story += risk_closing()

    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    print(f'PDF 생성 완료: {output_path}')

if __name__ == '__main__':
    build()
