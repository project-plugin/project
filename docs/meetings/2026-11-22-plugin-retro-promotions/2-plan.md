# 2단계 요약 (1단계 끝 승인용)

- 원장: doc#67 일감 표·AC 판정 표 채움(형식 2)
- 저장소 issue 셋, `project` 저장소, 경로가 겹치지 않음 → 병렬 구현, merge 순서 a → b → c(같은 base, 쌓지 않음)

| issue | 기능·AC | 경로 | 구현자 모델 (이유) |
| --- | --- | --- | --- |
| (a) 검사 스크립트 | F-PL-03 AC41~44, F-PL-06 AC16 | `harness/checks/draft_gate.py`·`ac_ids.py`·`bundle.py`·`scenario_ctrl.py`(새), `harness/tests/` | Opus (사슬 받기·스냅숏 바이트 같음 조건) |
| (b) 규칙·에이전트·템플릿 | F-PL-03 AC45, F-PL-05, F-PL-06 AC15·17, F-PL-10, F-PL-12, F-PL-13 AC13·14·18 | `milestone/`, `council/`, `agents/`(designer 새), `rules/git-workflow.md`, `skills/ui-mockup`, `harness/stage_read.toml`, `README.md` 강제 장치 표 | Opus (분량 예산 맞추기·옮김) |
| (c) 시안 도구 | F-PL-13 AC15·16·17·19 | `tools/mockup/shoot.py`·`shrink.py`(새)·`size_check.py`(새)·`build-deck.js`, 테스트 | Sonnet (함수 분리·작은 스크립트) |

- 3~5단계: 구현자 셋 → runner verify → 4단계 리뷰어 격리 → 마스터 push·Draft MR 셋
- 6~7단계: runner가 시나리오 여섯 실행, QA 판정 격리 호출, Draft 게이트
- 비용 예상: 2~7단계 약 $60~70(추정), 누적 약 $125 / 상한 $150
