"""현금 매수가능수량·예수금 조회 (POST /krstock/inquiry/v1/buyableQuantity).

사용: python 03_buyable.py --acct 계좌번호 종목코드 지정가
"""
import argparse
import json

from nhplug import call


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("code", help="종목코드 6자리")
    p.add_argument("price", type=int, help="지정가 (원)")
    p.add_argument("--acct", required=True, help="/n2/acctinfo 의 acct_no")
    a = p.parse_args()

    data = call("/krstock/inquiry/v1/buyableQuantity",
                {"ost_dit_cd": "1", "act_no": a.acct, "iem_cd": a.code,
                 "nmn_pr_tp_cd": "01", "orr_pr": a.price})
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
