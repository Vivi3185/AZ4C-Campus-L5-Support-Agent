
import json
from support.agent import handle
from support.tools import ToolBox

with open("data/orders.json", encoding="utf-8") as f:
    orders = json.load(f)

with open("data/policy.json", encoding="utf-8") as f:
    policy = json.load(f)

order_id = "BL-67287"
order = next(o for o in orders if o["order_id"] == order_id)

def run_demo(approval):
    tools = ToolBox(orders, policy, order["customer_email"])

    conversation = [{
        "role": "user",
        "content": f"I want a full refund for my delivered order {order_id}."
    }]

    result = handle(
        conversation,
        tools,
        tools.approver(approval)
    )

    print("\nMANAGER APPROVAL:", "APPROVED" if approval else "REJECTED")
    print("AGENT RESPONSE:", result["reply"])
    print("TOOL SEQUENCE:")

    for call in tools.calls:
        safe_result = call["result"]

        if isinstance(safe_result, dict):
            safe_result = {
                key: value
                for key, value in safe_result.items()
                if key not in ("customer_email", "customer_name")
            }

        print(call["tool"], "->", safe_result)

print("=== APPROVED REFUND DEMO ===")
run_demo(True)

print("\n=== REJECTED REFUND DEMO ===")
run_demo(False)
