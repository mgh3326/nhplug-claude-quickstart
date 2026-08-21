"""미체결 주문 전량 취소 (POST /krstock/order/v1/cancel).

원시장주문번호는 05_orders.py 출력에서 확인한다.

사용: python 06_cancel.py --acct 계좌번호 종목코드 원시장주문번호
"""
import argparse
import json

from nhplug import call


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("code", help="종목코드 6자리")
    p.add_argument("order_no", type=int, help="원시장주문번호")
    p.add_argument("--acct", required=True)
    a = p.parse_args()

    res = call("/krstock/order/v1/cancel",
               {"act_no": a.acct, "org_mkt_orr_no": a.order_no,
                "all_pat_dit_cd": "1", "iem_cd": a.code})
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
