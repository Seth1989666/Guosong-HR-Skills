"""比较从零到多人的增员方案。运行时只使用命令行输入，不读写业务文件。"""

import argparse
import re
from dataclasses import dataclass
from decimal import Decimal, localcontext
from typing import Optional, Sequence

ZERO = Decimal(0)


@dataclass(frozen=True)
class Row:
    people: int
    volume: int
    cost: Decimal
    net: Decimal
    delta_volume: int
    delta_net: Decimal
    break_even: Optional[int]
    total_break_even: Optional[int]


def boxes(cost: Decimal, margin: Decimal) -> Optional[int]:
    """覆盖给定成本所需的最少非负整箱数。None 表示增加销量无法持平。"""
    if cost == 0:
        return 0
    if margin <= 0:
        return None
    whole, remainder = divmod(cost, margin)
    return int(whole) + int(remainder > 0)


def calculate(margin: Decimal, costs: Sequence[Decimal], volumes: Sequence[int]) -> list[Row]:
    """costs 为逐人成本，volumes 为各档相对零人的累计净增销量。"""
    if len(costs) != len(volumes) or not costs:
        raise ValueError("每增加一人，须同时给出该人的成本和该方案的累计净增箱数。")
    if not margin.is_finite() or any(not c.is_finite() or c < 0 for c in costs):
        raise ValueError("金额必须是有限数，每人月成本不能为负。")
    if any(type(v) is not int for v in volumes):
        raise ValueError("销量须为整数箱。")

    rows = [Row(0, 0, ZERO, ZERO, 0, ZERO, 0, 0)]
    with localcontext() as ctx:
        ctx.prec = 50
        for people, (cost, volume) in enumerate(zip(costs, volumes), 1):
            prev = rows[-1]
            total = prev.cost + cost
            net = margin * volume - total
            rows.append(Row(people, volume, total, net, volume - prev.volume,
                            net - prev.net, boxes(cost, margin), boxes(total, margin)))
    return rows


def best(rows: Sequence[Row]) -> Row:
    return max(rows, key=lambda row: (row.net, -row.people))


def money(value: Decimal) -> str:
    label = format(value or ZERO, ",.4f")
    return label[:-2] if label.endswith("00") else label


def show_boxes(value: Optional[int]) -> str:
    return "不可达" if value is None else f"{value:,}"


def report(margin: Decimal, rows: Sequence[Row]) -> str:
    winner = best(rows)
    lines = [
        f"静态测算建议增员 {winner.people} 人，每月净收益较不增员增加 {money(winner.net)} 元。",
        f"每箱贡献 {money(margin)} 元，已扣随销量变化的成本，新增人力成本另计。",
        "",
        "| 新增人数 | 累计净增箱数 | 累计月成本（元） | 月净收益（元） | 边际箱数 | 边际净收益（元） | 边际持平箱数 | 整体持平箱数 |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|",
        "| 0 | 0 | 0.00 | 0.00 | — | — | — | 0 |",
    ]
    for r in rows[1:]:
        lines.append(f"| {r.people} | {r.volume:,} | {money(r.cost)} | {money(r.net)} | "
                     f"{r.delta_volume:,} | {money(r.delta_net)} | "
                     f"{show_boxes(r.break_even)} | {show_boxes(r.total_break_even)} |")
    lines += [
        "",
        "边际数与少招一人的方案比较，整体数与不增员比较。持平箱数向上取整。",
        "月净收益＝累计净增箱数 × 每箱贡献－累计月成本。净收益并列时优先少招。",
        "仅比较稳定月份，未计新人爬坡、培训投入和资源替代用途。请在同一业务周期复核实际增量。",
    ]
    if margin <= 0:
        lines.append("每箱贡献不为正，增销量无法覆盖正成本。若减销反而改善收益，先核查不增员能否同样减亏。")
    if any(r.delta_volume < 0 for r in rows):
        lines.append("部分档位销量下降，请核查填入的是相对不增员的累计数，并排查客户转移或渠道挤占。")
    return "\n".join(lines)


def amount(text: str) -> Decimal:
    if not re.fullmatch(r"[+-]?(?:[0-9]{1,12}(?:\.[0-9]{1,4})?|\.[0-9]{1,4})", text):
        raise argparse.ArgumentTypeError("请填普通十进制金额，整数最多 12 位，小数最多 4 位。")
    return Decimal(text)


def quantity(text: str) -> int:
    if not re.fullmatch(r"[+-]?[0-9]{1,12}", text):
        raise argparse.ArgumentTypeError("请填整数箱数，最多 12 位。")
    return int(text)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="逐档比较增员的每月边际收益。直接运行即使用虚构示例。",
        epilog="示例参数  --margin 12 --costs 9000 9000 --volumes 1200 1700",
        allow_abbrev=False,
    )
    parser.add_argument("--margin", type=amount, metavar="元", help="每箱贡献，未扣新增人力成本")
    parser.add_argument("--costs", type=amount, nargs="+", metavar="元", help="每个人各自的月全成本")
    parser.add_argument("--volumes", type=quantity, nargs="+", metavar="箱", help="逐档相对不增员的月累计净增箱数")
    args = parser.parse_args()
    if all(x is None for x in vars(args).values()):
        print("虚构示例，金额及销量仅供演示。")
        args.margin = Decimal(12)
        args.costs = [Decimal(9000), Decimal(9000)]
        args.volumes = [1200, 1700]
    elif any(x is None for x in vars(args).values()):
        parser.error("自定义测算需同时填写 --margin、--costs、--volumes。")
    try:
        rows = calculate(args.margin, args.costs, args.volumes)
    except ValueError as exc:
        parser.error(str(exc))
    print(report(args.margin, rows))


if __name__ == "__main__":
    main()
