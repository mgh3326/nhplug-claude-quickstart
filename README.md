# nhplug-quickstart

NH투자증권 **PLUG Open API**([nhplug.com](https://www.nhplug.com))로 국내주식 첫 주문을 넣어보는
최소 스크립트 모음입니다. 공식 Python SDK [`nhplug`](https://github.com/PLUG-OpenAPI/nhplug-sdk)만
사용하며, 계좌 확인 → 시세 → 매수가능 → 주문 → 체결 확인 → 취소/매도까지 한 파일 = 한 API 로
따라갈 수 있게 구성했습니다.

> ⚠️ **면책**: 개인 학습·기록용 비공식 예제입니다. NH투자증권과 무관하며, 기본 호출 대상은
> **운영(실제 체결)** 입니다. 모든 투자 손익의 책임은 본인에게 있습니다.

## 준비

1. [nhplug.com](https://www.nhplug.com)에서 API 사용신청 후 앱키/시크릿 발급
2. 설정 및 설치:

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

## 참고 문서

- 정본(SSOT): <https://www.nhplug.com/llms.txt>
- OpenAPI 명세: <https://www.nhplug.com/openapi-docs/krstock/openapi.json>
- 공식 SDK / MCP: <https://github.com/PLUG-OpenAPI>

## License

MIT
