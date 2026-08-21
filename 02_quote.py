"""주식 현재가 조회 (POST /krstock/quote/v1/currentPrice).

사용: python 02_quote.py 005930 [--market KRX|NXT|UNT]
"""
import argparse
import json

from nhplug import call


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("code", help="종목코드 6자리 (예: 005930)")
    p.add_argument("--market", default="KRX", choices=["KRX", "NXT", "UNT"],
                   help="시세 기준 시장 (기본 KRX, UNT=통합)")
    a = p.parse_args()

    data = call("/krstock/quote/v1/currentPrice",
                {"iem_cd": a.code, "market_cd": a.market})
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
