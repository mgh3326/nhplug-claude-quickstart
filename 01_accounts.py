"""계좌 목록 조회 (POST /n2/acctinfo).

acct_type 이 이 계좌를 쓸 수 있는 환경을 결정한다:
  01·02 → 운영(api)   03 → 모의투자(moapi)
"""
from nhplug import call, get_base_url

ACCT_TYPES = {
    "01": ("live", "운영 (일반)"),
    "02": ("live", "운영 (주문대리인)"),
    "03": ("mock", "모의투자"),
}


def current_env() -> str:
    host = get_base_url().split("//")[-1].split("/")[0].lower()
    if host.startswith("moapi."):
        return "mock"
    if host.startswith("api."):
        return "live"
    return "unknown"


def main() -> None:
    env = current_env()
    data = call("/n2/acctinfo", {})
    print(f"호출 환경: {env}  ({get_base_url()})")
    print(f"고객번호: {data.get('cust_no')}\n")
    print(f"{'계좌번호':14s} {'구분':4s} {'환경':6s} 설명")
    print("-" * 52)
    for a in data.get("Output_0", []) or []:
        code = (a.get("acct_type") or "").strip()
        acct_env, desc = ACCT_TYPES.get(code, ("?", f"미정의 코드({code})"))
        mark = "✅" if acct_env == env else "❌ 환경불일치"
        print(f"{a.get('acct_no') or '-':14s} {code:4s} {acct_env:6s} {desc} {mark}")


if __name__ == "__main__":
    main()
