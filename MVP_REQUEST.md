# Nasdaq Top 50 Research Memo Codex Plugin MVP

## 사용자 요청 원문

나스닥 상위 50개 미국 주식을 대상으로, 티커 1개를 입력하면 yfinance 기반으로 가격 데이터, 기술적 지표, 핵심 재무 요약, 최근 뉴스 3-5개를 수집하고 Codex가 간단 투자 리서치 메모를 작성하는 Codex 플러그인 MVP를 구현한다.

범위는 고정 티커 리스트 기반으로 하며, 매수/매도 추천은 하지 않고 의사결정 보조용 분석으로만 작성한다.

## MVP 목적

이 프로젝트는 Codex Desktop에서 사용할 수 있는 로컬 Codex Plugin MVP이다. 사용자는 지원되는 티커 1개를 입력하고, 플러그인은 yfinance 데이터를 바탕으로 Markdown 리서치 메모와 JSON 구조화 데이터를 생성한다.

## 주요 기능

- 단일 티커 CLI 입력
- 고정 whitelist 기반 티커 검증
- yfinance 기반 가격 데이터 수집
- 기술적 지표 계산
  - 20일 이동평균
  - 50일 이동평균
  - RSI
  - 최근 수익률
  - 변동성
- 핵심 재무 요약 수집
  - market cap
  - trailing PE
  - forward PE
  - revenue growth
  - profit margin
  - debt/equity
- 최근 뉴스 3-5개 수집
- Markdown 리서치 메모 생성
- JSON 구조화 출력 생성
- 금지 추천 문구 필터링

## 핵심 제약

- 매수, 매도, 보유 추천을 제공하지 않는다.
- 투자 조언을 제공하지 않는다.
- 출력은 정보 제공 및 의사결정 보조용 리서치 자료로만 사용한다.
- MVP 범위를 고정 티커 리스트 밖으로 확장하지 않는다.
- 사용할 수 없는 데이터는 추정하지 않고 `Data unavailable`로 표시한다.

## 실행 예시

```powershell
python -m src.main AAPL
```

생성 산출물:

```text
outputs/AAPL_report.md
outputs/AAPL_data.json
```

## 검증

```powershell
& 'C:\Program Files\Git\bin\bash.exe' scripts/verify.sh
```

검증 스크립트는 의존성 확인, lint, type-check, 단위 테스트, CLI smoke test, 금지어 검사, 산출물 검사를 수행한다.

