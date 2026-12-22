<p align="center">
  <a href="https://youtu.be/WpRIM6wLN8k" target="_blank" rel="noopener noreferrer"><img src="images/DeciFlow-Logo.png" alt="DeciFlow" width="480"></a>
</p>

# DeciFlow — 로그와 상담 기록을 위한 AI 판정 자동화

[English](README.md) | [한국어](README.ko.md)

**밤새 쌓인 오류 중 무엇부터 처리해야 할까요? 어제 상담한 고객 중 누구에게 다시 연락해야 할까요?**

DeciFlow는 팀의 기준에 따라 로그와 상담 기록에서 조치가 필요한 건을 골라냅니다.
담당자는 원문과 판정을 함께 검토하고, 반복되는 후속 작업은 Python으로 자동화할 수 있습니다.

[설치하기](INSTALL.ko.md) · [상담 예제 실행하기](docs/voc.ko.md) · [데모 영상 보기](https://youtu.be/WpRIM6wLN8k)

## 입력과 판정 예시

| 입력 | 판정 결과 요약 |
| --- | --- |
| 결제 로그 — 승인 요청 시간 초과. 두 번째 시도에서 승인 완료. | 경고 · 긴급도 낮음 · 티켓 필요성 낮음 |
| 결제 로그 — 재시도 3회 모두 실패. 현재 결제 승인 불가. | 오류 · 긴급도 높음 · 티켓 필요성 높음 |
| 고객 상담 — “예약을 취소했는데 환불이 안 됐어요.” “제가 확인하고 오늘 다시 전화드리겠습니다.” | 취소·변경·환불 · 직원 조치 대기 · 상담원 담당 |
| 소음 민원 — “환경과에서 내일 현장을 확인한 뒤 결과를 알려드리겠습니다.” | 환경·생활위생 · 기관 조치 대기 · 담당 부서 후속 조치 필요 |

## 어떤 업무에 쓸 수 있나요?

| 업무 | 반복해서 판단하는 질문 | 판정 결과 활용 |
| --- | --- | --- |
| 고객 상담(VOC) | 고객이 서류를 보낼 차례인가, 상담원이 연락할 차례인가? | 담당자별로 후속 연락 대상 추리기 |
| 공공기관 민원 | 절차 안내로 끝났나, 기관이 현장 확인을 약속했나? | 기관의 조치가 남은 민원 검토 |
| 애플리케이션 운영 | 재시도로 복구됐나, 결제가 최종 실패했나? | 긴급도와 장애 티켓 발행 필요성 판단 |
| 보안 운영 | 단순 로그인 실패인가, 접근 정책 위반이 명시됐나? | 보안 담당자가 먼저 확인할 기록 선별 |
| IT 헬프데스크 | 계정 잠금인가, 서비스 전체 접속 장애인가? | 담당 팀과 처리 우선순위 제안 |
| 상품 리뷰 | 배송 불만인가, 제품 결함을 의심할 만한 내용인가? | 품질팀이 조사할 사례 분류 |
| 데이터 품질 | 상담 답변이 고객의 핵심 질문을 빠뜨렸나? | 원문을 다시 읽어야 할 기록 선별 |

상담·민원·로그는 내장 예제로 시작할 수 있습니다. 헬프데스크·리뷰·데이터 품질에는
[업무별 판정 기준](docs/criteria.ko.md)을 직접 정의하세요.

## 판정부터 후속 조치까지

- **판정 기준을 자연어로 작성합니다.** 예를 들어 “재시도로 복구되면 경고로 분류하고, 최종 실패한 경우에만 티켓 발행을 권장하세요.”
- **한 기록에서 여러 항목을 판정합니다.** 한 번의 요청으로 유형을 분류하고, 긴급도를 점수로 매기고, 후속 조치가 필요할 확률을 구합니다.
- **같은 기준을 과거와 현재에 적용합니다.** 저장된 파일은 **Batch**로 일괄 분석하고, 새 로그는 **Realtime**으로 감시합니다.
- **애매한 판정을 검토합니다.** 원문과 선택지별 확률을 비교하고, AI 판정을 보존하면서 검토자의 정정 내용을 기록합니다.
- **후속 작업을 자동화합니다.** 내장 Python Action으로 결과를 Elasticsearch에 저장하거나, 직접 작성한 Action으로 알림이나 티켓 발행을 연동합니다.
- **실행 환경을 선택합니다.** 자체 서버에서 Laya 모델을 실행하거나 유료 호스팅 API인 Jev를 사용합니다.

**AI 엔진은 얼마나 빠를까요?**

- [Laya 벤치마크](https://github.com/NandhaKishorM/laya/blob/main/BENCHMARKS.md#speed-tesla-t4)에서 NVIDIA Tesla T4로 질문 하나를 처리한 시간의 중앙값은 다국어 모델 **32.8ms**, 영어 모델 **39.5ms**였습니다.
- [Jev 개발사 TypeSafe](https://typesafe.ai/blog/introducing-system-one-models-and-jev)는 판정 요청을 보내고 응답을 받기까지 **70~500ms**가 걸린다고 보고했습니다.

두 자료는 측정 조건이 달라 직접 비교하기 어렵습니다. 실제 DeciFlow 처리 시간과 초당 처리량은 실행별 대시보드에서 확인하세요.

[![로그를 분류하고 검토 가능한 결과를 보여 주는 DeciFlow](images/DeciFlow-Demo-Screenshot-2026-10-11-034530.png)](https://youtu.be/WpRIM6wLN8k)

[YouTube에서 데모 영상 보기 →](https://youtu.be/WpRIM6wLN8k)

## 소개

**DeciFlow**는 텍스트 로그와 구조화된 상담 기록을 타입이 있는 AI 판정으로 변환하고,
사람이 근거를 검토할 수 있도록 보존하며, 분류 후 Python Action을 실행할 수 있습니다.
로컬·SSH·HDFS Source를 읽고 브라우저에서 결과를 제공합니다. Batch 모드로 기존 파일을
조사하고 Realtime 모드로 새 로그 이벤트를 감시합니다.

- **Laya 서버:** 같은 호스트 또는 별도 호스트에서 판정 모델을 실행합니다. 공용 Laya 서버에 연결하는 DeciFlow 노드에는 로컬 GPU나 PyTorch가 필요하지 않습니다.
- **Jev:** 대안으로 사용할 수 있는 유료 호스팅 추론 API입니다. DeciFlow가 데이터를 읽고 선택한 엔진으로 이벤트를 보냅니다. 기본 엔진은 Laya이며 유료 Jev로 자동 전환하지 않습니다.
- **OAuth2-Proxy:** 선택적으로 Google 로그인과 HTTPS를 제공합니다.

## 입력부터 후속 동작까지

| 단계 | DeciFlow의 처리 |
| --- | --- |
| 입력 | 로컬·SSH·HDFS Source에서 텍스트 로그나 구조화된 상담 기록을 읽습니다. |
| 판정 | Criteria를 적용해 타입이 있는 `choice`·`score`·`noul` 결과를 생성합니다. |
| 검토 | 원문·확률·공급자 응답·사람의 정정을 함께 보존합니다. |
| 후속 동작 | 선택적으로 분류 후 Python 코드를 실행하고 결과를 기록합니다. |

DeciFlow는 로그 검색이나 요약에 그치지 않고 명시적인 Criteria를 구조화되고
검토 가능한 판정으로 변환합니다. 같은 Task 모델로 과거 데이터의 Batch 조사와
Realtime 감시를 수행합니다.

## 설치

**[설치와 설정 →](INSTALL.ko.md)**에서 설치 방식 하나를 선택하세요.

- [PyPI: pip 또는 uv tool](INSTALL.ko.md#pypi)
- [Docker Compose + Git Clone](INSTALL.ko.md#docker-compose)
- [Git 저장소에서 CLI 실행](INSTALL.ko.md#direct-processes)

설치 가이드는 방식별 요구사항·엔진 연결·저장 경로·인증·기동·검증·유지 관리를 설명합니다.

- **설정 파일:** CLI·서버 직접 실행·`compose.sh`는 `DECIFLOW_ENV_PATH`에 지정한 파일만 읽습니다.
- **초기화:** `deciflow init`은 `~/.config/deciflow/.env`를 생성합니다. 실행 전에 이 경로를 export하세요.
- **상세 안내:** [설정 안내](docs/configuration.ko.md#환경-파일-위치)를 참고하세요.


## 핵심 개념

| 구성 요소 | 역할 |
| --- | --- |
| Source | 재사용 가능한 로컬·SSH·HDFS 입력 정의. TEXT는 이벤트 청크를, JSONL은 줄마다 객체 하나를 처리합니다. |
| Criteria | 이벤트의 판정·선택지·지시사항·검토 규칙을 정의한 이름 있는 프로필입니다. |
| Decision | `choice`·`score`·`noul` 판정. 프로필 하나에서 여러 이름의 판정을 요청 하나로 조합합니다. |
| Action | 분류 후 실행하는 선택적 Python 코드이며 결과를 별도로 기록합니다. |
| Task | 함께 사용할 Source·Criteria·청크 설정·선택적 Action·실행 일정을 지정합니다. |
| Run | 고정된 설정·진행 상태·결과·이력을 갖는 Task 실행 한 번입니다. |
| Review | 원래 AI 예측과 함께 저장하는 타입별 사람의 정정입니다. |

작업 흐름은 **Source → Criteria → 선택적 Actions → Task → Results → Review**입니다.
Batch Task는 수동 또는 일정에 따라 실행하고 Realtime Task는 중지할 때까지 새 이벤트를
감시합니다. 정의를 편집해도 기존 실행은 시작 당시 설정을 유지합니다.
DeciFlow가 티켓을 자동 생성하지는 않으며 후속 동작은 Action이 담당합니다.

## 아키텍처

[![Ask DeepWiki](https://img.shields.io/badge/Ask-DeepWiki-blue)](https://deepwiki.com/call518/DeciFlow)

![DeciFlow 아키텍처](images/DeciFlow-Architecture.png)

DeciFlow는 이벤트를 읽고 Laya 또는 Jev에 Task의 Criteria를 적용한 뒤 응답을 검증하고
판정·Action 결과를 SQLite에 저장합니다. Source 리더와 추론에는 동시 실행 한도가
적용됩니다. 여러 SSH Host의 결과를 통합하면서 호스트별 수집 상태도 보존합니다.
브라우저는 분류를 반복하지 않고 실행에 다시 연결하며, 브라우저가 닫혀도 Task는 계속됩니다.

- 정의·실행 이력·원본 입력·판정·검토 내용을 데이터 저장소에 보존합니다. 체크포인트가 있는 Batch·Realtime 실행은 서버 재시작 후 재개할 수 있고 일시정지한 실행은 그대로 유지합니다. 복구 시 원본 파일이 동일한지 검증합니다.
- 요구사항과 한계는 [Task 복구](docs/tasks.ko.md#서버-재시작-후-복구)와 [결과 저장](docs/configuration.ko.md#storage)을 참고하세요.

## 주요 기능

- **화면 언어** — **Settings → Configurations → User Interface**에서 영어 또는 한국어를 선택하세요. 이 브라우저에 선택이 저장되며 새 AI 분석 창에도 적용됩니다.
- **AI Analysis:** 선택한 결과의 입력·실행 당시 기준을 이동·크기 조절이 가능한 별도 팝업 창에서 검토합니다.
  **환경 설정 → AI 지원**에서 OpenAI 또는 Ollama 같은 OpenAI 호환 서버를 독립적으로 선택합니다.
  [결과 분석](docs/results.ko.md#ai-analysis)을 참고하세요.
- **유연한 판정:** 분류 선택지·확률 가중 점수·Yes/No 확률을 조합합니다. 시스템 프로필은
  Normal·Warning·Error·Security·Other, 긴급도와 작업 티켓 확률을 제공합니다.
- **근거와 검토:** 확률·Criteria·원본 공급자 응답·형식 검증 실패·사람의 정정을 확인하고,
  전체 또는 검토된 결과를 JSON으로 내보냅니다. Certain이 정확성을 보장하지는 않습니다.
- **조사와 감시:** Batch·Realtime Task, cron 일정, 일시정지·재개, 다중 호스트 입력과
  영구 이력을 제공합니다.
- **결과 탐색:** 차트·실행 전체 필터·커서 페이지·공유 URL을 제공합니다. Decision 필터는
  결과 카드에 적용하고 다른 필터는 Overview도 갱신합니다. 표시 변경으로 추론하지 않습니다.
- **처리 측정:** 실행별 경과 시간·처리량·지연 백분위수를 제공합니다. 필터·페이지 변경은
  실행 지표를 변경하지 않습니다.
- **제어 가능한 자동화:** Python Action, 실행 오류 기록, 재사용 설정, 참조 확인과
  파괴적 유지 관리의 확인 절차를 제공합니다.
- **AI Criteria 작성:** 샘플 데이터를 검토한 뒤 OpenAI 또는 Ollama 같은 OpenAI 호환 서버로
  프로필을 작성·수정합니다.
  [Criteria](docs/criteria.ko.md#ai로-criteria-생성)를 참고하세요.

## 활용 예시

접근 로그·애플리케이션 오류·시스템 이벤트 같은 운영 로그에서 시작할 수 있습니다.
내장 상담 예제는 문의 유형·처리 상태·후속 담당·긴급도·후속 조치 필요성도 보여 줍니다.

| 내장 예제 | 목적 |
| --- | --- |
| [Sample VOC Asia Culture Center Consulting QnA](docs/voc.ko.md) | 고객과 상담사의 전체 대화를 분류하고 남은 후속 조치를 검토합니다. |
| [Sample VOC Central Gov Consulting QnA](docs/voc.ko.md#정부기관-qna-샘플) | 정책 설명·신청 안내·기관 이관·미완료 기관 조치를 구분합니다. |
| [Sample VOC Local Gov Consulting QnA](docs/voc.ko.md#지방자치단체-qna-샘플) | 대화 근거로 지자체 문의와 약속된 조치를 분류합니다. |

내장 샘플 이름은 **Sample**로 시작합니다. 상담 Criteria는 한국어이며 현행 법률을
검증하지 않습니다. 샘플은 작업 흐름을 보여 주며 정확도를 측정·보장하는 자료가 아닙니다.
트래픽 분석·제조 판정·이미지 검사는 추가 통합과 도메인 검증이 필요하고, 이미지 검사에는
비전 모델도 필요합니다.

## 한계와 데이터 처리

- 파일을 점진적으로 읽지만 메모리는 활성 파일 수와 이벤트 크기에 영향을 받습니다.
  여러 줄 이벤트의 경계를 자동 감지하지는 않습니다.
- Laya·Jev에는 요청 예산과 공급자별 한계가 있습니다. 잘리거나 유효하지 않은 응답은
  거부하며 결과 경고와 응답 상세에서 확인합니다.
- 와일드카드는 텍스트 로그만이 아니라 일치하는 파일을 선택합니다. 바이너리·압축 파일이나
  현재 파일과 회전본의 동시 선택은 실패·중복 분석을 유발할 수 있습니다. 로컬 읽기·UTF-8
  오류는 실행을 중지하고 SSH 리더 실패는 Source/Host별로 기록합니다.
- [Realtime 처리 정책](docs/tasks.ko.md#realtime-처리-정책)은 **전수 처리**가 기본입니다. **최신 데이터만 처리**는 파일마다 완성된 최신 청크를 선택하고 건너뛴 바이트와 해당 구간 내 비율을 표시합니다. 건너뛴 이벤트의 판정과 액션은 생략합니다. 두 정책 모두 빠른 회전과 copy-truncate 후 재증가로 이벤트가 누락될 수 있습니다.
- 클라이언트 동시성을 높여도 추론 처리량 증가를 보장하지 않습니다. 엔진의 처리 용량과
  요청 수락 한계가 적용됩니다.
- Laya는 선택한 서버로, Jev는 TypeSafe로 입력을 전송하며 Jev는 비용이 발생합니다.
  선택적 AI 작성은 검토한 샘플을, AI Analysis는 선택한 입력·기준·판정을 각 기능에서 선택한 공급자에 전송합니다. OpenAI 요청은 유료입니다. 결과 저장소는 원본 입력과 Action
  결과를 포함합니다. 데이터와 백업을 보호해야 하며 디스크 이력은 자동 정리하지 않습니다.

상세 동작과 한계는 [Sources](docs/sources.ko.md), [사용법](docs/usage.ko.md),
[설정](docs/configuration.ko.md)을 참고하세요.

## 문서 안내

| 가이드 | 내용 |
| --- | --- |
| **[설치와 설정](INSTALL.ko.md)** | 세 가지 전체 설치 절차·배포 설정·프로세스 관리 명령 |
| [문서 색인](docs/README.ko.md) | 전체 사용 가이드와 기술 참조 |
| [Tasks](docs/tasks.ko.md) | 실행 모드·일정·이력·복구 |
| [Sources](docs/sources.ko.md) | 입력 형식·경로·SSH 신뢰·HDFS |
| [Criteria](docs/criteria.ko.md) | 타입별 판정 프로필·AI 작성 |
| [Python Actions](docs/actions.ko.md) | 후속 코드·환경·실행 결과 |
| [사용법](docs/usage.ko.md) | 탐색·차트·필터·검토·내보내기·시간 지표 |
| [결과 JSON](docs/results.ko.md) | 요청·결과 예제와 필드 참조 |
| [설정](docs/configuration.ko.md) | 환경변수 참조·운영 재정의·로그·유지 관리 |
| [개발과 릴리즈](docs/development.ko.md) | 테스트·모델 평가·패키지 검증·게시 |
| [변경 이력](https://github.com/call518/DeciFlow-AI-Decision/releases) | GitHub Release의 CHANGELOG.md 첨부 파일 |

[Laya](https://github.com/NandhaKishorM/laya) · [Jev](https://docs.typesafe.ai/introduction/quickstart)
