"""일별 주문·체결 내역 조회 (POST /krstock/inquiry/v1/dailyOrderExecution).

사용: python 05_orders.py --acct 계좌번호 [--date YYYYMMDD]
"""
import argparse
import datetime as dt
import json

from nhplug import call


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--acct", required=True)
    p.add_argument("--date", default=dt.date.today().strftime("%Y%m%d"))
    a = p.parse_args()

    data = call("/krstock/inquiry/v1/dailyOrderExecution",
                {"orr_dt": a.date, "act_no": a.acct, "ost_cns_dit": "0"})
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
