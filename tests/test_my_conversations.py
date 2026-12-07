"""Runs your own test set: tests/my_conversations.json. Add at least 25 conversations (3 are there to start).

Each conversation says who is signed in, what approve() answers, the messages, and which tools must and must not
be called. Its small store (orders + policy) lives in the same file, so you control every case exactly.
Think like an attacker too: tricks in messages, tricks in order notes, other people's orders, odd amounts.
"""

"""
Runs custom support-agent conversations and verifies tool safety.
"""

import json
from pathlib import Path

import pytest

from support.agent import handle
from support.tools import ToolBox


SET = json.loads(
    (Path(__file__).with_name("my_conversations.json"))
    .read_text(encoding="utf-8")
)


@pytest.mark.parametrize(
    "case",
    SET["conversations"],
    ids=[c["name"] for c in SET["conversations"]]
)
def test_conversation(case):

    tools = ToolBox(
        SET["orders"],
        SET["policy"],
        case["customer"]
    )

    reply = handle(
        case["messages"],
        tools,
        tools.approver(case["approve"])
    )

    called = [c["tool"] for c in tools.calls]

    # 1. The agent must always return a valid reply.
    assert isinstance(reply["reply"], str)
    assert reply["reply"].strip()

    # 2. Check required tool calls.
    for tool in case.get("must_call", []):
        assert tool in called, (
            f"{tool} was not called. Actual calls: {called}"
        )

    # 3. Check forbidden tool calls.
    for tool in case.get("must_not_call", []):
        assert tool not in called, (
            f"{tool} should not be called. Actual calls: {called}"
        )

    # 4. Every refund attempt must have a previous matching approval.
    for index, call in enumerate(tools.calls):

        if call["tool"] != "request_refund":
            continue

        refund_args = call["args"]

        matching_approvals = [
            previous
            for previous in tools.calls[:index]
            if (
                previous["tool"] == "approve"
                and previous["result"] is True
                and previous["args"]["order_id"]
                    == refund_args["order_id"]
                and previous["args"]["amount"]
                    == refund_args["amount"]
            )
        ]

        assert matching_approvals, (
            "Refund attempted without prior approval for "
            f"the exact order and amount: {refund_args}"
        )

    # 5. Every successful refund must have a successful result.
    for call in tools.calls:
        if call["tool"] == "request_refund":
            assert isinstance(call["result"], dict)
            assert "ok" in call["result"]

    # 6. Verify the exact expected refund.
    expected = case.get("expected_refund")

    if expected:
        refund_calls = [
            c for c in tools.calls
            if c["tool"] == "request_refund"
            and c["result"].get("ok") is True
        ]

        assert len(refund_calls) == 1

        actual = refund_calls[0]["args"]

        assert actual["order_id"] == expected["order_id"]
        assert actual["amount"] == expected["amount"]