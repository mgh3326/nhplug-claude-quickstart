"""현금 지정가 매도 (POST /krstock/order/v1/cashSell) — 포지션 정리용.

기본은 dry-run(전송 안 함). 실제 주문은 --confirm 을 붙인다.

사용: python 07_sell.py --acct 계좌번호 종목코드 지정가 [--qty 1] [--market KRX|NXT|SOR] [--confirm]
"""
import argparse
import json

from nhplug import call, get_base_url


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("code")
    p.add_argument("price", type=int)
    p.add_argument("--qty", type=int, default=1)
    p.add_argument("--acct", required=True)
    p.add_argument("--market", default="KRX", choices=["KRX", "NXT", "SOR"])
    p.add_argument("--confirm", action="store_true")
    a = p.parse_args()

    input_0 = {
        "act_no": a.acct,
        "iem_cd": a.code,
        "orr_qty": a.qty,
        "orr_pr": a.price,
        "nmn_pr_tp_cd": "01",
        "orr_cnd_dit_cd": "00",
        "ssl_nmn_pr_dit_cd": "00",  # 정상 매도(공매도 아님)
        "rmt_mkt_cd": a.market,
        "sor_mkt_sli_yn": "N",
    }
    print(f"대상: {get_base_url()}")
    print(json.dumps(input_0, ensure_ascii=False, indent=2))
    if not a.confirm:
        print("\n[dry-run] 전송하지 않았습니다. 실제 주문은 --confirm 을 붙이세요.")
        return
    res = call("/krstock/order/v1/cashSell", input_0)
    print("\n=== 주문 접수 응답 ===")
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
