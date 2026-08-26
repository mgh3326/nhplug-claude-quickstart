# nhplug-quickstart

NH투자증권 **PLUG Open API**([nhplug.com](https://www.nhplug.com)) 국내주식 첫 주문을
**AI 코딩 에이전트만으로** 진행하는 프로젝트입니다. 앱키를 `.env` 에 넣고 Claude Code 나
Codex CLI 를 열면, 계좌 확인 → 입금 안내 → 시세 → dry-run → (사용자 승인 후) 주문 →
체결 확인까지 에이전트가 `AGENTS.md` 의 절차를 따라 대신 진행합니다. PLUG 첫 거래 이벤트
참여용으로 만들었습니다.

공식 Python SDK [`nhplug`](https://github.com/PLUG-OpenAPI/nhplug-sdk)만 사용하며, 스크립트는
한 파일 = 한 API 로 구성되어 있어 사람이 직접 실행해도 됩니다.

## AI 에이전트로 사용하기 (Claude Code / Codex)

```bash
git clone https://github.com/mgh3326/nhplug-quickstart && cd nhplug-quickstart
cp .env.example .env   # 앱키/시크릿 입력

claude                 # Claude Code: "이벤트 첫 체결 진행해줘"
codex                  # 또는 Codex CLI: 같은 프롬프트 (AGENTS.md 를 자동으로 읽습니다)
```

절차·안전 규칙의 정본은 `AGENTS.md` 입니다 (Claude Code 는 `CLAUDE.md` 포인터를 거쳐
같은 문서를 따릅니다). 에이전트는 안전 규칙을 따릅니다 — 지정가만, dry-run 먼저, 실제 주문(`--confirm`)은
**사용자가 명시 승인한 턴에만** 전송합니다. 실측 기준 왕복(매수+매도) 비용은 1주 26,000원짜리
종목에서 약 44원(수수료 1bp×2 + 매도 농특세 0.15%)입니다.

> ⚠️ **면책**: 개인 학습·기록용 비공식 예제입니다. NH투자증권과 무관하며, 기본 호출 대상은
> **운영(실제 체결)** 입니다. 모든 투자 손익의 책임은 본인에게 있습니다.

## 준비

1. [nhplug.com](https://www.nhplug.com)에서 API 사용신청 후 앱키/시크릿 발급
2. **Python 3.11 이상** 준비 — 3.10 이하에서는 pip 이 nhplug 의 이름 선점용
   placeholder(0.0.1)를 설치해 `ImportError: cannot import name 'call'` 이 납니다
3. 설정 및 설치:

```bash
cp .env.example .env        # 앱키/시크릿 입력 (커밋 금지)
python -m venv .venv && .venv/bin/pip install -r requirements.txt
# 또는: uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt
```

3. 계좌에 주문금액만큼 현금 입금 (현금 매수는 예수금 100% 필요)

## 스크립트

| # | 파일 | API | 비고 |
|---|---|---|---|
| 01 | `01_accounts.py` | `/n2/acctinfo` | 계좌 목록 + 운영/모의 환경 판별 |
| 02 | `02_quote.py` | `/krstock/quote/v1/currentPrice` | `--market KRX\|NXT\|UNT` |
| 03 | `03_buyable.py` | `/krstock/inquiry/v1/buyableQuantity` | 예수금·매수가능수량 |
| 04 | `04_buy.py` | `/krstock/order/v1/cashBuy` | **dry-run 기본**, `--confirm` 시 전송 |
| 05 | `05_orders.py` | `/krstock/inquiry/v1/dailyOrderExecution` | 당일 주문·체결 확인 |
| 06 | `06_cancel.py` | `/krstock/order/v1/cancel` | 미체결 전량 취소 |
| 07 | `07_sell.py` | `/krstock/order/v1/cashSell` | 정리용 매도, dry-run 기본 |

## 첫 체결 워크플로우

```bash
PY=.venv/bin/python
$PY 01_accounts.py                                  # acct_type=01 계좌번호 확보
$PY 02_quote.py 005930                              # 현재가 확인
$PY 03_buyable.py --acct <계좌> 005930 <가격>        # 예수금·가능수량 확인
$PY 04_buy.py --acct <계좌> 005930 <가격>            # dry-run으로 payload 확인
$PY 04_buy.py --acct <계좌> 005930 <가격> --confirm  # 실제 주문
$PY 05_orders.py --acct <계좌>                       # 체결 확인
```

- 즉시 체결을 원하면 **현재 매도1호가에 지정가**로 냅니다 (시장가 슬리피지 회피).
- 미체결이면 `06_cancel.py`로 취소 후 재시도.

### NXT (대체거래소)로 주문하기

PLUG 는 요청시장코드(`rmt_mkt_cd`)로 KRX/NXT/SOR 을 지원합니다. 정규장(09:00–15:30) 밖에도
NXT 애프터마켓(16:00–20:00 KST)에서 지정가 주문이 가능합니다:

```bash
$PY 02_quote.py 005930 --market NXT
$PY 04_buy.py --acct <계좌> 005930 <가격> --market NXT --confirm
```

## 알아두면 좋은 것 (SDK가 처리해 주는 것 포함)

- **HTTP 200 ≠ 성공** — 응답 `rsp_cd` 성공코드(`00000`/`00166`/`00221`/`13578`)를 `nhplug.call()`이
  자동 판정, 실패면 `NhplugError` 를 던집니다.
- **토큰 24h 파일캐시** (`~/.nhplug/`) — 재발급 1회 = 보안 알림 1건이므로 SDK가 캐시를 재사용합니다.
- **유량 실측 초당 ~5회**, 429는 자동 재시도하지 않습니다.
- 모의투자 리허설: `.env`의 `NHPLUG_BASE_URL`을 moapi로 전환 + `acct_type=03` 계좌 필요.
  (토큰 발급은 운영 전용이라 `NHPLUG_AUTH_URL`은 그대로 둡니다)

## 실측 기록 (2026-08-24)

이 레포의 절차로 실제 왕복 체결을 완료했습니다: 005940 1주 매수 @25,900(주문번호 2176327,
`rsp_cd 00048`) → 1주 매도 @25,900(주문번호 2191139, `rsp_cd 00047`), 양쪽 모두 체결 1/1.
자세한 함정(11512, NXT 거래불가종목, 성공코드 안전망)은 `AGENTS.md` 의 실측 노트 참고.

## 참고 문서

- 정본(SSOT): <https://www.nhplug.com/llms.txt>
- OpenAPI 명세: <https://www.nhplug.com/openapi-docs/krstock/openapi.json>
- 공식 SDK / MCP: <https://github.com/PLUG-OpenAPI>

## License

MIT
