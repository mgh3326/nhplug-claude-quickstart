"""현금 지정가 매수 (POST /krstock/order/v1/cashBuy).

기본은 dry-run(전송 안 함). 실제 주문은 --confirm 을 붙인다.

사용: python 04_buy.py --acct 계좌번호 종목코드 지정가 [--qty 1] [--market KRX|NXT|SOR] [--confirm]
"""
import argparse
import json

from nhplug import call, get_base_url


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("code", help="종목코드 6자리 (예: 005930)")
    p.add_argument("price", type=int, help="지정가 (원 단위 정수)")
    p.add_argument("--qty", type=int, default=1)
    p.add_argument("--acct", required=True, help="/n2/acctinfo 의 acct_no")
    p.add_argument("--market", default="KRX", choices=["KRX", "NXT", "SOR"],
                   help="요청시장 (NXT 애프터마켓은 NXT, 기본 KRX)")
    p.add_argument("--confirm", action="store_true", help="실제 주문 전송")
    a = p.parse_args()

    input_0 = {
        "act_no": a.acct,
        "iem_cd": a.code,
        "orr_qty": a.qty,
        "orr_pr": a.price,
        "nmn_pr_tp_cd": "01",       # 보통가(지정가)
        "orr_cnd_dit_cd": "00",     # 조건 없음
        "ssl_nmn_pr_dit_cd": "00",  # 정상(공매도 아님)
        "rmt_mkt_cd": a.market,
        "sor_mkt_sli_yn": "N",
    }
    print(f"대상: {get_base_url()}")
    print(json.dumps(input_0, ensure_ascii=False, indent=2))
    if not a.confirm:
        print("\n[dry-run] 전송하지 않았습니다. 실제 주문은 --confirm 을 붙이세요.")
        return
    res = call("/krstock/order/v1/cashBuy", input_0)
    print("\n=== 주문 접수 응답 ===")
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
